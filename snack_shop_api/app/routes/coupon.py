from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime, timedelta
from app.models import db, Coupon, UserCoupon, Goods, GoodsCategory
from app.utils import success_response, error_response, format_datetime, generate_coupon_no

coupon_bp = Blueprint('coupon', __name__)

@coupon_bp.route('/user-list', methods=['GET'])
@jwt_required()
def get_user_coupon_list():
    user_id = get_jwt_identity()
    
    status = request.args.get('status', None)
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('pageSize', 10, type=int)
    
    query = UserCoupon.query.filter_by(user_id=user_id)
    
    if status:
        query = query.filter_by(status=status)
    
    query = query.order_by(UserCoupon.receive_time.desc())
    pagination = query.paginate(page=page, per_page=page_size, error_out=False)
    
    coupons = []
    for uc in pagination.items:
        coupon = Coupon.query.get(uc.coupon_id)
        
        coupons.append({
            'id': uc.id,
            'couponId': uc.coupon_id,
            'couponName': uc.coupon_name,
            'type': uc.type,
            'typeText': uc.type_text,
            'discount': uc.discount,
            'amount': uc.amount,
            'minAmount': uc.min_amount,
            'status': uc.status,
            'statusText': uc.status_text,
            'receiveTime': format_datetime(uc.receive_time),
            'useTime': format_datetime(uc.use_time),
            'expireTime': format_datetime(uc.expire_time),
            'orderId': uc.order_id,
            'orderNo': uc.order_no
        })
    
    return success_response({
        'list': coupons,
        'total': pagination.total
    })

@coupon_bp.route('/available', methods=['GET'])
@jwt_required()
def get_available_coupon_list():
    user_id = get_jwt_identity()
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('pageSize', 10, type=int)
    
    now = datetime.now()
    
    query = Coupon.query.filter(
        db.and_(
            Coupon.status == 1,
            Coupon.remain_quantity > 0,
            Coupon.start_time <= now,
            Coupon.end_time > now
        )
    ).order_by(Coupon.sort.desc(), Coupon.create_time.desc())
    
    pagination = query.paginate(page=page, per_page=page_size, error_out=False)
    
    coupons = []
    for coupon in pagination.items:
        user_received = UserCoupon.query.filter_by(
            user_id=user_id,
            coupon_id=coupon.id
        ).count()
        
        can_receive = coupon.remain_quantity > 0 and user_received < coupon.per_limit
        
        coupons.append({
            'id': coupon.id,
            'name': coupon.name,
            'type': coupon.type,
            'typeText': coupon.type_text,
            'discount': coupon.discount,
            'amount': coupon.amount,
            'minAmount': coupon.min_amount,
            'scope': coupon.scope,
            'scopeText': coupon.scope_text,
            'scopeIds': coupon.scope_ids.split(',') if coupon.scope_ids else [],
            'totalQuantity': coupon.total_quantity,
            'usedQuantity': coupon.used_quantity,
            'remainQuantity': coupon.remain_quantity,
            'perLimit': coupon.per_limit,
            'startTime': format_datetime(coupon.start_time),
            'endTime': format_datetime(coupon.end_time),
            'validityDays': coupon.validity_days,
            'isReceive': user_received > 0,
            'receiveCount': user_received,
            'canReceive': can_receive,
            'description': coupon.description,
            'image': coupon.image
        })
    
    return success_response({
        'list': coupons,
        'total': pagination.total
    })

