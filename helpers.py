# 유틸 함수들
import random
import time


def get_token(request):
    auth = request.headers.get('Authorization')
    if auth == None or not auth.startswith('Bearer '):
        return None
    return auth[7:]


def make_order_id():
    # 주문 번호 만들기
    return 'order-' + str(int(time.time() * 1000)) + '-' + str(random.randint(0, 999))


def check_item(item):
    if not item.get('name'):
        return False
    if not item.get('quantity'):
        return False
    return True


def find_order(orders, id):
    for o in orders:
        if o['id'] == id:
            return o
    return None


# def delete_order(orders, id):
#     for o in orders:
#         if o['id'] == id:
#             orders.remove(o)
