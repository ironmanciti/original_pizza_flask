---
name: lab-2-03
description: 2-03 교시 '2번 조각: 수정 API 이식과 SQLite 이관' 표준 실습 템플릿. 수강생이 /lab-2-03 를 입력할 때만 실행한다.
disable-model-invocation: true
---

# 2-03 2번 조각: 수정 API 이식과 SQLite 이관 — 표준 실습 템플릿

강사와 모든 수강생이 같은 지시로 같은 결과를 관찰하기 위한 템플릿이다. 아래 범위와 고정값을 벗어난 개선은 하지 않는다. 범위 밖에서 고칠 점이 보이면 고치지 말고 보고 마지막의 '확인 안 된 것'에 적는다.

## 0. 시작
1. `python lab.py start 2-03` 를 실행해 이 교시의 시작 지점을 기록한다.
2. CLAUDE.md 가 있으면 먼저 읽는다.
3. 아래 단계를 순서대로 하나씩 실행하고, 단계마다 결과를 보여 준 뒤 다음 단계로 넘어간다.

## 1. 범위
- 목표: 조각 2(PUT 부분 수정, 로그인·보호 API, 화면 연결)를 이식하고, 저장소를 SQLite 로 바꾸고, 기존 주문을 이관한다. 빈 임시 DB 의 FastAPI 서버에서 API-01~05, UI-01, DB-01~03 을 통과시킨다.
- 수정해도 되는 파일:
  - main.py
  - validation.py
  - repository.py
  - schema.sql (lab/제공코드/schema.sql 을 복사)
  - migrate.py
  - tests/db/ (새로 만듦)
  - docs/behavior-changes.md
  - docs/migration-check.md (선택)
- 수정하면 안 되는 것: lab.py, lab/, .claude/skills/lab-*, orders.json, docs/baseline-orders.json

## 2. 고정값 (결과를 맞추기 위해 반드시 지킨다)
- 결정은 docs/decisions.md 를 따른다. 기존 tests/api, tests/ui, tests/conftest.py 는 고치지 않는다. 실패하면 서버 쪽을 고친다.
- PUT: 요청에 없는 필드(키 없음)만 기존 값을 유지한다. contents: [] 는 400. 상태 값 검사와 오류 문장은 Flask 와 같게.
- app.mount("/", StaticFiles(...)) 는 파일 맨 마지막에 둔다.
- DB 경로는 환경 변수 ORDERS_DB, 기본값은 main.py 옆 orders.db. main.py 에 orders.json 저장 코드를 남기지 않는다.
- repository.py 함수 이름: connect, init_db, insert_order, find_order, update_order. 주문과 품목은 하나의 트랜잭션으로 저장한다.
- 새 주문 ID 는 order-<초>-<16진수 4자리>. 기존 ID 는 보존한다.
- migrate.py 는 migrate(src, db) 함수를 제공하고 python migrate.py <JSON> <DB> 로도 실행된다. 출력 형식: 읽은 주문 N / 새로 넣음 N / 건너뜀 N / 충돌 N
- DB 테스트 함수 이름: test_db01_migration_matches_source, test_db02_rerun_creates_no_duplicates, test_db03_orders_survive_restart. DB-03 은 서버 프로세스를 실제로 종료하고 같은 DB 로 다시 띄운다(fixture server_factory, 포트 8765).
- 새 ID 형식은 docs/behavior-changes.md 에 기록한다.

## 3. 작업 단계

### 3-1. 2번 조각 실행 (manual 모드)

```text
docs/plan.md 의 2번 조각을 실행해 줘. 결정은 docs/decisions.md 를 따르고, 기존 tests/ 는 고치지 마. 실패하면 서버 쪽을 고쳐.
① 이식
- PUT /api/orders/{id}: 없는 필드는 기존 값 유지, contents 빈 목록은 400. 상태 값 검사와 오류 문장은 Flask 와 같게.
- 로그인, /api/protected, /api/admin, CORS 는 Flask 동작 그대로. 정적 화면 app.mount 는 파일 맨 마지막.
② 저장소 교체
- lab/제공코드/schema.sql 을 복사하고 repository.py 로 저장 함수만 교체해. 라우트 응답 모양은 그대로.
- 주문과 품목은 한 트랜잭션(실패 시 둘 다 되돌림). 새 ID 는 order-<초>-<16진수 4자리>, DB 경로는 환경 변수 ORDERS_DB.
③ 이관과 검증
- migrate.py: 기존 ID 보존, 같은 내용은 건너뛰고 다른 내용은 충돌로 출력(덮어쓰기 금지). orders.json 원본은 고치지 마.
- tests/db 에 DB-01·02(이관 대조, 재실행 시 중복 없음), DB-03(서버를 끄고 같은 DB 로 재기동 후 조회)을 써. 입력은 docs/baseline-orders.json 사본, DB 는 임시 폴더.
- 끝나면 python lab.py check 2-03 으로 실행해 (빈 임시 DB 로 서버를 띄워 tests/api, tests/ui, tests/db 를 판정한다). 관계없는 파일이 필요하면 먼저 물어봐.
```

### 3-2. 실패하면

```text
실패하면 이 순서로 원인을 좁혀 줘: 메뉴가 뜨는가(/api/daily-menu) → 정적 파일 경로(app.mount 위치) → 주문 요청 → 저장소(repository.py) → 조회 응답. 코드를 고치기 전에 처음 달라진 곳만 먼저 알려 줘.
```

### 3-3. 선택: 이관 대조표

```text
임시 폴더에 docs/baseline-orders.json 을 두 번 이관해 출력된 건수를 docs/migration-check.md 에 표로 적어 줘(원본 / 1차 / 2차). 숫자는 실제 출력을 그대로 옮긴다.
```

## 4. 보고 양식 (모든 수강생이 같은 표로 답한다)

| 항목 | 내용 |
|---|---|
| 변경 파일 | |
| 근거(파일·함수) | |
| 실행한 명령 | |
| 결과 | |
| 확인 안 된 것 | |

## 5. 판정

마지막에 `python lab.py check 2-03` 를 실행하고 결과 카드를 줄이지 말고 그대로 보여 준다.
FAIL 이 있으면 항목마다 원인을 한 줄로 설명한다. tests/ 를 고치거나 단언을 약하게 만들어 통과시키지 않는다. 고칠 방향은 제안만 하고 수강생의 답을 기다린다.
