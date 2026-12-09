---
name: lab-1-05
description: 1-05 교시 '오류·부분 수정 API 테스트' 표준 실습 템플릿. 수강생이 /lab-1-05 를 입력할 때만 실행한다.
disable-model-invocation: true
---

# 1-05 오류·부분 수정 API 테스트 — 표준 실습 템플릿

강사와 모든 수강생이 같은 지시로 같은 결과를 관찰하기 위한 템플릿이다. 아래 범위와 고정값을 벗어난 개선은 하지 않는다. 범위 밖에서 고칠 점이 보이면 고치지 말고 보고 마지막의 '확인 안 된 것'에 적는다.

## 0. 시작
1. `python lab.py start 1-05` 를 실행해 이 교시의 시작 지점을 기록한다.
2. CLAUDE.md 가 있으면 먼저 읽는다.
3. 아래 단계를 순서대로 하나씩 실행하고, 단계마다 결과를 보여 준 뒤 다음 단계로 넘어간다.

## 1. 범위
- 목표: 오류 응답과 상태만 바꾸는 부분 수정을 테스트로 고정하고, 테스트가 확인하지 않는 것을 정직하게 적는다.
- 수정해도 되는 파일:
  - tests/api/test_orders.py
  - docs/test-gap.md
- 수정하면 안 되는 것: lab.py, lab/, .claude/skills/lab-*, orders.json, docs/baseline-orders.json

## 2. 고정값 (결과를 맞추기 위해 반드시 지킨다)
- 테스트 함수 이름: test_api03_zero_quantity_rejected, test_api04_unknown_id_returns_404, test_api05_status_only_update_keeps_items
- 없는 번호는 고정 문자열 test-missing-order 를 쓴다.
- 기존 API-01·02 테스트와 단언은 지우거나 약하게 만들지 않는다.
- app.py 는 고치지 않는다.

## 3. 작업 단계

### 3-1. 오류와 부분 수정 테스트

```text
tests/api/test_orders.py 에 API-03, API-04, API-05 를 추가해 줘.
- API-03: 수량 0으로 POST → 400, success=false, error="Bad request"
- API-04: test-missing-order ID로 GET → 404, success=false, error="Not found"
- API-05: 테스트 안에서 새 주문(수량 2)을 만들고 {"status": "DELIVERING"} 만 PUT → 200.
  다시 GET 해서 상태는 DELIVERING, 품목과 수량은 처음 그대로인지 단언해.
- 테스트끼리 데이터나 순서를 공유하지 마. 전역 주문 개수를 단언하지 마.
- 오류 메시지 문장 전체는 단언하지 말고 success, error 필드만 확인해.
python lab.py check 1-05 로 실행하고 결과를 보여 줘.
```

### 3-2. 테스트 공백 기록

```text
tests/ 와 @app.py 를 보고 docs/test-gap.md 를 5줄 이내로 써 줘.
현재 테스트가 확인하는 동작 / 부분적으로만 확인하는 동작 / 확인하지 않는 동작 / 다음에 추가할 테스트 순서.
커버리지 도구를 돌리지 않았으니 비율(%)은 쓰지 마. 테스트가 실제로 하는 것 이상을 주장하지 마.
lab/양식/test-gap.md 양식을 따른다.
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

마지막에 `python lab.py check 1-05` 를 실행하고 결과 카드를 줄이지 말고 그대로 보여 준다.
FAIL 이 있으면 항목마다 원인을 한 줄로 설명한다. tests/ 를 고치거나 단언을 약하게 만들어 통과시키지 않는다. 고칠 방향은 제안만 하고 수강생의 답을 기다린다.
