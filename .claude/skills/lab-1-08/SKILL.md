---
name: lab-1-08
description: 1-08 교시 '변경 검토·복구·Flask 기준 버전 남기기' 표준 실습 템플릿. 수강생이 /lab-1-08 를 입력할 때만 실행한다.
disable-model-invocation: true
---

# 1-08 변경 검토·복구·Flask 기준 버전 남기기 — 표준 실습 템플릿

강사와 모든 수강생이 같은 지시로 같은 결과를 관찰하기 위한 템플릿이다. 아래 범위와 고정값을 벗어난 개선은 하지 않는다. 범위 밖에서 고칠 점이 보이면 고치지 말고 보고 마지막의 '확인 안 된 것'에 적는다.

## 0. 시작
1. `python lab.py start 1-08` 를 실행해 이 교시의 시작 지점을 기록한다.
2. CLAUDE.md 가 있으면 먼저 읽는다.
3. 아래 단계를 순서대로 하나씩 실행하고, 단계마다 결과를 보여 준 뒤 다음 단계로 넘어간다.

## 1. 범위
- 목표: 오늘의 변경을 리뷰하고, 실행 결과를 근거로 PR 설명을 쓰고, Flask 기준 버전에 태그를 남긴다.
- 수정해도 되는 파일:
  - docs/review.md
  - docs/pr-description.md
  - docs/flask-result.txt
- 수정하면 안 되는 것: lab.py, lab/, .claude/skills/lab-*, orders.json, docs/baseline-orders.json

## 2. 고정값 (결과를 맞추기 위해 반드시 지킨다)
- 태그 이름: flask-baseline
- 커밋 메시지: refactor: 품목 검증 공통 함수로 추출 (API-01~05, UI-01 통과)
- git restore, git revert, git reset, git push 는 에이전트가 실행하지 않는다. 복구 연습은 수강생이 python lab.py practice 로 만든 연습 저장소에서 직접 한다.

## 3. 작업 단계

### 3-1. diff 리뷰

```text
git diff work/onboarding 의 시작 커밋..HEAD 를 리뷰해 줘. 코드는 고치지 마.
다음 두 가지가 있는지 근거 줄과 함께 찾아 줘.
1) API 응답(상태 코드, 필드 이름, 오류 문장)을 바꾼 줄
2) 테스트 기대값을 약하게 만들거나 단언을 지운 줄
없으면 "없음"이라고 써 줘.
결과를 docs/review.md 에 저장해.
```

### 3-2. 테스트 결과 기록

```text
python lab.py check 1-07 을 실행해 결과 카드 전체를 docs/flask-result.txt 에 그대로 저장해. 요약하거나 고치지 마.
```

### 3-3. PR 설명

```text
현재 브랜치의 git diff 와 커밋 기록, 그리고 오늘 실행한 테스트 결과(아래 붙여 넣음)를 근거로 PR 설명 초안을 써 줘.
절: 요약 / 왜 바꿨나 / 바뀐 파일 / 유지한 동작 / 바뀐 동작 / 검증 근거 / 남은 위험 / 리뷰어가 볼 곳 / 되돌리는 법
규칙:
- 아래 붙여 넣은 실행 결과에 없는 테스트 통과를 주장하지 마.
- "운영 준비 완료", "보안 검토 완료" 같은 말을 쓰지 마.
- 바뀌지 않은 파일을 언급하지 마.
테스트 실행 결과는 docs/flask-result.txt 를 읽어.
lab/양식/pr-description.md 양식으로 docs/pr-description.md 에 저장해.
```

### 3-4. 커밋과 태그 (수강생이 확인 후)

```text
git status 와 git diff --stat 을 보여 주고, 수강생이 확인하면 고정값의 메시지로 커밋하고 flask-baseline 태그를 붙여.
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

마지막에 `python lab.py check 1-08` 를 실행하고 결과 카드를 줄이지 말고 그대로 보여 준다.
FAIL 이 있으면 항목마다 원인을 한 줄로 설명한다. tests/ 를 고치거나 단언을 약하게 만들어 통과시키지 않는다. 고칠 방향은 제안만 하고 수강생의 답을 기다린다.
