# وارد کردن pytest
import pytest

# وارد کردن اپ Flask
from fruit_inventory_service import app, available_fruits


@pytest.fixture(autouse=True)
def clear_storage():
    """پاک کردن انبار قبل از هر تست"""
    available_fruits.clear()
    yield
    available_fruits.clear()


@pytest.fixture
def client():
    """ساخت کلاینت تست Flask"""
    return app.test_client()


# ============= تست سلامت =============

def test_health(client):
    """سرویس باید پاسخ ok برگرداند"""
    response = client.get('/health')
    assert response.status_code == 200
    assert response.get_json()['status'] == 'ok'


# ============= تست افزودن =============

def test_add_fruit(client):
    """افزودن یک میوه‌ی جدید"""
    response = client.post('/fruits', json={'name': 'apple'})
    assert response.status_code == 201
    data = response.get_json()
    assert data['name'] == 'apple'
    assert 'apple' in data['available']


def test_add_duplicate_fruit(client):
    """افزودن میوه‌ی تکراری نباید خطا بدهد"""
    client.post('/fruits', json={'name': 'apple'})
    response = client.post('/fruits', json={'name': 'apple'})
    assert response.status_code == 201
    data = response.get_json()
    assert 'از قبل موجود بود' in data['message']


def test_add_empty_name(client):
    """نام خالی باید 400 برگرداند"""
    response = client.post('/fruits', json={'name': ''})
    assert response.status_code == 400


def test_add_missing_name(client):
    """نبود فیلد name باید 400 برگرداند"""
    response = client.post('/fruits', json={})
    assert response.status_code == 400


# ============= تست لیست =============

def test_list_empty(client):
    """لیست انبار خالی"""
    response = client.get('/fruits')
    assert response.status_code == 200
    data = response.get_json()
    assert data['count'] == 0
    assert data['fruits'] == []


def test_list_with_items(client):
    """لیست با چند میوه"""
    client.post('/fruits', json={'name': 'banana'})
    client.post('/fruits', json={'name': 'apple'})
    response = client.get('/fruits')
    data = response.get_json()
    assert data['count'] == 2
    assert data['fruits'] == ['apple', 'banana']  # مرتب‌شده


# ============= تست بررسی وجود =============

def test_check_fruit_exists(client):
    """میوه‌ی موجود باید available=true بدهد"""
    client.post('/fruits', json={'name': 'apple'})
    response = client.get('/fruits/apple')
    assert response.status_code == 200
    assert response.get_json()['available'] is True

def test_check_fruit_not_exists(client):
    """میوه‌ی ناموجود باید available=false بدهد"""
    response = client.get('/fruits/mango')
    assert response.status_code == 200
    assert response.get_json()['available'] is False


# ============= تست حذف =============

def test_delete_fruit(client):
    """حذف میوه‌ی موجود"""
    client.post('/fruits', json={'name': 'apple'})
    response = client.delete('/fruits/apple')
    assert response.status_code == 200
    assert 'apple' not in response.get_json()['available']


def test_delete_nonexistent(client):
    """حذف میوه‌ی ناموجود باید 404 بدهد"""
    response = client.delete('/fruits/mango')
    assert response.status_code == 404


# ============= تست افزودن گروهی =============

def test_bulk_add(client):
    """افزودن گروهی با چند میوه"""
    response = client.post('/fruits/bulk', json={'names': ['apple', 'banana']})
    assert response.status_code == 201
    data = response.get_json()
    assert set(data['added']) == {'apple', 'banana'}
    assert data['skipped'] == []


def test_bulk_with_duplicates(client):
    """افزودن گروهی با تکراری"""
    response = client.post('/fruits/bulk', json={'names': ['apple', 'apple']})
    data = response.get_json()
    assert data['added'] == ['apple']
    assert data['skipped'] == ['apple']


def test_bulk_invalid_input(client):
    """ورودی نامعتبر برای bulk"""
    response = client.post('/fruits/bulk', json={'names': 'not-a-list'})
    assert response.status_code == 400


# ============= تست آمار =============

def test_statistics_empty(client):
    """آمار انبار خالی"""
    response = client.get('/fruits/statistics')
    data = response.get_json()
    assert data['total'] == 0
    assert data['empty'] is True


def test_statistics_with_items(client):
    """آمار انبار غیرخالی"""
    client.post('/fruits', json={'name': 'apple'})
    client.post('/fruits', json={'name': 'banana'})
    response = client.get('/fruits/statistics')
    data = response.get_json()
    assert data['total'] == 2
    assert data['empty'] is False


# ============= تست خطاهای سراسری =============

def test_not_found_route(client):
    """مسیر ناموجود باید 404 بدهد"""
    response = client.get('/nonexistent')
    assert response.status_code == 404
    assert 'error' in response.get_json()


def test_method_not_allowed(client):
    """متد غیرمجاز باید 405 بدهد"""
    response = client.patch('/fruits')
    assert response.status_code == 405