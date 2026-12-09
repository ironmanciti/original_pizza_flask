---
name: lab-2-02
description: 2-02 교시 'FastAPI 주문 생성·조회 이식' 표준 실습 템플릿. 수강생이 /lab-2-02 를 입력할 때만 실행한다.
disable-model-invocation: true
---

# 2-02 FastAPI 주문 생성·조회 이식 — 표준 실습 템플릿

강사와 모든 수강생이 같은 지시로 같은 결과를 관찰하기 위한 템플릿이다. 아래 범위와 고정값을 벗어난 개선은 하지 않는다. 범위 밖에서 고칠 점이 보이면 고치지 말고 보고 마지막의 '확인 안 된 것'에 적는다.

## 0. 시작
1. `python lab.py start 2-02` 를 실행해 이 교시의 시작 지점을 기록한다.
2. CLAUDE.md 가 있으면 먼저 읽는다.
3. 아래 단계를 순서대로 하나씩 실행하고, 단계마다 결과를 보여 준 뒤 다음 단계로 넘어간다.

## 1. 범위
- 목표: 조각 1(메뉴, 주문 생성, 주문 조회)만 FastAPI 로 옮기고, 어제의 테스트를 BASE_URL 만 바꿔 그대로 통과시킨다.
- 수정해도 되는 파일:
  - main.py (lab/제공코드/main_골격.py 를 복사해서 채움)
  - validation.py
  - app.py (import 한 줄)
  - requirements.txt
  - docs/behavior-changes.md
- 수정하면 안 되는 것: lab.py, lab/, .claude/skills/lab-*, orders.json, docs/baseline-orders.json

## 2. 고정값 (결과를 맞추기 위해 반드시 지킨다)
- validate_items 는 validation.py 로 옮기고 app.py 는 from validation import validate_items 로 바꾼다.
- requirements.txt: flask==3.1.3, fastapi==0.165.2, uvicorn==0.55.0 세 줄.
- 주문 ID 형식은 Flask 와 같게 'order-' + str(int(time.time())).
- 검증 오류는 422 가 아니라 400 + {success:false, error:'Bad request', message} 로 돌려준다.
- tests/ 는 한 줄도 고치지 않는다. 테스트가 실패하면 서버를 고친다.

## 3. 작업 단계

### 3-1. 1번 조각만 실행

```text
lab/제공코드/main_골격.py 를 main.py 로 복사하고 TODO(2-02) 부분을 채워 줘.
docs/plan.md 의 1번 조각만 실행해 줘.
- main.py 에 FastAPI 앱을 만들고 GET /api/daily-menu, POST /api/orders, GET /api/orders/{id} 를 이식해.
- 저장은 기존 JSON 함수를 그대로 써. 검증은 validate_items 를 재사용해.
- 상태 코드와 응답 필드(success, data, error, message)는 Flask 와 같게.
- tests/ 아래 파일은 수정하지 마. 테스트가 실패하면 서버 쪽을 고쳐.
- 끝나면 python lab.py check 2-02 로 실행해.
```

### 3-2. 422 가 나오면

```text
API-03 이 422 로 실패했어. 테스트 기대값은 그대로 두고, 요청 검증 오류가 400 과
{"success": false, "error": "Bad request", "message": ...} 형식으로 나가게 서버를 고쳐 줘.
```

### 3-3. 바뀐 동작 기록

```text
Flask 와 다르게 동작하는 곳을 찾아 docs/behavior-changes.md 에 lab/양식/behavior-changes.md 양식으로 적어 줘. 의도한 변경인지, 결정이 필요한지 칸을 채운다.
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

마지막에 `python lab.py check 2-02` 를 실행하고 결과 카드를 줄이지 말고 그대로 보여 준다.
FAIL 이 있으면 항목마다 원인을 한 줄로 설명한다. tests/ 를 고치거나 단언을 약하게 만들어 통과시키지 않는다. 고칠 방향은 제안만 하고 수강생의 답을 기다린다.