@coupon_bp.route('/receive', methods=['POST'])
@jwt_required()
def receive_coupon():
    user_id = get_jwt_identity()
    data = request.get_json()
    
    coupon_id = data.get('couponId', 0)
    
    if not coupon_id:
        return error_response('缺少优惠券ID', 400)
    
    coupon = Coupon.query.get(coupon_id)
    
    if not coupon or coupon.status != 1:
        return error_response('优惠券不存在或已下架', 404)
    
    now = datetime.now()
    if coupon.start_time and coupon.start_time > now:
        return error_response('优惠券还未开始领取', 400)
    if coupon.end_time and coupon.end_time <= now:
        return error_response('优惠券已过期', 400)
    
    if coupon.remain_quantity <= 0:
        return error_response('优惠券已被领完', 400)
    
    user_received = UserCoupon.query.filter_by(
        user_id=user_id,
        coupon_id=coupon_id
    ).count()
    
    if user_received >= coupon.per_limit:
        return error_response(f'每人最多领取{coupon.per_limit}张', 400)
    
    expire_time = None
    if coupon.validity_days > 0:
        expire_time = now + timedelta(days=coupon.validity_days)
    else:
        expire_time = coupon.end_time
    
    user_coupon = UserCoupon(
        user_id=user_id,
        coupon_id=coupon.id,
        coupon_name=coupon.name,
        type=coupon.type,
        discount=coupon.discount,
        amount=coupon.amount,
        min_amount=coupon.min_amount,
        status='unused',
        expire_time=expire_time
    )
    db.session.add(user_coupon)
    
    coupon.remain_quantity -= 1
    coupon.used_quantity += 1
    
    db.session.commit()
    
    return success_response({
        'success': True,
        'userCouponId': user_coupon.id
    })

@coupon_bp.route('/<int:coupon_id>', methods=['GET'])
def get_coupon_detail(coupon_id):
    coupon = Coupon.query.get(coupon_id)
    
    if not coupon:
        return error_response('优惠券不存在', 404)
    
    result = {
        'id': coupon.id,
        'name': coupon.name,
        'type': coupon.type,
        'typeText': coupon.type_text,
        'discount': coupon.discount,
        'amount': coupon.amount,
        'minAmount': coupon.min_amount,
        'scope': coupon.scope,
        'scopeText': coupon.scope_text,
        'scopeIds': coupon.scope_ids.split(',') if coupon.scope_ids else [],
        'totalQuantity': coupon.total_quantity,
        'usedQuantity': coupon.used_quantity,
        'remainQuantity': coupon.remain_quantity,
        'perLimit': coupon.per_limit,
        'startTime': format_datetime(coupon.start_time),
        'endTime': format_datetime(coupon.end_time),
        'validityDays': coupon.validity_days,
        'description': coupon.description,
        'image': coupon.image
    }
    
    return success_response(result)

@coupon_bp.route('/order-available', methods=['GET'])
@jwt_required()
def get_order_available_coupons():
    user_id = get_jwt_identity()
    
    order_amount = request.args.get('orderAmount', 0, type=float)
    goods_ids = request.args.getlist('goodsIds')
    
    now = datetime.now()
    
    query = UserCoupon.query.filter(
        db.and_(
            UserCoupon.user_id == user_id,
            UserCoupon.status == 'unused',
            db.or_(
                UserCoupon.expire_time == None,
                UserCoupon.expire_time > now
            )
        )
    )
    
    available_coupons = []
    for uc in query.all():
        if uc.min_amount > order_amount:
            continue
        
        coupon = Coupon.query.get(uc.coupon_id)
        if not coupon:
            continue
        
        if coupon.scope == 'category':
            if not goods_ids:
                continue
            scope_ids = coupon.scope_ids.split(',') if coupon.scope_ids else []
            goods_in_scope = Goods.query.filter(
                db.and_(
                    Goods.id.in_(goods_ids),
                    Goods.category_id.in_([int(id) for id in scope_ids if id])
                )
            ).count() > 0
            if not goods_in_scope:
                continue
        
        elif coupon.scope == 'goods':
            if not goods_ids:
                continue
            scope_ids = coupon.scope_ids.split(',') if coupon.scope_ids else []
            goods_in_scope = Goods.query.filter(
                Goods.id.in_(goods_ids),
                Goods.id.in_([int(id) for id in scope_ids if id])
            ).count() > 0
            if not goods_in_scope:
                continue
        
        discount = 0
        if uc.type == 'full_reduction':
            discount = uc.amount
        elif uc.type == 'discount':
            discount = order_amount * (1 - uc.discount)
        elif uc.type == 'free_shipping':
            discount = 0
        
        available_coupons.append({
            'id': uc.id,
            'couponId': uc.coupon_id,
            'couponName': uc.coupon_name,
            'type': uc.type,
            'typeText': uc.type_text,
            'discount': uc.discount,
            'amount': uc.amount,
            'minAmount': uc.min_amount,
            'discountAmount': round(discount, 2),
            'expireTime': format_datetime(uc.expire_time)
        })
    
    available_coupons.sort(key=lambda x: x['discountAmount'], reverse=True)
    
    return success_response(available_coupons)

