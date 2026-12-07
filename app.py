# 맛도리 피자 서버
# 실행: python app.py
from flask import Flask, request, jsonify, send_from_directory
import json
import os
import time
import random
import base64
from helpers import *

app = Flask(__name__, static_folder='static', static_url_path='')

# 토큰 (base64로 {"role":"admin"})
TOKEN = 'eyJyb2xlIjoiYWRtaW4ifQ=='

# 사용자 목록
USERS = [{'username': 'user', 'password': 'pass'}]

# 오늘의 메뉴
dailyMenu = [
    {
        "name": "마르게리타 피자",
        "description": "신선한 토마토, 모차렐라 치즈, 바질을 올린 기본 피자",
        "imageUrl": "assets/origs/margherita.png"
    },
    {
        "name": "페퍼로니 피자",
        "description": "페퍼로니와 모차렐라 치즈를 듬뿍 올린 정통 피자",
        "imageUrl": "assets/origs/pepperoni.png"
    },
    {
        "name": "콰트로 스타지오니",
        "description": "아티초크, 햄, 버섯, 올리브를 올린 사계절 피자",
        "imageUrl": "assets/origs/quattro.png"
    },
    {
        "name": "베지테리언 딜라이트",
        "description": "파프리카, 양파, 버섯, 토마토 등 신선한 채소를 올린 피자",
        "imageUrl": "assets/origs/vegetarian.png"
    },
    {
        "name": "바비큐 치킨 피자",
        "description": "구운 치킨에 바비큐 소스, 적양파, 고수를 올린 피자",
        "imageUrl": "assets/origs/bbq-chicken.png"
    }
]

# 주문 목록 (orders.json 파일에서 읽어옴)
orders = []
try:
    f = open('orders.json')
    orders = json.load(f)
    f.close()
except:
    print('orders.json 없음')
    orders = []


def saveOrders():
    f = open('orders.json', 'w')
    json.dump(orders, f, indent=2)
    f.close()


# CORS
@app.after_request
def after_request(response):
    response.headers['Access-Control-Allow-Origin'] = '*'
    response.headers['Access-Control-Allow-Methods'] = 'GET, POST, PUT, DELETE, OPTIONS'
    response.headers['Access-Control-Allow-Headers'] = 'Origin, X-Requested-With, Content-Type, Accept, Authorization'
    return response


@app.route('/')
def home():
    return send_from_directory('static', 'index.html')


# 메뉴 가져오기
@app.route('/api/daily-menu', methods=['GET'])
def get_menu():
    try:
        return jsonify({'success': True, 'data': dailyMenu, 'message': '오늘의 메뉴를 불러왔습니다'})
    except:
        return jsonify({'success': False, 'error': 'Internal server error', 'message': '메뉴를 불러오지 못했습니다'}), 500


# 주문 조회
@app.route('/api/orders/<id>', methods=['GET'])
def get_order(id):
    try:
        order = None
        for o in orders:
            if o['id'] == id:
                order = o
        if order == None:
            return jsonify({'success': False, 'error': 'Not found', 'message': "주문 번호 '" + id + "' 을(를) 찾을 수 없습니다"}), 404
        return jsonify({'success': True, 'data': order, 'message': '주문을 조회했습니다'})
    except:
        return jsonify({'success': False, 'error': 'Internal server error', 'message': '주문을 조회하지 못했습니다'}), 500


# 주문하기
@app.route('/api/orders', methods=['POST'])
def create_order():
    try:
        data = request.get_json()
        sender = data.get('sender')
        contents = data.get('contents')

        if not sender or type(sender) != str or sender.strip() == '':
            return jsonify({'success': False, 'error': 'Bad request', 'message': '주문자 이름(sender)은 비어 있지 않은 문자열이어야 합니다'}), 400

        if not contents or type(contents) != list or len(contents) == 0:
            return jsonify({'success': False, 'error': 'Bad request', 'message': '주문 품목(contents)은 1개 이상이어야 합니다'}), 400

        for item in contents:
            if not item.get('name') or type(item.get('name')) != str or item.get('name').strip() == '':
                return jsonify({'success': False, 'error': 'Bad request', 'message': '각 품목에는 올바른 이름이 있어야 합니다'}), 400
            if not item.get('quantity') or not isinstance(item.get('quantity'), (int, float)) or item.get('quantity') <= 0:
                return jsonify({'success': False, 'error': 'Bad request', 'message': '각 품목의 수량은 0보다 큰 숫자여야 합니다'}), 400

        newOrder = {
            'id': 'order-' + str(int(time.time())),
            'sender': sender.strip(),
            'status': 'RECEIVED',
            'contents': contents
        }
        orders.append(newOrder)
        saveOrders()
        print('새 주문:', newOrder)

        return jsonify({'success': True, 'data': newOrder, 'message': '주문이 접수되었습니다'}), 201
    except Exception as e:
        print(e)
        return jsonify({'success': False, 'error': 'Internal server error', 'message': '주문을 접수하지 못했습니다'}), 500


