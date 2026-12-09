---
name: lab-2-01
description: 2-01 교시 'FastAPI 이식과 SQLite 이관 계획' 표준 실습 템플릿. 수강생이 /lab-2-01 를 입력할 때만 실행한다.
disable-model-invocation: true
---

# 2-01 FastAPI 이식과 SQLite 이관 계획 — 표준 실습 템플릿

강사와 모든 수강생이 같은 지시로 같은 결과를 관찰하기 위한 템플릿이다. 아래 범위와 고정값을 벗어난 개선은 하지 않는다. 범위 밖에서 고칠 점이 보이면 고치지 말고 보고 마지막의 '확인 안 된 것'에 적는다.

## 0. 시작
1. `python lab.py start 2-01` 를 실행해 이 교시의 시작 지점을 기록한다.
2. CLAUDE.md 가 있으면 먼저 읽는다.
3. 아래 단계를 순서대로 하나씩 실행하고, 단계마다 결과를 보여 준 뒤 다음 단계로 넘어간다.

## 1. 범위
- 목표: Flask 를 FastAPI 로 옮기고 저장소를 SQLite 로 바꾸기 전에 대응표와 조각별 계획을 만들고, 업무 결정을 질문으로 받아 기록한다. 이 교시에는 코드를 쓰지 않는다.
- 수정해도 되는 파일:
  - docs/plan.md
  - docs/decisions.md
  - CLAUDE.md (이식·이관 표준본으로 교체)
- 수정하면 안 되는 것: lab.py, lab/, .claude/skills/lab-*, orders.json, docs/baseline-orders.json

## 2. 고정값 (결과를 맞추기 위해 반드시 지킨다)
- 조각은 두 개로 고정한다: 조각 1 = 메뉴·주문 생성·조회(저장은 orders.json 그대로, 검증 API-01~04), 조각 2 = 부분 수정·로그인·화면 연결 + SQLite 저장소 교체·기존 주문 이관(검증 API-05, UI-01, DB-01~03).
- 로그인·보호·관리자 API 와 CORS 헤더는 동작 그대로 이식하는 것으로 정한다 (강사 결정).
- ID 결정(강사가 업무 담당 역할로 답함): 기존 주문 ID 는 보존, 새 주문은 order-<초>-<16진수 4자리>.
- 전체 재작성 제안 금지. main.py 는 아직 만들지 않는다.

## 3. 작업 단계

### 3-1. 이식 계획 받기 (계획 모드)

```text
너는 Flask 앱을 FastAPI로 옮기고 저장소를 SQLite로 바꾸는 계획을 세우는 리뷰어야. 아직 파일은 수정하지 마.
@app.py @CLAUDE.md @docs/system-overview.md @docs/rules.md 를 근거로 써.
1) 대응표: 기존 메서드·URL / 입력 / 정상 응답 / 오류 응답(코드·필드) / 이식할 위치 / 재사용할 함수
2) 조각별 계획: 조각 1 = 메뉴·주문 생성·조회(저장은 orders.json 그대로), 검증 API-01~04. 조각 2 = 부분 수정·로그인·화면 연결 + SQLite 저장소 교체·기존 주문 이관, 검증 API-05, UI-01, DB-01~03. 조각마다 목표 / 바뀌는 파일 / 위험 / 검증(테스트 ID) / 중단 조건 / 되돌리는 법
3) 꼭 필요한 이전 작업과 선택적 정리를 따로 표시
4) 결정이 필요하거나 모르는 것은 먼저 질문해. 특히 기존 주문 ID 보존과 새 ID 형식, 품목 순서 보관, 트랜잭션 실패 시 응답.
조건: 동작은 Flask 그대로 두고, 전체 재작성 제안 금지.
```

### 3-2. 계획 승인 후 저장 (manual 모드)

```text
승인한 계획은 lab/양식/plan.md 양식으로 docs/plan.md 에, 질문에 대한 결정은 lab/양식/decisions.md 양식으로 docs/decisions.md 에 저장해.
```

