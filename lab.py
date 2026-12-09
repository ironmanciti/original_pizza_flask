"""실습 도우미: 교시 시작 맞추기(sync), 결과 판정(check), 반 전체 집계(report).

사용법 (작업 폴더에서 실행)
  python lab.py list                       교시 목록
  python lab.py start 1-07                 지금 상태를 이 교시의 시작 지점으로 기록 (git 태그)
  python lab.py sync 1-07 --from <경로>     강사가 준 '교시끝' 폴더로 1-07 시작 상태를 맞춤
  python lab.py check 1-07                 이 교시 완료 기준을 판정하고 결과 카드를 출력
  python lab.py report <결과 폴더>          여러 사람의 결과 카드(json)를 한 표로 모음
  python lab.py practice [경로]            1-08 복구 연습용 저장소를 만듦

화면 테스트(UI-01)를 설치된 Chrome으로 돌리려면 환경 변수 LAB_PW_ARGS 에
"--browser-channel chrome" 을 넣습니다. 기본은 "--browser chromium" 입니다.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RESULTS_DIR = ROOT / "lab-results"

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

SESSIONS = {
    "1-01": "서비스 인수와 코드베이스 파악",
    "1-02": "주문 한 건의 실행 경로 추적",
    "1-03": "개선 범위와 테스트 기준 결정",
    "1-04": "주문 생성·조회 API 테스트",
    "1-05": "오류·부분 수정 API 테스트",
    "1-06": "화면 흐름 E2E 테스트",
    "1-07": "작은 리팩터링",
    "1-08": "변경 검토·복구·Flask 기준 버전 남기기",
    "2-01": "FastAPI 이식과 SQLite 이관 계획",
    "2-02": "1번 조각: 메뉴·주문 생성·조회 이식",
    "2-03": "2번 조각: 수정 API 이식과 SQLite 이관",
    "2-04": "서버 전환 결과 비교와 기준 버전",
    "2-05": "인수 판정과 회고",
}
ORDER = list(SESSIONS)

# sync 가 건드리지 않는 경로 (실습 도구, 화면, 각자의 데이터와 문서)
PROTECTED = ("static/", ".claude/skills/lab-", "lab/", "lab.py", ".gitignore",
             "requirements-dev.txt", "orders.json", "docs/", "lab-results/")

# Flask 원본의 오류 문장. 리팩터링·이식 후에도 그대로여야 한다.
CONTRACT_MESSAGES = [
    "주문자 이름(sender)은 비어 있지 않은 문자열이어야 합니다",
    "주문 품목(contents)은 1개 이상이어야 합니다",
    "각 품목에는 올바른 이름이 있어야 합니다",
    "각 품목의 수량은 0보다 큰 숫자여야 합니다",
    "상태는 RECEIVED, DELIVERING, DELIVERED, CANCELED 중 하나여야 합니다",
]

FLASK_PORT = 3100      # 수강생이 띄운 3000/8000 서버와 겹치지 않게 판정용 포트를 따로 쓴다
FASTAPI_PORT = 8100


# ----------------------------------------------------------------- 공통 도구
class Card:
    def __init__(self, session: str):
        self.session = session
        self.rows: list[dict] = []

    def add(self, status: str, item: str, detail: str = ""):
        self.rows.append({"status": status, "item": item, "detail": detail})

    def ok(self, cond: bool, item: str, detail_ok: str = "", detail_fail: str = ""):
        self.add("PASS" if cond else "FAIL", item, detail_ok if cond else detail_fail)
        return cond

    @property
    def passed(self) -> bool:
        return all(r["status"] != "FAIL" for r in self.rows)


def git(*args: str, check: bool = False) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True,
                          encoding="utf-8", errors="replace", check=check)


def is_git_repo() -> bool:
    try:
        return git("rev-parse", "--is-inside-work-tree").stdout.strip() == "true"
    except FileNotFoundError:
        return False


def ref_exists(ref: str) -> bool:
    return is_git_repo() and git("rev-parse", "--verify", "--quiet", ref + "^{commit}").returncode == 0


def base_ref(session: str) -> str | None:
    """이 교시의 시작 지점. LAB_BASE 환경 변수 > lab/<교시>-start 태그."""
    for ref in (os.environ.get("LAB_BASE"), f"lab/{session}-start"):
        if ref and ref_exists(ref):
            return ref
    return None


def read(path: str) -> str:
    p = ROOT / path
    return p.read_text(encoding="utf-8", errors="replace") if p.exists() else ""


def exists(path: str) -> bool:
    return (ROOT / path).exists()


def changed_since(ref: str, path: str) -> bool:
    diff = git("diff", "--name-only", ref, "--", path).stdout.strip()
    untracked = git("ls-files", "--others", "--exclude-standard", "--", path).stdout.strip()
    return bool(diff or untracked)


def count_assertions(text: str) -> int:
    return len(re.findall(r"^\s*(assert\b|expect\()", text, flags=re.M))


def tests_text_at(ref: str | None) -> str:
    if ref is None:
        return "".join(p.read_text(encoding="utf-8", errors="replace")
                       for p in sorted((ROOT / "tests").rglob("*.py")))
    files = git("ls-tree", "-r", "--name-only", ref, "--", "tests").stdout.split()
    return "".join(git("show", f"{ref}:{f}").stdout for f in files if f.endswith(".py"))


def port_free(port: int) -> bool:
    with socket.socket() as s:
        return s.connect_ex(("127.0.0.1", port)) != 0


def wait_http(url: str, timeout: float = 20.0) -> bool:
    import urllib.request
    end = time.time() + timeout
    while time.time() < end:
        try:
            with urllib.request.urlopen(url, timeout=1) as r:
                if r.status == 200:
                    return True
        except Exception:
            time.sleep(0.3)
    return False


def copy_project(dst: Path):
    ignore = shutil.ignore_patterns(".git", ".venv", "venv", "__pycache__", "lab-results",
                                    ".pytest_cache", "*.db", "node_modules")
    shutil.copytree(ROOT, dst, ignore=ignore, dirs_exist_ok=True)


class Server:
    """작업 폴더의 복사본에서 서버를 띄운다. 원본 orders.json 은 건드리지 않는다."""

    def __init__(self, kind: str, workdir: Path):
        self.kind, self.workdir, self.proc = kind, workdir, None
        self.env = {**os.environ, "PYTHONIOENCODING": "utf-8"}
        if kind == "flask":
            self.port = FLASK_PORT
            self.cmd = [sys.executable, "-m", "flask", "--app", "app", "run", "--port", str(self.port)]
        else:
            self.port = FASTAPI_PORT
            self.cmd = [sys.executable, "-m", "uvicorn", "main:app", "--port", str(self.port)]
            if kind == "fastapi-sqlite":
                self.env["ORDERS_DB"] = str(workdir / "lab-check.db")
        self.url = f"http://127.0.0.1:{self.port}"

    def __enter__(self):
        if not port_free(self.port):
            raise RuntimeError(f"판정용 포트 {self.port} 가 이미 사용 중입니다. 이전 판정 서버를 종료하세요.")
        self.log = open(self.workdir / f"server-{self.kind}.log", "w", encoding="utf-8")
        self.proc = subprocess.Popen(self.cmd, cwd=self.workdir, env=self.env,
                                     stdout=self.log, stderr=subprocess.STDOUT)
        if not wait_http(self.url + "/api/daily-menu"):
            self.__exit__(None, None, None)
            tail = (self.workdir / f"server-{self.kind}.log").read_text(encoding="utf-8", errors="replace")[-800:]
            raise RuntimeError(f"{self.kind} 서버가 뜨지 않았습니다.\n{tail}")
        return self

    def __exit__(self, *exc):
        if self.proc and self.proc.poll() is None:
            self.proc.terminate()
            try:
                self.proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                self.proc.kill()
        self.log.close()


def test_id(name: str) -> str:
    m = re.search(r"(api|ui|db)(\d\d)(?:_(\d\d))?", name, flags=re.I)
    if not m:
        return name
    kind, a, b = m.group(1).upper(), m.group(2), m.group(3)
    return f"{kind}-{a}" + (f"·{b}" if b else "")


def run_pytest(workdir: Path, paths: list[str], base_url: str | None, ui: bool = False) -> dict:
    """pytest 를 실행하고 {테스트ID: PASS|FAIL|SKIP} 와 원문 요약을 돌려준다."""
    xml = workdir / "lab-junit.xml"
    cmd = [sys.executable, "-m", "pytest", *paths, "-q", "-p", "no:cacheprovider", f"--junitxml={xml}"]
    if ui:
        cmd += os.environ.get("LAB_PW_ARGS", "--browser chromium").split()
    env = {**os.environ, "PYTHONIOENCODING": "utf-8"}
    if base_url:
        env["BASE_URL"] = base_url
    proc = subprocess.run(cmd, cwd=workdir, env=env, capture_output=True, text=True,
                          encoding="utf-8", errors="replace", timeout=600)
    results: dict[str, str] = {}
    if xml.exists():
        for case in ET.parse(xml).getroot().iter("testcase"):
            status = "PASS"
            if case.find("failure") is not None or case.find("error") is not None:
                status = "FAIL"
            elif case.find("skipped") is not None:
                status = "SKIP"
            results[test_id(case.get("name", ""))] = status
    lines = [l for l in proc.stdout.splitlines() if l.strip()]
    return {"results": results, "summary": lines[-1] if lines else proc.stderr[-300:],
            "output": proc.stdout[-3000:]}


def check_tests(card: Card, server: str | None, paths: list[str], required: list[str],
                ui: bool = False, label: str = ""):
    """작업 폴더 복사본에서 서버를 띄우고 테스트를 돌려 필요한 테스트 ID 를 판정한다."""
    missing_paths = [p for p in paths if not exists(p)]
    if missing_paths:
        card.add("FAIL", f"{label}테스트 실행", "없는 경로: " + ", ".join(missing_paths))
        return None
    with tempfile.TemporaryDirectory(prefix="lab-") as tmp:
        work = Path(tmp)
        copy_project(work)
        try:
            if server:
                with Server(server, work) as srv:
                    run = run_pytest(work, paths, srv.url, ui=ui)
            else:
                run = run_pytest(work, paths, None, ui=ui)
        except RuntimeError as e:
            card.add("FAIL", f"{label}서버 실행", str(e))
            return None
    res = run["results"]
    for tid in required:
        st = res.get(tid)
        card.add(st if st in ("PASS", "FAIL") else "FAIL", f"{label}{tid}",
                 "" if st == "PASS" else ("테스트가 없음" if st is None else run["summary"]))
    extra = sorted(k for k, v in res.items() if k not in required and v == "FAIL")
    if extra:
        card.add("WARN", f"{label}그 밖의 실패", ", ".join(extra))
    card.add("INFO", f"{label}pytest 요약", run["summary"])
    if any(r["status"] == "FAIL" for r in card.rows) and "playwright" in run["output"].lower() \
            and "executable doesn't exist" in run["output"].lower():
        card.add("INFO", "도움말", "브라우저가 없습니다: python -m playwright install chromium")
    return run


EXISTING_TESTS = ["tests/api", "tests/ui", "tests/conftest.py"]   # 새로 만드는 tests/db 는 제외


def check_tests_untouched(card: Card, session: str, paths: list[str] | None = None):
    label = "기존 tests/ 미수정" if paths else "tests/ 미수정"
    ref = base_ref(session)
    if ref is None:
        card.add("SKIP", label, f"시작 지점이 없습니다. 교시 시작에 python lab.py start {session}")
        return
    changed = [p for p in (paths or ["tests"]) if changed_since(ref, p)]
    card.ok(not changed, label, f"{ref} 이후 변경 없음",
            f"{ref} 이후 {', '.join(changed)} 가 바뀌었습니다. 테스트가 아니라 서버를 고쳐야 합니다")


def check_assertions_kept(card: Card, session: str):
    ref = base_ref(session)
    if ref is None:
        return
    before, now = count_assertions(tests_text_at(ref)), count_assertions(tests_text_at(None))
    card.ok(now >= before, "단언 수 유지", f"{before} → {now}", f"{before} → {now} (단언이 줄었습니다)")


def check_unchanged(card: Card, session: str, path: str, why: str):
    ref = base_ref(session)
    if ref is None or not exists(path):
        return
    card.ok(not changed_since(ref, path), f"{path} 미수정", "", why)


def check_out_of_scope(card: Card, session: str, allowed: list[str]):
    ref = base_ref(session)
    if ref is None:
        return
    changed = set(git("diff", "--name-only", ref).stdout.split())
    changed |= set(git("ls-files", "--others", "--exclude-standard").stdout.split())
    outside = sorted(f for f in changed
                     if not any(f == a or f.startswith(a) for a in allowed + ["lab-results/"]))
    if outside:
        card.add("WARN", "계획 밖 파일", ", ".join(outside[:8]) + (" ..." if len(outside) > 8 else ""))
    else:
        card.add("PASS", "계획 밖 파일 없음")


def check_messages(card: Card, files: list[str]):
    text = "".join(read(f) for f in files)
    lost = [m for m in CONTRACT_MESSAGES if m not in text]
    card.ok(not lost, "오류 문장 유지", f"{len(CONTRACT_MESSAGES)}개 그대로",
            "사라지거나 바뀐 문장: " + " / ".join(lost))


def check_doc(card: Card, path: str, must: list[str] | None = None, label: str | None = None):
    text = read(path)
    label = label or path
    if not text.strip():
        card.add("FAIL", label, "파일이 없거나 비어 있습니다")
        return False
    missing = [m for m in (must or []) if m not in text]
    return card.ok(not missing, label, "", "빠진 내용: " + ", ".join(missing))


def check_tag(card: Card, tag: str):
    card.ok(ref_exists(tag), f"태그 {tag}", "", f"git tag {tag} 가 없습니다")


# ----------------------------------------------------------------- 교시별 기준
def c_1_01(card):
    card.ok(is_git_repo(), "git 저장소", "", "git init 과 첫 커밋을 만드세요")
    if is_git_repo():
        card.ok(git("rev-list", "--count", "HEAD").stdout.strip() not in ("", "0"), "인수 시점 커밋")
        card.ok(ref_exists("work/onboarding"), "work/onboarding 브랜치", "", "git switch -c work/onboarding")
    check_doc(card, "docs/structure-notes.md", ["화면 목록", "API 목록", "app.py", "orders.json"],
              "docs/structure-notes.md 구조 파악 메모")
    check_doc(card, "docs/system-overview.md", ["화면 목록", "/api/orders", "orders.json", "확인 안 된 것"],
              "docs/system-overview.md 기본 문서")
    flow = read("docs/system-flow.md")
    if check_doc(card, "docs/system-flow.md", ["화면 구성도", "시스템 구성도", "sequenceDiagram"],
                 "docs/system-flow.md 흐름도"):
        n = flow.count("```mermaid")
        card.ok(n >= 3, "Mermaid 다이어그램 세 개", f"{n}개",
                "화면 구성도, 시스템 구성도, 주문 등록 순서도를 각각 ```mermaid 블록으로 넣습니다")
    check_doc(card, "CLAUDE.md", ["## 이 저장소", "## 실행과 테스트", "python app.py"], "CLAUDE.md 초안 두 절")
    check_out_of_scope(card, "1-01", ["docs/", "CLAUDE.md"])


def c_1_02(card):
    check_doc(card, "docs/order-trace.md", ["script.js", "app.py", "orders.json"], "docs/order-trace.md 호출 경로")
    raw = read("docs/baseline-orders.json")
    try:
        data = json.loads(raw)
        two = [o for o in data if any(c.get("quantity") == 2 for c in o.get("contents", []))]
        card.ok(bool(two), "docs/baseline-orders.json 기준 주문", f"주문 {len(data)}건, 2판 주문 {len(two)}건",
                "수량 2인 기준 주문이 없습니다")
    except Exception:
        card.add("FAIL", "docs/baseline-orders.json", "없거나 JSON 형식이 아닙니다")
    check_out_of_scope(card, "1-02", ["docs/", "orders.json"])


def c_1_03(card):
    check_doc(card, "CLAUDE.md", ["## 이 저장소", "## 실행과 테스트", "## 현재 목표", "## 작업 규칙",
                                  "## 사람이 결정할 영역", "## 보고 형식"], "CLAUDE.md 여섯 절")
    check_doc(card, "docs/scope.md", ["바꿀 코드", "보호할 동작"])
    check_doc(card, "docs/rules.md", ["확인됨", "추론됨", "모름"], "docs/rules.md 세 칸")
    check_unchanged(card, "1-03", "app.py", "이 교시는 코드를 고치지 않습니다")
    check_out_of_scope(card, "1-03", ["docs/", "CLAUDE.md"])


def c_1_04(card):
    card.ok("BASE_URL" in read("tests/conftest.py"), "tests/conftest.py BASE_URL", "",
            "conftest.py 가 BASE_URL 환경 변수를 읽어야 합니다")
    check_tests(card, "flask", ["tests/api"], ["API-01·02"])
    check_unchanged(card, "1-04", "app.py", "테스트로 고정하는 교시입니다. app.py 는 고치지 않습니다")
    check_doc(card, "CLAUDE.md", ["tests/api", "복사본 폴더"], "CLAUDE.md API 테스트 명령")
    check_out_of_scope(card, "1-04", ["tests/", "pytest.ini", "docs/", "CLAUDE.md"])


def c_1_05(card):
    check_tests(card, "flask", ["tests/api"], ["API-01·02", "API-03", "API-04", "API-05"])
    check_assertions_kept(card, "1-05")
    gap = read("docs/test-gap.md")
    lines = [l for l in gap.splitlines() if l.strip() and not l.startswith("#")]
    card.ok(bool(lines) and len(lines) <= 7 and "%" not in gap, "docs/test-gap.md 5줄 이내·비율 없음",
            f"{len(lines)}줄", "5줄 이내로, 커버리지 비율(%) 없이 씁니다")
    check_unchanged(card, "1-05", "app.py", "app.py 는 고치지 않습니다")
    check_out_of_scope(card, "1-05", ["tests/", "docs/"])


def c_1_06(card):
    check_tests(card, "flask", ["tests/api", "tests/ui"], ["API-01·02", "API-03", "API-04", "API-05", "UI-01"], ui=True)
    ui = read("tests/ui/test_order_flow.py")
    card.ok("filter(" in ui and "BASE_URL" in ui, "메뉴 이름으로 카드 선택·BASE_URL 사용", "",
            "첫 번째 + 버튼이 아니라 메뉴 이름으로 카드를 골라야 합니다")
    check_unchanged(card, "1-06", "app.py", "app.py 는 고치지 않습니다")
    check_doc(card, "CLAUDE.md", ["tests/ui"], "CLAUDE.md UI 테스트 명령")
    check_out_of_scope(card, "1-06", ["tests/", "docs/", "CLAUDE.md"])


def c_1_07(card):
    app = read("app.py")
    card.ok("def validate_items(" in app, "validate_items 추출", "", "app.py 에 validate_items 함수가 없습니다")
    card.ok(app.count("validate_items(") >= 3, "생성·수정 양쪽에서 호출", "", "create_order 와 update_order 가 모두 호출해야 합니다")
    check_messages(card, ["app.py"])
    check_tests_untouched(card, "1-07")
    check_tests(card, "flask", ["tests/api", "tests/ui"], ["API-01·02", "API-03", "API-04", "API-05", "UI-01"], ui=True)
    check_out_of_scope(card, "1-07", ["app.py", "docs/"])


def c_1_08(card):
    check_tag(card, "flask-baseline")
    check_doc(card, "docs/flask-result.txt", ["passed"], "docs/flask-result.txt 실행 결과")
    check_doc(card, "docs/pr-description.md", ["검증"], "docs/pr-description.md")
    if is_git_repo():
        dirty = [l for l in git("status", "--porcelain").stdout.splitlines() if "lab-results" not in l]
        card.add("PASS" if not dirty else "WARN", "커밋하지 않은 변경", "없음" if not dirty else f"{len(dirty)}개")


def c_2_01(card):
    check_doc(card, "docs/plan.md", ["조각", "중단 조건", "SQLite"], "docs/plan.md 이식·이관 계획")
    check_doc(card, "docs/decisions.md", ["ID"], "docs/decisions.md 결정 기록")
    check_doc(card, "CLAUDE.md", ["FastAPI", "uvicorn main:app --port 8000", "ORDERS_DB"], "CLAUDE.md 이식·이관 목표")
    card.ok(not exists("main.py") or base_ref("2-01") is None or not changed_since(base_ref("2-01"), "main.py"),
            "아직 코드 미수정", "", "계획 교시입니다. main.py 는 다음 교시에 만듭니다")
    check_out_of_scope(card, "2-01", ["docs/", "CLAUDE.md"])


def c_2_02(card):
    card.ok(exists("main.py"), "main.py", "", "main.py 가 없습니다")
    card.ok("fastapi" in read("requirements.txt").lower(), "requirements.txt 에 fastapi", "",
            "requirements.txt 에 fastapi, uvicorn 을 추가합니다")
    check_tests_untouched(card, "2-02")
    check_tests(card, "fastapi", ["tests/api"], ["API-01·02", "API-03", "API-04"])
    card.add("INFO", "참고", "API-05(PUT)는 2번 조각에서 이식합니다. 지금 실패해도 판정에 넣지 않습니다")
    check_messages(card, ["main.py", "validation.py", "app.py"])
    check_doc(card, "docs/behavior-changes.md", None, "docs/behavior-changes.md 바뀐 동작 기록")
    check_out_of_scope(card, "2-02", ["main.py", "validation.py", "app.py", "requirements.txt", "docs/"])


ALL_API_UI = ["API-01·02", "API-03", "API-04", "API-05", "UI-01"]
ALL_DB = ["DB-01", "DB-02", "DB-03"]


def check_sqlite_server(card: Card, label: str = ""):
    """빈 임시 DB(ORDERS_DB)로 FastAPI 를 띄워 API·UI 를, 서버 없이 DB 테스트를 판정한다."""
    check_tests(card, "fastapi-sqlite", ["tests/api", "tests/ui"], ALL_API_UI, ui=True,
                label=f"[FastAPI+SQLite{label}] ")
    check_tests(card, None, ["tests/db"], ALL_DB, label="[DB] ")


def c_2_03(card):
    check_doc(card, "schema.sql", ["orders", "order_items"], "schema.sql")
    check_doc(card, "repository.py", ["ORDERS_DB", "def insert_order", "def find_order"], "repository.py")
    card.ok(exists("migrate.py"), "migrate.py", "", "migrate.py 가 없습니다")
    main = read("main.py")
    card.ok("orders.json" not in main, "main.py 가 JSON 파일을 쓰지 않음", "",
            "main.py 에 orders.json 저장이 남아 있습니다")
    card.ok(main.rfind("app.mount(") > main.rfind("@app."), "정적 화면 연결이 맨 마지막", "",
            "app.mount 가 API 라우트보다 앞에 있으면 API 요청을 가로챕니다")
    check_tests_untouched(card, "2-03", EXISTING_TESTS)
    check_sqlite_server(card)
    check_messages(card, ["main.py", "validation.py"])
    check_out_of_scope(card, "2-03", ["main.py", "validation.py", "repository.py", "schema.sql", "migrate.py",
                                       "tests/db/", "requirements.txt", "docs/", ".gitignore"])


def c_2_04(card):
    if exists("app.py"):
        check_tests(card, "flask", ["tests/api", "tests/ui"], ALL_API_UI, ui=True, label="[Flask+JSON] ")
    check_sqlite_server(card)
    check_doc(card, "docs/server-compare.md", ["3000", "8000", "DB-0"], "docs/server-compare.md 서버별 비교표")
    check_tag(card, "fastapi-sqlite")


def c_2_05(card):
    check_sqlite_server(card)
    check_doc(card, "docs/final-report.md", ["Flask + JSON", "FastAPI + SQLite"],
              "docs/final-report.md 두 버전 비교표")
    check_doc(card, "README.md", ["uvicorn main:app", "pytest"], "README 실행·테스트 순서")


CHECKS = {s: globals()["c_" + s.replace("-", "_")] for s in SESSIONS}


# ----------------------------------------------------------------- 명령
def print_card(card: Card):
    width = max(len(r["item"]) for r in card.rows) if card.rows else 10
    print()
    print(f"== 결과 카드 {card.session} {SESSIONS[card.session]} ==")
    for r in card.rows:
        print(f"[{r['status']:<4}] {r['item']:<{width}}  {r['detail']}")
    n = {s: sum(r["status"] == s for r in card.rows) for s in ("PASS", "FAIL", "WARN", "SKIP")}
    verdict = "통과" if card.passed else "미통과"
    print(f"-- 판정: {verdict} (PASS {n['PASS']} / FAIL {n['FAIL']} / WARN {n['WARN']} / SKIP {n['SKIP']})")


def who() -> str:
    name = os.environ.get("LAB_NAME")
    if not name and is_git_repo():
        name = git("config", "user.name").stdout.strip()
    return name or os.environ.get("USERNAME") or os.environ.get("USER") or "unknown"


def cmd_check(args):
    session = args.session
    card = Card(session)
    CHECKS[session](card)
    print_card(card)
    RESULTS_DIR.mkdir(exist_ok=True)
    out = {"session": session, "title": SESSIONS[session], "name": who(),
           "time": dt.datetime.now().isoformat(timespec="seconds"),
           "base": base_ref(session), "passed": card.passed, "rows": card.rows}
    path = RESULTS_DIR / f"{session}.json"
    path.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"-- 저장: {path.relative_to(ROOT)}")
    return 0 if card.passed else 1


def cmd_start(args):
    if not is_git_repo():
        print("git 저장소가 아닙니다. 1-01 의 git init 부터 하세요.")
        return 1
    git("tag", "-f", f"lab/{args.session}-start")
    print(f"시작 지점 기록: lab/{args.session}-start → {git('rev-parse', '--short', 'HEAD').stdout.strip()}")
    if git("status", "--porcelain").stdout.strip():
        print("주의: 커밋하지 않은 변경이 있습니다. 판정은 마지막 커밋이 아니라 지금 파일을 기준으로 합니다.")
    return 0


def snapshot_dir(session: str, src: str | None) -> Path:
    prev = ORDER[ORDER.index(session) - 1] if ORDER.index(session) > 0 else None
    if prev is None:
        raise SystemExit("1-01 은 원본에서 시작합니다. sync 할 필요가 없습니다.")
    base = Path(src or os.environ.get("LAB_CHECKPOINTS", ""))
    for cand in (base / prev, base / f"{prev}_끝", base):
        if (cand / ".lab-snapshot").exists():
            if (cand / ".lab-snapshot").read_text(encoding="utf-8").strip() != prev:
                continue
            return cand
    raise SystemExit(f"'{prev}' 교시끝 폴더를 찾지 못했습니다. --from 으로 강사가 준 폴더를 지정하세요.")


def protected(path: str) -> bool:
    return any(path == p or path.startswith(p) for p in PROTECTED)


def cmd_sync(args):
    session = args.session
    if not is_git_repo():
        print("git 저장소가 아닙니다.")
        return 1
    snap = snapshot_dir(session, args.src)
    branch = git("rev-parse", "--abbrev-ref", "HEAD").stdout.strip()
    stamp = dt.datetime.now().strftime("%m%d-%H%M%S")
    backup = f"backup/{session}-{stamp}"
    # 1) 지금 상태를 백업 브랜치에 커밋해 둔다
    git("switch", "-c", backup, check=True)
    git("add", "-A")
    git("commit", "--allow-empty", "-m", f"backup: {session} sync 전 상태", check=True)
    git("switch", branch, check=True)
    git("checkout", backup, "--", ".")       # 작업 중이던 파일도 그대로 가져온다
    # 2) 교시끝 폴더를 덮어쓴다 (docs/ 는 내 문서가 있으면 그대로 둔다)
    snap_files = {p.relative_to(snap).as_posix() for p in snap.rglob("*")
                  if p.is_file() and p.name != ".lab-snapshot"}
    for rel in sorted(snap_files):
        dst = ROOT / rel
        if rel.startswith("docs/") and dst.exists():
            continue
        if protected(rel) and not rel.startswith("docs/"):
            continue
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(snap / rel, dst)
    for rel in git("ls-files").stdout.splitlines():
        if rel not in snap_files and not protected(rel):
            (ROOT / rel).unlink(missing_ok=True)
    git("add", "-A")
    git("commit", "--allow-empty", "-m", f"sync: {session} 시작 상태로 맞춤", check=True)
    git("tag", "-f", f"lab/{session}-start")
    print(f"{session} 시작 상태로 맞췄습니다. 이전 작업은 {backup} 브랜치에 있습니다.")
    print(f"시작 지점 기록: lab/{session}-start")
    return 0


def cmd_report(args):
    folder = Path(args.folder)
    cards = [json.loads(p.read_text(encoding="utf-8")) for p in folder.rglob("*.json")]
    if not cards:
        print("결과 카드가 없습니다.")
        return 1
    names = sorted({c["name"] for c in cards})
    sessions = [s for s in ORDER if any(c["session"] == s for c in cards)]
    latest: dict[tuple, dict] = {}
    for c in cards:
        key = (c["name"], c["session"])
        if key not in latest or c["time"] > latest[key]["time"]:
            latest[key] = c
    lines = ["| 이름 | " + " | ".join(sessions) + " |", "|---|" + "---|" * len(sessions)]
    for n in names:
        cells = []
        for s in sessions:
            c = latest.get((n, s))
            cells.append("-" if c is None else ("통과" if c["passed"] else "미통과"))
        lines.append(f"| {n} | " + " | ".join(cells) + " |")
    lines.append("")
    lines.append("미통과 항목")
    for (n, s), c in sorted(latest.items()):
        for r in c["rows"]:
            if r["status"] == "FAIL":
                lines.append(f"- {n} {s}: {r['item']} {r['detail']}".rstrip())
    text = "\n".join(lines)
    print(text)
    out = folder / "report.md"
    out.write_text(text + "\n", encoding="utf-8")
    print(f"\n-- 저장: {out}")
    return 0


def cmd_practice(args):
    target = Path(args.path or ROOT.parent / "git-practice").resolve()
    if target.exists() and any(target.iterdir()):
        print(f"{target} 가 비어 있지 않습니다. 다른 경로를 지정하세요.")
        return 1
    target.mkdir(parents=True, exist_ok=True)

    def g(*a):
        subprocess.run(["git", *a], cwd=target, check=True, capture_output=True)

    g("init")
    g("config", "user.name", "practice")
    g("config", "user.email", "practice@example.com")
    (target / "practice.txt").write_text("1. 주문 접수\n2. 조리\n3. 배달\n", encoding="utf-8")
    g("add", ".")
    g("commit", "-m", "연습: 처음 상태")
    (target / "practice.txt").write_text("1. 주문 접수\n2. 조리\n3. 배달\n4. 잘못 넣은 단계\n", encoding="utf-8")
    g("commit", "-am", "연습: 잘못 넣은 단계 (revert 연습용)")
    (target / "practice.txt").write_text("1. 주문 접수\n2. 조리 (커밋 전에 실수로 고친 줄)\n3. 배달\n4. 잘못 넣은 단계\n",
                                         encoding="utf-8")
    print(f"연습 저장소를 만들었습니다: {target}")
    print("커밋 전 변경: git status, git diff practice.txt, git restore practice.txt")
    print("커밋 되돌리기: git log --oneline -3, git revert <'잘못 넣은 단계' 커밋 해시>")
    return 0


def main(argv=None):
    p = argparse.ArgumentParser(description="실습 도우미")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list")
    for name in ("start", "check"):
        sp = sub.add_parser(name)
        sp.add_argument("session", choices=ORDER)
    sp = sub.add_parser("sync")
    sp.add_argument("session", choices=ORDER)
    sp.add_argument("--from", dest="src", help="강사가 준 교시끝 폴더(또는 그 상위 폴더)")
    sp = sub.add_parser("report")
    sp.add_argument("folder")
    sp = sub.add_parser("practice")
    sp.add_argument("path", nargs="?")
    args = p.parse_args(argv)
    if args.cmd == "list":
        for s, t in SESSIONS.items():
            print(f"{s}  {t}")
        return 0
    return {"start": cmd_start, "check": cmd_check, "sync": cmd_sync,
            "report": cmd_report, "practice": cmd_practice}[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())
