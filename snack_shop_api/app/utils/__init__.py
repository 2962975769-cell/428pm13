from flask import jsonify
from datetime import datetime, timedelta
import random
import string

def success_response(data=None, message='操作成功', code=200):
    return jsonify({
        'code': code,
        'message': message,
        'data': data
    })

def error_response(message='操作失败', code=400, data=None):
    return jsonify({
        'code': code,
        'message': message,
        'data': data
    })

def generate_order_no():
    now = datetime.now()
    date_str = now.strftime('%Y%m%d%H%M%S')
    random_str = ''.join(random.choices(string.digits, k=6))
    return f'ORD{date_str}{random_str}'

def generate_group_no():
    now = datetime.now()
    date_str = now.strftime('%Y%m%d%H%M%S')
    random_str = ''.join(random.choices(string.digits, k=4))
    return f'GRP{date_str}{random_str}'

def generate_coupon_no():
    now = datetime.now()
    date_str = now.strftime('%Y%m%d')
    random_str = ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))
    return f'CPN{date_str}{random_str}'

def format_datetime(dt):
    if not dt:
        return ''
    return dt.strftime('%Y-%m-%d %H:%M:%S')

def format_date(dt):
    if not dt:
        return ''
    return dt.strftime('%Y-%m-%d')

def parse_bool(value):
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        return value.lower() in ['true', '1', 'yes', 'on']
    return bool(value)

def get_start_end_date(date_str):
    if not date_str:
        return None, None
    try:
        dt = datetime.strptime(date_str, '%Y-%m-%d')
        start = dt.replace(hour=0, minute=0, second=0, microsecond=0)
        end = dt.replace(hour=23, minute=59, second=59, microsecond=999999)
        return start, end
    except:
        return None, None

def days_diff(start_date, end_date):
    if not start_date or not end_date:
        return 0
    if isinstance(start_date, str):
        start_date = datetime.strptime(start_date, '%Y-%m-%d')
    if isinstance(end_date, str):
        end_date = datetime.strptime(end_date, '%Y-%m-%d')
    delta = end_date.date() - start_date.date()
    return delta.days

def add_days(dt, days):
    if not dt:
        return None
    if isinstance(dt, str):
        dt = datetime.strptime(dt, '%Y-%m-%d %H:%M:%S')
    return dt + timedelta(days=days)

def calculate_integral(amount, rate=100):
    return int(amount * rate / 100)
