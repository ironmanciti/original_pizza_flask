---
name: lab-2-05
description: 2-05 교시 '인수 판정과 회고' 표준 실습 템플릿. 수강생이 /lab-2-05 를 입력할 때만 실행한다.
disable-model-invocation: true
---

# 2-05 인수 판정과 회고 — 표준 실습 템플릿

강사와 모든 수강생이 같은 지시로 같은 결과를 관찰하기 위한 템플릿이다. 아래 범위와 고정값을 벗어난 개선은 하지 않는다. 범위 밖에서 고칠 점이 보이면 고치지 말고 보고 마지막의 '확인 안 된 것'에 적는다.

## 0. 시작
1. `python lab.py start 2-05` 를 실행해 이 교시의 시작 지점을 기록한다.
2. CLAUDE.md 가 있으면 먼저 읽는다.
3. 아래 단계를 순서대로 하나씩 실행하고, 단계마다 결과를 보여 준 뒤 다음 단계로 넘어간다.

## 1. 범위
- 목표: 첫날의 주문을 최종 서버에서 찾아 증거로 답하고, 두 버전 비교표와 README 로 동료가 재현할 수 있게 한다.
- 수정해도 되는 파일:
  - docs/final-report.md
  - docs/review-record.md
  - README.md
  - .claude/skills/count-tests/ (확장 과제)
- 수정하면 안 되는 것: lab.py, lab/, .claude/skills/lab-*, orders.json, docs/baseline-orders.json

## 2. 고정값 (결과를 맞추기 위해 반드시 지킨다)
- 두 버전 이름: Flask + JSON (태그 flask-baseline) / FastAPI + SQLite (태그 fastapi-sqlite)
- 실행 기록으로 확인되지 않은 내용은 '확인 안 됨'으로 따로 적는다.
- README 에는 준비, 이관, 실행(uvicorn main:app), 테스트(pytest) 순서를 쓴다.

## 3. 작업 단계

### 3-1. 최종 판정 실행

```text
python lab.py check 2-05 을 실행해 결과 카드를 보여 줘.
```

### 3-2. 보고서

```text
제출물의 실행 기록(아래)을 근거로 변경 이유와 검증 범위를 정리해 줘.
실행 기록으로 확인되지 않은 내용은 "확인 안 됨"으로 따로 모아 줘.
실행 기록은 lab-results/ 의 결과 카드와 docs/flask-result.txt 를 써.
lab/양식/final-report.md 양식으로 docs/final-report.md 에 저장해.
```

### 3-3. README

```text
README.md 를 동료가 그대로 따라 할 수 있게 새로 써 줘: 준비(가상환경, 의존성, playwright 브라우저) / 기존 주문 이관 / 실행 / 테스트(폴더별 표) / API. 서비스 이름은 쓰지 말고 '주문 서비스'로 쓴다.
```

### 3-4. 리뷰 기록

```text
lab/양식/review-record.md 를 docs/review-record.md 로 복사해 줘. 채택·수정·거절 칸은 수강생이 직접 채운다.
```

### 3-5. 확장 과제: 스킬 만들기

```text
pytest 테스트 함수를 폴더별로 세는 count-tests 스킬을 .claude/skills/count-tests/ 에 만들어 줘 (SKILL.md 와 scripts/count_tests.py). 세는 일은 스크립트가 하고 너는 결과만 표로 정리한다.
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

마지막에 `python lab.py check 2-05` 를 실행하고 결과 카드를 줄이지 말고 그대로 보여 준다.
FAIL 이 있으면 항목마다 원인을 한 줄로 설명한다. tests/ 를 고치거나 단언을 약하게 만들어 통과시키지 않는다. 고칠 방향은 제안만 하고 수강생의 답을 기다린다.
