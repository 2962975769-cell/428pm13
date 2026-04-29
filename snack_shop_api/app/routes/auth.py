from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from datetime import datetime, timedelta
from app.models import db, User, Merchant, Store
from app.utils import success_response, error_response

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/wx-login', methods=['POST'])
def wx_login():
    data = request.get_json()
    code = data.get('code', '')
    
    if not code:
        return error_response('缺少code参数', 400)
    
    mock_openid = f'wx_{code}_mock_openid'
    
    user = User.query.filter_by(openid=mock_openid).first()
    is_new_user = False
    
    if not user:
        user = User(
            nickname='微信用户',
            avatar='',
            openid=mock_openid,
            integral=0,
            total_integral=0,
            member_level=0,
            member_name='普通会员',
            is_merchant=False
        )
        db.session.add(user)
        db.session.commit()
        is_new_user = True
    
    access_token = create_access_token(identity=user.id)
    
    user_info = {
        'id': user.id,
        'nickname': user.nickname,
        'avatar': user.avatar,
        'phone': user.phone or '',
        'gender': user.gender,
        'birthday': user.birthday or '',
        'balance': user.balance,
        'integral': user.integral,
        'memberLevel': user.member_level,
        'memberName': user.member_name,
        'isMerchant': user.is_merchant
    }
    
    return success_response({
        'token': access_token,
        'isNewUser': is_new_user,
        'userInfo': user_info if not is_new_user else None
    })

@auth_bp.route('/phone-login', methods=['POST'])
def phone_login():
    data = request.get_json()
    phone = data.get('phone', '')
    code = data.get('code', '')
    
    if not phone or not code:
        return error_response('缺少必要参数', 400)
    
    if code != '123456' and len(code) != 6:
        return error_response('验证码错误', 400)
    
    user = User.query.filter_by(phone=phone).first()
    is_new_user = False
    
    if not user:
        user = User(
            nickname=f'用户{phone[-4:]}',
            avatar='',
            phone=phone,
            integral=0,
            total_integral=0,
            member_level=0,
            member_name='普通会员',
            is_merchant=False
        )
        db.session.add(user)
        db.session.commit()
        is_new_user = True
    
    access_token = create_access_token(identity=user.id)
    
    user_info = {
        'id': user.id,
        'nickname': user.nickname,
        'avatar': user.avatar,
        'phone': user.phone,
        'gender': user.gender,
        'birthday': user.birthday or '',
        'balance': user.balance,
        'integral': user.integral,
        'memberLevel': user.member_level,
        'memberName': user.member_name,
        'isMerchant': user.is_merchant
    }
    
    return success_response({
        'token': access_token,
        'userInfo': user_info
    })

@auth_bp.route('/send-sms', methods=['POST'])
def send_sms():
    data = request.get_json()
    phone = data.get('phone', '')
    sms_type = data.get('type', 'login')
    
    if not phone:
        return error_response('手机号不能为空', 400)
    
    print(f'[模拟发送短信] 手机号: {phone}, 类型: {sms_type}, 验证码: 123456')
    
    return success_response(message='验证码已发送')

@auth_bp.route('/wx-phone', methods=['POST'])
def wx_phone():
    data = request.get_json()
    code = data.get('code', '')
    
    if not code:
        return error_response('缺少code参数', 400)
    
    mock_phone = f'138{code[-6:] if len(code) >= 6 else "000000"}'
    
    return success_response({
        'phone': mock_phone
    })

@auth_bp.route('/logout', methods=['POST'])
@jwt_required()
def logout():
    return success_response(message='退出登录成功')
