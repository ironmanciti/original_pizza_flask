---
name: lab-1-04
description: 1-04 교시 '주문 생성·조회 API 테스트' 표준 실습 템플릿. 수강생이 /lab-1-04 를 입력할 때만 실행한다.
disable-model-invocation: true
---

# 1-04 주문 생성·조회 API 테스트 — 표준 실습 템플릿

강사와 모든 수강생이 같은 지시로 같은 결과를 관찰하기 위한 템플릿이다. 아래 범위와 고정값을 벗어난 개선은 하지 않는다. 범위 밖에서 고칠 점이 보이면 고치지 말고 보고 마지막의 '확인 안 된 것'에 적는다.

## 0. 시작
1. `python lab.py start 1-04` 를 실행해 이 교시의 시작 지점을 기록한다.
2. CLAUDE.md 가 있으면 먼저 읽는다.
3. 아래 단계를 순서대로 하나씩 실행하고, 단계마다 결과를 보여 준 뒤 다음 단계로 넘어간다.

## 1. 범위
- 목표: 바꾸기 전에 지금 동작을 특성화 테스트로 고정한다. 주문을 만들고 같은 테스트 안에서 다시 조회한다.
- 수정해도 되는 파일:
  - tests/conftest.py (lab/제공코드/tests/conftest.py 를 복사)
  - tests/api/test_orders.py
  - pytest.ini
  - docs/test-ideas.md
  - CLAUDE.md ('실행과 테스트' 절만)
- 수정하면 안 되는 것: lab.py, lab/, .claude/skills/lab-*, orders.json, docs/baseline-orders.json

## 2. 고정값 (결과를 맞추기 위해 반드시 지킨다)
- 테스트 함수 이름: test_api01_02_create_then_get
- fixture 이름: client, first_menu_name, sender (제공코드 그대로)
- pytest.ini 내용은 정확히 세 줄: [pytest] / testpaths = tests / pythonpath = .
- 메뉴 이름은 하드코딩하지 않고 /api/daily-menu 에서 읽는다.
- app.py 는 고치지 않는다.

## 3. 작업 단계

### 3-1. 테스트 아이디어만 받기

```text
@app.py 와 docs/system-overview.md 를 보고, 이 주문 API를 리팩터링하기 전에 고정할 테스트 아이디어를 표로 줘.
코드는 쓰지 마.
열: ID / 검증할 동작 / 입력 / 기대 결과 / 근거 함수 / 실행 조건(서버 필요 여부)
실행 중인 서버에 HTTP로 요청하는 테스트만 대상으로 해.
결과를 docs/test-ideas.md 에 저장해.
```

### 3-2. 스스로 비판하기

```text
방금 표를 깐깐한 선임 리뷰어 입장에서 다시 검토해 줘.
상태 코드만 보는 약한 단언, 다른 테스트에 의존하는 테스트, 지금 없는 구조를 가정한 테스트를 골라내고
"지금 구현 / 나중에 / 버림" 세 묶음으로 다시 정리해 줘.
```

### 3-3. 공통 fixture 와 설정

```text
lab/제공코드/tests/conftest.py 를 tests/conftest.py 로 복사하고, 저장소 루트에 pytest.ini 를 고정값대로 만들어 줘.
```

### 3-4. API-01·02 작성

```text
tests/api/test_orders.py 에 API-01, API-02 를 하나의 테스트로 써 줘.
- conftest.py 의 client, first_menu_name fixture를 써.
- POST 응답에서 받은 id로 같은 테스트 안에서 GET 해.
- 상태 코드뿐 아니라 sender, 품목명, 수량 2, 상태 RECEIVED를 단언해.
- 메뉴 이름은 하드코딩하지 말고 /api/daily-menu 에서 읽어.
- 다 쓰면 python lab.py check 1-04 로 실행해 결과를 보여 줘.
```

### 3-5. CLAUDE.md 에 API 테스트 명령 추가 (manual 모드)

```text
CLAUDE.md 의 '## 실행과 테스트' 절에 방금 만든 API 테스트의 실행 명령을 한 줄 추가해 줘. BASE_URL 을 3000 번 포트로 지정하는 PowerShell 형식으로 써.
서버 줄 끝에는 "테스트용 서버는 반드시 복사본 폴더에서 실행한다."를 붙여 줘. 테스트가 주문을 만들어 orders.json 원본이 바뀌기 때문이야.
다른 절은 고치지 마.
```

결과의 '실행과 테스트' 절을 아래 1-04 표준본과 비교해 다르면 표준본으로 맞춘다.

```markdown
## 실행과 테스트
- 서버: `python app.py` (포트 3000). 테스트용 서버는 반드시 복사본 폴더에서 실행한다.
- API 테스트: `$env:BASE_URL="http://127.0.0.1:3000"; python -m pytest tests/api -q`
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

마지막에 `python lab.py check 1-04` 를 실행하고 결과 카드를 줄이지 말고 그대로 보여 준다.
FAIL 이 있으면 항목마다 원인을 한 줄로 설명한다. tests/ 를 고치거나 단언을 약하게 만들어 통과시키지 않는다. 고칠 방향은 제안만 하고 수강생의 답을 기다린다.
