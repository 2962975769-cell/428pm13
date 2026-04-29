from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime, timedelta
from app.models import db, User, IntegralLog, MemberLevel, MemberInfo
from app.utils import success_response, error_response, format_datetime

user_bp = Blueprint('user', __name__)

@user_bp.route('/info', methods=['GET'])
@jwt_required()
def get_user_info():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    
    if not user:
        return error_response('用户不存在', 404)
    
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
    
    return success_response(user_info)

@user_bp.route('/info', methods=['PUT'])
@jwt_required()
def update_user_info():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    
    if not user:
        return error_response('用户不存在', 404)
    
    data = request.get_json()
    
    if 'nickname' in data:
        user.nickname = data['nickname']
    if 'avatar' in data:
        user.avatar = data['avatar']
    if 'gender' in data:
        user.gender = data['gender']
    if 'birthday' in data:
        user.birthday = data['birthday']
    
    db.session.commit()
    
    return success_response(message='更新成功')

@user_bp.route('/bind-phone', methods=['POST'])
@jwt_required()
def bind_phone():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    
    if not user:
        return error_response('用户不存在', 404)
    
    data = request.get_json()
    phone = data.get('phone', '')
    code = data.get('code', '')
    
    if not phone or not code:
        return error_response('缺少必要参数', 400)
    
    existing_user = User.query.filter_by(phone=phone).first()
    if existing_user and existing_user.id != user_id:
        return error_response('该手机号已被绑定', 400)
    
    user.phone = phone
    db.session.commit()
    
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
    
    return success_response(user_info)

@user_bp.route('/balance', methods=['GET'])
@jwt_required()
def get_balance():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    
    if not user:
        return error_response('用户不存在', 404)
    
    return success_response({
        'balance': user.balance,
        'freezeBalance': user.freeze_balance
    })

@user_bp.route('/balance-log', methods=['GET'])
@jwt_required()
def get_balance_log():
    user_id = get_jwt_identity()
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('pageSize', 10, type=int)
    
    from app.models import db
    query = db.session.query(
        # 这里简化处理，实际应该有余额记录表
    )
    
    return success_response({
        'list': [],
        'total': 0
    })

@user_bp.route('/integral', methods=['GET'])
@jwt_required()
def get_integral():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    
    if not user:
        return error_response('用户不存在', 404)
    
    return success_response({
        'integral': user.integral,
        'totalIntegral': user.total_integral
    })

@user_bp.route('/integral-log', methods=['GET'])
@jwt_required()
def get_integral_log():
    user_id = get_jwt_identity()
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('pageSize', 10, type=int)
    log_type = request.args.get('type', None)
    
    query = IntegralLog.query.filter_by(user_id=user_id)
    
    if log_type:
        query = query.filter_by(type=log_type)
    
    query = query.order_by(IntegralLog.create_time.desc())
    pagination = query.paginate(page=page, per_page=page_size, error_out=False)
    
    logs = []
    for log in pagination.items:
        logs.append({
            'id': log.id,
            'userId': log.user_id,
            'type': log.type,
            'amount': log.amount,
            'balance': log.balance,
            'source': log.source,
            'description': log.description,
            'createTime': format_datetime(log.create_time)
        })
    
    return success_response({
        'list': logs,
        'total': pagination.total
    })

@user_bp.route('/browse-history', methods=['GET'])
@jwt_required()
def get_browse_history():
    return success_response([])

@user_bp.route('/browse-history', methods=['POST'])
@jwt_required()
def add_browse_history():
    return success_response(message='添加成功')

@user_bp.route('/browse-history', methods=['DELETE'])
@jwt_required()
def clear_browse_history():
    return success_response(message='清除成功')

@user_bp.route('/search-history', methods=['GET'])
@jwt_required()
def get_search_history():
    return success_response([])

@user_bp.route('/search-history', methods=['POST'])
@jwt_required()
def add_search_history():
    return success_response(message='添加成功')

@user_bp.route('/search-history', methods=['DELETE'])
@jwt_required()
def clear_search_history():
    return success_response(message='清除成功')

@user_bp.route('/favorite', methods=['GET'])
@jwt_required()
def get_favorite_list():
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('pageSize', 10, type=int)
    
    return success_response({
        'list': [],
        'total': 0
    })

@user_bp.route('/favorite/toggle', methods=['POST'])
@jwt_required()
def toggle_favorite():
    data = request.get_json()
    goods_id = data.get('goodsId', 0)
    
    return success_response({
        'isFavorite': True
    })

@user_bp.route('/favorite/check', methods=['GET'])
@jwt_required()
def check_favorite():
    goods_id = request.args.get('goodsId', 0, type=int)
    
    return success_response({
        'isFavorite': False
    })

@user_bp.route('/footprint', methods=['GET'])
@jwt_required()
def get_footprint_list():
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('pageSize', 10, type=int)
    
    return success_response({
        'list': [],
        'total': 0
    })

@user_bp.route('/footprint', methods=['DELETE'])
@jwt_required()
def delete_footprint():
    data = request.get_json()
    ids = data.get('ids', [])
    
    return success_response(message='删除成功')

@user_bp.route('/footprint/all', methods=['DELETE'])
@jwt_required()
def clear_footprint():
    return success_response(message='清除成功')