### 3-3. CLAUDE.md 갱신

CLAUDE.md 를 아래 이식·이관 표준본으로 통째로 바꿔 줘.

```markdown
# CLAUDE.md

## 이 저장소
피자 주문 웹 서비스. Flask 단일 파일(app.py), 주문은 orders.json에 저장.
정적 화면은 static/. 주문 API: GET/POST /api/orders, GET/PUT /api/orders/<id>, 메뉴: GET /api/daily-menu

## 실행과 테스트
- 서버: `python app.py` (포트 3000). 테스트용 서버는 반드시 복사본 폴더에서 실행한다.
- API 테스트: `$env:BASE_URL="http://127.0.0.1:3000"; python -m pytest tests/api -q`
- UI 테스트: `python -m pytest tests/ui -q --browser chromium`
- FastAPI 서버: `uvicorn main:app --port 8000`
- FastAPI 서버(SQLite): `$env:ORDERS_DB="$env:TEMP\check.db"; uvicorn main:app --port 8000`
- FastAPI 테스트: `$env:BASE_URL="http://127.0.0.1:8000"; python -m pytest tests/api tests/ui -q`
- DB 테스트: `python -m pytest tests/db -q`
- 교시 판정: `python lab.py check <교시>` (복사본에서 서버를 띄워 판정한다)

## 현재 목표 (FastAPI 전환과 SQLite 이관)
서버를 Flask 에서 FastAPI 로 옮기고 저장소를 SQLite 로 바꾼다. 기존 테스트(tests/api, tests/ui)는 수정하지 않는다.
- 조각 1: 메뉴·주문 생성·조회 이식, 저장은 orders.json 그대로. 조각 2: 부분 수정·로그인·화면 + SQLite 교체·기존 주문 이관.
- DB 경로: 환경 변수 ORDERS_DB. 테스트는 항상 빈 임시 DB를 쓴다. orders.db 원본에 테스트를 돌리지 않는다.
- 결정은 docs/decisions.md 를 따른다. 이관은 재실행해도 결과가 같아야 하고, 같은 ID 에 다른 내용이면 덮어쓰지 말고 보고한다.

## 작업 규칙
- 한 번에 한 가지 변경만 한다. 변경 후 관련 테스트를 실행하고 결과를 보고한다.
- 응답의 상태 코드, 필드 이름(success, data, error, message)은 바꾸지 않는다.
- 테스트를 통과시키려고 assert를 지우거나 느슨하게 만들지 않는다. 기대값이 틀렸다고 판단되면 바꾸기 전에 묻는다.
- 가정한 것과 확인한 것을 구분해서 보고한다.
- orders.json 원본과 docs/baseline-orders.json은 수정하지 않는다.
- docs/plan.md 의 조각을 하나씩 실행한다. 계획에 없는 파일을 만들기 전에 묻는다.
- 상태 코드는 Flask 기준이 계약이다. 프레임워크 기본값(예: 422)에 맞춰 테스트를 바꾸지 않는다.
- lab.py, lab/, .claude/skills/lab-* 는 실습 도구다. 수정하지 않는다.

## 사람이 결정할 영역
- 업무 규칙 변경(메뉴 검사, 수량 상한, 상태 전이)
- 로그인·토큰·관리자 기능
- 저장 방식 변경, 주문 ID 형식 변경

## 보고 형식
변경 요약 / 바뀐 파일 / 유지한 동작 / 실행한 검증과 결과 / 남은 일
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

마지막에 `python lab.py check 2-01` 를 실행하고 결과 카드를 줄이지 말고 그대로 보여 준다.
FAIL 이 있으면 항목마다 원인을 한 줄로 설명한다. tests/ 를 고치거나 단언을 약하게 만들어 통과시키지 않는다. 고칠 방향은 제안만 하고 수강생의 답을 기다린다.
