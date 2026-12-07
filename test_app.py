# 테스트
from app import app


def test_menu():
    client = app.test_client()
    res = client.get('/api/daily-menu')
    assert res.status_code == 200


def test_order():
    client = app.test_client()
    res = client.post('/api/orders', json={'sender': 'test', 'contents': [{'name': '마르게리타 피자', 'quantity': 1}]})
    assert res.status_code == 201