@coupon_bp.route('/use', methods=['POST'])
@jwt_required()
def use_coupon():
    user_id = get_jwt_identity()
    data = request.get_json()
    
    order_id = data.get('orderId', 0)
    user_coupon_id = data.get('userCouponId', 0)
    
    if not order_id or not user_coupon_id:
        return error_response('缺少必要参数', 400)
    
    user_coupon = UserCoupon.query.filter_by(
        id=user_coupon_id,
        user_id=user_id,
        status='unused'
    ).first()
    
    if not user_coupon:
        return error_response('优惠券不存在或已使用', 404)
    
    now = datetime.now()
    if user_coupon.expire_time and user_coupon.expire_time <= now:
        return error_response('优惠券已过期', 400)
    
    user_coupon.status = 'used'
    user_coupon.use_time = now
    user_coupon.order_id = order_id
    
    db.session.commit()
    
    return success_response(message='优惠券使用成功')

@coupon_bp.route('/return', methods=['POST'])
@jwt_required()
def return_coupon():
    user_id = get_jwt_identity()
    data = request.get_json()
    
    order_id = data.get('orderId', 0)
    
    if not order_id:
        return error_response('缺少订单ID', 400)
    
    user_coupon = UserCoupon.query.filter_by(
        order_id=order_id,
        user_id=user_id,
        status='used'
    ).first()
    
    if user_coupon:
        user_coupon.status = 'unused'
        user_coupon.use_time = None
        user_coupon.order_id = None
        user_coupon.order_no = ''
        
        db.session.commit()
    
    return success_response(message='优惠券已返还')

@coupon_bp.route('/statistics', methods=['GET'])
@jwt_required()
def get_coupon_statistics():
    user_id = get_jwt_identity()
    
    now = datetime.now()
    
    unused = UserCoupon.query.filter(
        db.and_(
            UserCoupon.user_id == user_id,
            UserCoupon.status == 'unused',
            db.or_(
                UserCoupon.expire_time == None,
                UserCoupon.expire_time > now
            )
        )
    ).count()
    
    used = UserCoupon.query.filter_by(
        user_id=user_id,
        status='used'
    ).count()
    
    expired = UserCoupon.query.filter(
        db.and_(
            UserCoupon.user_id == user_id,
            db.or_(
                UserCoupon.status == 'expired',
                db.and_(
                    UserCoupon.status == 'unused',
                    UserCoupon.expire_time != None,
                    UserCoupon.expire_time <= now
                )
            )
        )
    ).count()
    
    total = UserCoupon.query.filter_by(user_id=user_id).count()
    
    return success_response({
        'unused': unused,
        'used': used,
        'expired': expired,
        'total': total
    })

