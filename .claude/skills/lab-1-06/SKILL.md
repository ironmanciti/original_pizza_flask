---
name: lab-1-06
description: 1-06 교시 '화면 흐름 E2E 테스트' 표준 실습 템플릿. 수강생이 /lab-1-06 를 입력할 때만 실행한다.
disable-model-invocation: true
---

# 1-06 화면 흐름 E2E 테스트 — 표준 실습 템플릿

강사와 모든 수강생이 같은 지시로 같은 결과를 관찰하기 위한 템플릿이다. 아래 범위와 고정값을 벗어난 개선은 하지 않는다. 범위 밖에서 고칠 점이 보이면 고치지 말고 보고 마지막의 '확인 안 된 것'에 적는다.

## 0. 시작
1. `python lab.py start 1-06` 를 실행해 이 교시의 시작 지점을 기록한다.
2. CLAUDE.md 가 있으면 먼저 읽는다.
3. 아래 단계를 순서대로 하나씩 실행하고, 단계마다 결과를 보여 준 뒤 다음 단계로 넘어간다.

## 1. 범위
- 목표: 고객이 실제로 지나가는 화면 경로(메뉴 → 주문 → 새 화면에서 조회)를 pytest-playwright 테스트로 지킨다.
- 수정해도 되는 파일:
  - tests/ui/test_order_flow.py
  - tests/ui/conftest.py (선택: 로그인 상태 저장)
  - tests/ui/test_login_state.py (선택)
  - CLAUDE.md ('실행과 테스트' 절만)
- 수정하면 안 되는 것: lab.py, lab/, .claude/skills/lab-*, orders.json, docs/baseline-orders.json

## 2. 고정값 (결과를 맞추기 위해 반드시 지킨다)
- 테스트 함수 이름: test_ui01_order_then_lookup
- 카드는 메뉴 이름으로 고른다: page.locator(".menu-item").filter(has=heading)
- 선택자: #customer-name, #order-details, .order-info-value, #order-id, 버튼 이름 '주문하기', '주문 조회'
- 스냅샷 비교 테스트는 쓰지 않는다. BASE_URL 환경 변수를 쓴다.
- app.py 와 static/ 은 고치지 않는다.

## 3. 작업 단계

### 3-1. 사람처럼 한 번 주문해 보기 (Playwright MCP 가 연결된 경우)

```text
Playwright MCP로 http://127.0.0.1:3000 을 열어 줘.
메뉴 카드 중 첫 번째 피자 이름을 읽고, 그 카드의 + 버튼을 두 번 눌러.
이름 칸에 test-ui 를 입력하고 주문하기 버튼을 눌러. 화면에 나온 주문 ID를 알려 줘.
```

### 3-2. 테스트로 바꾸기

```text
방금 한 흐름을 pytest-playwright 테스트로 tests/ui/test_order_flow.py 에 써 줘. 언어는 Python, sync API.
- 첫 번째 + 버튼에 의존하지 말고, 메뉴 이름으로 카드를 골라 그 안의 + 버튼을 눌러.
- 주문 후 상세 영역에서 주문 ID를 읽어.
- 페이지를 새로 연 뒤 그 ID로 조회하고, 조회 상세 영역 안에서 같은 ID, 품목, ×2, 상태 표시 '접수' 를 확인해.
- 스냅샷 비교 테스트는 쓰지 말고 expect 단언을 써.
- BASE_URL 환경 변수를 써.
python lab.py check 1-06 을 두 번 실행하고 두 결과 카드를 보여 줘.
```

### 3-3. 선택: 로그인 상태 재사용

```text
tests/ui/conftest.py 에 auth_state(session), logged_in_page fixture 를 만들어 줘. 로그인은 /login.html 에서 #login-username=user, #login-password=pass, #login-btn 클릭 후 **/protected.html 을 기다린다. tests/ui/test_login_state.py 에 test_ui02_logged_in_page_shows_staff_data 를 써서 #protected-data 에 '비밀 레시피' 가 보이는지 확인해.
```

### 3-4. CLAUDE.md 에 UI 테스트 명령 추가 (manual 모드)

```text
CLAUDE.md 의 '## 실행과 테스트' 절에 방금 만든 UI 테스트의 실행 명령을 API 테스트 줄 아래에 한 줄 추가해 줘. 브라우저는 chromium 으로 지정해. 다른 절은 고치지 마.
```

결과의 '실행과 테스트' 절을 아래 1-06 표준본과 비교해 다르면 표준본으로 맞춘다.

```markdown
## 실행과 테스트
- 서버: `python app.py` (포트 3000). 테스트용 서버는 반드시 복사본 폴더에서 실행한다.
- API 테스트: `$env:BASE_URL="http://127.0.0.1:3000"; python -m pytest tests/api -q`
- UI 테스트: `python -m pytest tests/ui -q --browser chromium`
- 교시 판정: `python lab.py check <교시>` (복사본에서 서버를 띄워 판정한다)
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

마지막에 `python lab.py check 1-06` 를 실행하고 결과 카드를 줄이지 말고 그대로 보여 준다.
FAIL 이 있으면 항목마다 원인을 한 줄로 설명한다. tests/ 를 고치거나 단언을 약하게 만들어 통과시키지 않는다. 고칠 방향은 제안만 하고 수강생의 답을 기다린다.
