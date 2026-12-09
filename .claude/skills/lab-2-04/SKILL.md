---
name: lab-2-04
description: 2-04 교시 '서버 전환 결과 비교와 기준 버전' 표준 실습 템플릿. 수강생이 /lab-2-04 를 입력할 때만 실행한다.
disable-model-invocation: true
---

# 2-04 서버 전환 결과 비교와 기준 버전 — 표준 실습 템플릿

강사와 모든 수강생이 같은 지시로 같은 결과를 관찰하기 위한 템플릿이다. 아래 범위와 고정값을 벗어난 개선은 하지 않는다. 범위 밖에서 고칠 점이 보이면 고치지 말고 보고 마지막의 '확인 안 된 것'에 적는다.

## 0. 시작
1. `python lab.py start 2-04` 를 실행해 이 교시의 시작 지점을 기록한다.
2. CLAUDE.md 가 있으면 먼저 읽는다.
3. 아래 단계를 순서대로 하나씩 실행하고, 단계마다 결과를 보여 준 뒤 다음 단계로 넘어간다.

## 1. 범위
- 목표: 같은 테스트를 Flask(JSON)와 FastAPI(SQLite)에 돌려 결과를 표로 비교하고, 전환·이관 결과를 커밋해 fastapi-sqlite 태그를 남긴다.
- 수정해도 되는 파일:
  - docs/server-compare.md
- 수정하면 안 되는 것: lab.py, lab/, .claude/skills/lab-*, orders.json, docs/baseline-orders.json

## 2. 고정값 (결과를 맞추기 위해 반드시 지킨다)
- 두 서버는 같은 tests/api, tests/ui 로 돌리고 BASE_URL 만 다르다. FastAPI 는 빈 임시 DB(ORDERS_DB)로 띄운다. DB-01~03 은 FastAPI 에만 해당한다.
- 허용되는 차이는 docs/behavior-changes.md 에 적은 것뿐이다 (깨진 JSON 본문 500 → 400, 새 주문 ID 형식).
- 커밋 파일: main.py · validation.py · app.py · repository.py · schema.sql · migrate.py · tests/db/ · requirements.txt · docs/. 기존 tests/ 나 orders.json 이 바뀌었으면 멈춘다.
- 커밋 메시지: feat: FastAPI 전환과 SQLite 이관
- 태그 이름: fastapi-sqlite. push 와 reset 은 하지 않는다.

## 3. 작업 단계

### 3-1. 비교·기록·태그 (manual 모드)

```text
SQLite 이관까지 끝난 FastAPI 결과를 Flask 와 비교하고 기준 버전으로 남겨.
① python lab.py check 2-04 를 실행하고, 결과 카드를 줄이지 말고 답에 붙여.
② 두 서버의 결과가 다른 테스트가 있으면 코드를 고치지 말고 멈춰. 처음 달라진 상태 코드나 필드만 적어.
③ lab/양식/server-compare.md 를 docs/server-compare.md 로 복사해 결과 카드대로 채워. DB-01~03 의 Flask 칸은 "해당 없음", 안 돌린 칸은 "확인 안 됨".
④ main.py · validation.py · app.py · repository.py · schema.sql · migrate.py · tests/db/ · requirements.txt · docs/ 변경만 "feat: FastAPI 전환과 SQLite 이관" 메시지로 커밋해. 기존 tests/ 나 orders.json 이 바뀌었으면 멈춰.
⑤ 그 커밋에 태그 fastapi-sqlite 를 붙여. push 와 reset 은 하지 마.
```

### 3-2. 불일치가 있으면

```text
두 서버의 테스트 실행 결과를 아래에 붙여 넣었어.
실패 원인을 서버 주소 → 응답 계약 → 테스트 데이터 순서로 좁혀 줘.
코드를 고치기 전에, 처음으로 달라진 상태 코드나 필드가 무엇인지만 먼저 알려 줘.
결과는 방금 실행한 결과 카드를 써.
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

마지막에 `python lab.py check 2-04` 를 실행하고 결과 카드를 줄이지 말고 그대로 보여 준다.
FAIL 이 있으면 항목마다 원인을 한 줄로 설명한다. tests/ 를 고치거나 단언을 약하게 만들어 통과시키지 않는다. 고칠 방향은 제안만 하고 수강생의 답을 기다린다.