@coupon_bp.route('/check-validity', methods=['GET'])
@jwt_required()
def check_coupon_validity():
    user_id = get_jwt_identity()
    
    user_coupon_id = request.args.get('userCouponId', 0, type=int)
    order_amount = request.args.get('orderAmount', 0, type=float)
    goods_ids = request.args.getlist('goodsIds')
    
    if not user_coupon_id:
        return error_response('缺少优惠券ID', 400)
    
    user_coupon = UserCoupon.query.filter_by(
        id=user_coupon_id,
        user_id=user_id
    ).first()
    
    if not user_coupon:
        return error_response('优惠券不存在', 404)
    
    if user_coupon.status != 'unused':
        return success_response({
            'valid': False,
            'discount': 0,
            'message': '优惠券已使用'
        })
    
    now = datetime.now()
    if user_coupon.expire_time and user_coupon.expire_time <= now:
        return success_response({
            'valid': False,
            'discount': 0,
            'message': '优惠券已过期'
        })
    
    if order_amount < user_coupon.min_amount:
        return success_response({
            'valid': False,
            'discount': 0,
            'message': f'订单金额需满{user_coupon.min_amount}元才能使用'
        })
    
    coupon = Coupon.query.get(user_coupon.coupon_id)
    if coupon and coupon.scope != 'all':
        if goods_ids:
            if coupon.scope == 'category':
                scope_ids = coupon.scope_ids.split(',') if coupon.scope_ids else []
                goods_in_scope = Goods.query.filter(
                    db.and_(
                        Goods.id.in_(goods_ids),
                        Goods.category_id.in_([int(id) for id in scope_ids if id])
                    )
                ).count() > 0
                if not goods_in_scope:
                    return success_response({
                        'valid': False,
                        'discount': 0,
                        'message': '优惠券不适用于当前商品'
                    })
            elif coupon.scope == 'goods':
                scope_ids = coupon.scope_ids.split(',') if coupon.scope_ids else []
                goods_in_scope = Goods.query.filter(
                    Goods.id.in_(goods_ids),
                    Goods.id.in_([int(id) for id in scope_ids if id])
                ).count() > 0
                if not goods_in_scope:
                    return success_response({
                        'valid': False,
                        'discount': 0,
                        'message': '优惠券不适用于当前商品'
                    })
    
    discount = 0
    if user_coupon.type == 'full_reduction':
        discount = user_coupon.amount
    elif user_coupon.type == 'discount':
        discount = order_amount * (1 - user_coupon.discount)
    elif user_coupon.type == 'free_shipping':
        discount = 0
    
    return success_response({
        'valid': True,
        'discount': round(discount, 2),
        'message': '优惠券可用'
    })

@coupon_bp.route('/recommended', methods=['GET'])
def get_recommended_coupons():
    now = datetime.now()
    
    coupons = Coupon.query.filter(
        db.and_(
            Coupon.status == 1,
            Coupon.remain_quantity > 0,
            Coupon.start_time <= now,
            Coupon.end_time > now
        )
    ).order_by(Coupon.sort.desc()).limit(6).all()
    
    result = []
    for coupon in coupons:
        result.append({
            'id': coupon.id,
            'name': coupon.name,
            'type': coupon.type,
            'typeText': coupon.type_text,
            'discount': coupon.discount,
            'amount': coupon.amount,
            'minAmount': coupon.min_amount,
            'startTime': format_datetime(coupon.start_time),
            'endTime': format_datetime(coupon.end_time),
            'remainQuantity': coupon.remain_quantity,
            'description': coupon.description,
            'image': coupon.image
        })
    
    return success_response(result)

@coupon_bp.route('/category', methods=['GET'])
def get_category_coupons():
    category_id = request.args.get('categoryId', 0, type=int)
    
    if not category_id:
        return success_response([])
    
    now = datetime.now()
    
    coupons = Coupon.query.filter(
        db.and_(
            Coupon.status == 1,
            Coupon.remain_quantity > 0,
            Coupon.start_time <= now,
            Coupon.end_time > now,
            db.or_(
                Coupon.scope == 'all',
                db.and_(
                    Coupon.scope == 'category',
                    Coupon.scope_ids.like(f'%{category_id}%')
                )
            )
        )
    ).order_by(Coupon.sort.desc()).all()
    
    result = []
    for coupon in coupons:
        result.append({
            'id': coupon.id,
            'name': coupon.name,
            'type': coupon.type,
            'typeText': coupon.type_text,
            'discount': coupon.discount,
            'amount': coupon.amount,
            'minAmount': coupon.min_amount,
            'startTime': format_datetime(coupon.start_time),
            'endTime': format_datetime(coupon.end_time),
            'remainQuantity': coupon.remain_quantity,
            'description': coupon.description
        })
    
    return success_response(result)

