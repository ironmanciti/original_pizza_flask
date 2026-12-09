# main.py (강사 제공 골격: lab/제공코드/main_골격.py → 작업 폴더의 main.py 로 복사해서 쓴다)
import json
import time
from pathlib import Path
from typing import Any

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from validation import validate_items  # 1-07에서 추출한 함수를 모듈로 옮긴 것

BASE_DIR = Path(__file__).parent
ORDERS_FILE = BASE_DIR / "orders.json"   # 상대 경로 문제(D1)를 여기서 함께 정리

DAILY_MENU = [
    {"name": "마르게리타 피자",
     "description": "신선한 토마토, 모차렐라 치즈, 바질을 올린 기본 피자",
     "imageUrl": "assets/origs/margherita.png"},
    {"name": "페퍼로니 피자",
     "description": "페퍼로니와 모차렐라 치즈를 듬뿍 올린 정통 피자",
     "imageUrl": "assets/origs/pepperoni.png"},
    {"name": "콰트로 스타지오니",
     "description": "아티초크, 햄, 버섯, 올리브를 올린 사계절 피자",
     "imageUrl": "assets/origs/quattro.png"},
    {"name": "베지테리언 딜라이트",
     "description": "파프리카, 양파, 버섯, 토마토 등 신선한 채소를 올린 피자",
     "imageUrl": "assets/origs/vegetarian.png"},
    {"name": "바비큐 치킨 피자",
     "description": "구운 치킨에 바비큐 소스, 적양파, 고수를 올린 피자",
     "imageUrl": "assets/origs/bbq-chicken.png"},
]

app = FastAPI()


def load_orders() -> list[dict]:
    if not ORDERS_FILE.exists():
        return []
    return json.loads(ORDERS_FILE.read_text(encoding="utf-8"))


def save_orders(orders: list[dict]) -> None:
    ORDERS_FILE.write_text(json.dumps(orders, indent=2, ensure_ascii=False), encoding="utf-8")


def error(code: int, err: str, message: str) -> JSONResponse:
    return JSONResponse(status_code=code,
                        content={"success": False, "error": err, "message": message})


@app.exception_handler(RequestValidationError)
async def validation_to_400(request: Request, exc: RequestValidationError):
    return error(400, "Bad request", "요청 본문이 올바르지 않습니다")


@app.get("/api/daily-menu")
def get_menu():
    # TODO(2-02): Flask 와 같은 응답 {"success", "data", "message"} 를 돌려준다
    ...


@app.get("/api/orders/{order_id}")
def get_order(order_id: str):
    for o in load_orders():
        if o["id"] == order_id:
            return {"success": True, "data": o, "message": "주문을 조회했습니다"}
    return error(404, "Not found", f"주문 번호 '{order_id}' 을(를) 찾을 수 없습니다")


@app.post("/api/orders", status_code=201)
async def create_order(request: Request):
    try:
        data: dict[str, Any] = await request.json()
    except Exception:
        return error(400, "Bad request", "요청 본문은 JSON 이어야 합니다")
    # TODO(2-02): sender 검사, contents 검사, validate_items 호출, ID 발급, save_orders
    # 오류 문장과 상태 코드는 Flask(app.py)와 한 글자도 다르지 않게 한다
    ...


# TODO(2-03): PUT /api/orders/{order_id}, 로그인·보호 API 는 2번 조각에서 이식한다


# 정적 화면은 API 라우트를 모두 등록한 뒤 마지막에 연결한다
app.mount("/", StaticFiles(directory=BASE_DIR / "static", html=True), name="static")