# 주문 수정
@app.route('/api/orders/<id>', methods=['PUT'])
def update_order(id):
    try:
        data = request.get_json()
        sender = data.get('sender')
        status = data.get('status')
        contents = data.get('contents')

        order = None
        for o in orders:
            if o['id'] == id:
                order = o
        if order == None:
            return jsonify({'success': False, 'error': 'Not found', 'message': "주문 번호 '" + id + "' 을(를) 찾을 수 없습니다"}), 404

        if sender != None:
            if type(sender) != str or sender.strip() == '':
                return jsonify({'success': False, 'error': 'Bad request', 'message': '주문자 이름(sender)은 빈 문자열일 수 없습니다'}), 400
            order['sender'] = sender.strip()

        if status != None:
            if status not in ['RECEIVED', 'DELIVERING', 'DELIVERED', 'CANCELED']:
                return jsonify({'success': False, 'error': 'Bad request', 'message': '상태는 RECEIVED, DELIVERING, DELIVERED, CANCELED 중 하나여야 합니다'}), 400
            order['status'] = status

        if contents != None:
            if type(contents) != list or len(contents) == 0:
                return jsonify({'success': False, 'error': 'Bad request', 'message': '주문 품목(contents)은 빈 목록일 수 없습니다'}), 400
            for item in contents:
                if not item.get('name') or type(item.get('name')) != str or item.get('name').strip() == '':
                    return jsonify({'success': False, 'error': 'Bad request', 'message': '각 품목에는 올바른 이름이 있어야 합니다'}), 400
                if not item.get('quantity') or not isinstance(item.get('quantity'), (int, float)) or item.get('quantity') <= 0:
                    return jsonify({'success': False, 'error': 'Bad request', 'message': '각 품목의 수량은 0보다 큰 숫자여야 합니다'}), 400
            order['contents'] = contents

        saveOrders()
        return jsonify({'success': True, 'data': order, 'message': '주문을 수정했습니다'})
    except Exception as e:
        print(e)
        return jsonify({'success': False, 'error': 'Internal server error', 'message': '주문을 수정하지 못했습니다'}), 500


# 로그인
@app.route('/api/login', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    print('로그인 시도:', username, password)
    for u in USERS:
        if u['username'] == username and u['password'] == password:
            return jsonify({'success': True, 'token': TOKEN})
    return jsonify({'success': False, 'error': 'Invalid credentials'}), 401


# 로그인한 사람만
@app.route('/api/protected', methods=['GET'])
def protected():
    token = get_token(request)
    if token == None or token != TOKEN:
        return jsonify({'success': False, 'error': 'Unauthorized', 'message': '올바른 토큰이 필요합니다'}), 401
    return jsonify({
        'success': True,
        'message': '접근이 허용되었습니다',
        'data': {
            'secretRecipes': ['마르게리타 슈프림', '드래곤 페퍼로니', '블랙 트러플 딜라이트'],
            'staffDiscount': '모든 피자 50% 할인',
            'vipCode': 'PIZZA-VIP-2024',
            'deliveryNote': '배달 기사는 B 출입구 이용'
        }
    })


# 관리자만
@app.route('/api/admin', methods=['GET'])
def admin():
    token = get_token(request)
    if token == None:
        return jsonify({'success': False, 'error': 'Unauthorized', 'message': '토큰이 필요합니다'}), 401
    try:
        payload = json.loads(base64.b64decode(token).decode('utf-8'))
    except:
        return jsonify({'success': False, 'error': 'Unauthorized', 'message': '토큰 형식이 올바르지 않습니다'}), 401
    if payload.get('role') == 'admin':
        return jsonify({'success': True, 'message': '관리자님, 환영합니다!'})
    else:
        return jsonify({'success': False, 'error': 'Forbidden', 'message': '권한이 없습니다'}), 403


if __name__ == '__main__':
    print('🍕 맛도리 피자 API 서버가 3000번 포트에서 실행 중')
    print('🌐 웹 화면: http://localhost:3000')
    app.run(host='0.0.0.0', port=3000, debug=True)