@coupon_bp.route('/goods', methods=['GET'])
def get_goods_coupons():
    goods_id = request.args.get('goodsId', 0, type=int)
    
    if not goods_id:
        return success_response({
            'available': [],
            'received': []
        })
    
    goods = Goods.query.get(goods_id)
    if not goods:
        return success_response({
            'available': [],
            'received': []
        })
    
    now = datetime.now()
    
    available_query = Coupon.query.filter(
        db.and_(
            Coupon.status == 1,
            Coupon.remain_quantity > 0,
            Coupon.start_time <= now,
            Coupon.end_time > now
        )
    )
    
    available_query = available_query.filter(
        db.or_(
            Coupon.scope == 'all',
            db.and_(
                Coupon.scope == 'category',
                Coupon.scope_ids.like(f'%{goods.category_id}%')
            ),
            db.and_(
                Coupon.scope == 'goods',
                Coupon.scope_ids.like(f'%{goods_id}%')
            )
        )
    )
    
    available_coupons = []
    for coupon in available_query.all():
        available_coupons.append({
            'id': coupon.id,
            'name': coupon.name,
            'type': coupon.type,
            'typeText': coupon.type_text,
            'discount': coupon.discount,
            'amount': coupon.amount,
            'minAmount': coupon.min_amount,
            'startTime': format_datetime(coupon.start_time),
            'endTime': format_datetime(coupon.end_time),
            'remainQuantity': coupon.remain_quantity,
            'description': coupon.description
        })
    
    return success_response({
        'available': available_coupons,
        'received': []
    })

@coupon_bp.route('/center', methods=['GET'])
def get_coupon_center_list():
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('pageSize', 10, type=int)
    
    now = datetime.now()
    
    query = Coupon.query.filter(
        db.and_(
            Coupon.status == 1,
            Coupon.remain_quantity > 0,
            Coupon.start_time <= now,
            Coupon.end_time > now
        )
    ).order_by(Coupon.sort.desc(), Coupon.create_time.desc())
    
    pagination = query.paginate(page=page, per_page=page_size, error_out=False)
    
    coupons = []
    for coupon in pagination.items:
        coupons.append({
            'id': coupon.id,
            'name': coupon.name,
            'type': coupon.type,
            'typeText': coupon.type_text,
            'discount': coupon.discount,
            'amount': coupon.amount,
            'minAmount': coupon.min_amount,
            'scope': coupon.scope,
            'scopeText': coupon.scope_text,
            'totalQuantity': coupon.total_quantity,
            'usedQuantity': coupon.used_quantity,
            'remainQuantity': coupon.remain_quantity,
            'startTime': format_datetime(coupon.start_time),
            'endTime': format_datetime(coupon.end_time),
            'description': coupon.description,
            'image': coupon.image
        })
    
    categories = []
    from app.models import GoodsCategory
    cat_list = GoodsCategory.query.filter_by(level=1, status=1).order_by(GoodsCategory.sort).limit(5).all()
    for cat in cat_list:
        count = Coupon.query.filter(
            db.and_(
                Coupon.status == 1,
                Coupon.remain_quantity > 0,
                Coupon.scope == 'category',
                Coupon.scope_ids.like(f'%{cat.id}%')
            )
        ).count()
        categories.append({
            'id': cat.id,
            'name': cat.name,
            'count': count
        })
    
    return success_response({
        'list': coupons,
        'total': pagination.total,
        'categories': categories
    })
