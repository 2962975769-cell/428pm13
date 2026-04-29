from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime, timedelta
from app.models import db, User, MemberLevel, MemberInfo, IntegralLog, Coupon, UserCoupon
from app.utils import success_response, error_response, format_datetime, calculate_integral
from app.config import Config

member_bp = Blueprint('member', __name__)

@member_bp.route('/info', methods=['GET'])
@jwt_required()
def get_member_info():
    user_id = get_jwt_identity()
    
    user = User.query.get(user_id)
    if not user:
        return error_response('用户不存在', 404)
    
    member_info = MemberInfo.query.filter_by(user_id=user_id).first()
    
    levels = MemberLevel.query.filter_by(status=1).order_by(MemberLevel.level).all()
    
    current_level = None
    next_level = None
    next_level_integral = 0
    progress = 0.0
    
    for i, level in enumerate(levels):
        if user.integral >= level.min_integral and (i == len(levels) - 1 or user.integral < levels[i+1].min_integral):
            current_level = level
            if i < len(levels) - 1:
                next_level = levels[i+1]
                next_level_integral = next_level.min_integral
                if next_level.min_integral > level.min_integral:
                    progress = (user.integral - level.min_integral) / (next_level.min_integral - level.min_integral)
                    progress = min(1.0, max(0.0, progress))
            break
    
    if not current_level and levels:
        current_level = levels[0]
        if len(levels) > 1:
            next_level = levels[1]
            next_level_integral = next_level.min_integral
    
    result = {
        'id': member_info.id if member_info else 0,
        'userId': user_id,
        'levelId': current_level.id if current_level else 0,
        'levelName': current_level.name if current_level else '普通会员',
        'level': current_level.level if current_level else 0,
        'integral': user.integral,
        'totalIntegral': user.total_integral,
        'nextLevelIntegral': next_level_integral,
        'nextLevelName': next_level.name if next_level else '',
        'progress': round(progress, 4),
        'joinTime': format_datetime(member_info.join_time if member_info else user.create_time),
        'lastConsumeTime': format_datetime(member_info.last_consume_time if member_info else None),
        'consumeCount': member_info.consume_count if member_info else 0,
        'consumeAmount': member_info.consume_amount if member_info else 0.0
    }
    
    return success_response(result)

@member_bp.route('/levels', methods=['GET'])
def get_member_level_list():
    levels = MemberLevel.query.filter_by(status=1).order_by(MemberLevel.level).all()
    
    result = []
    for level in levels:
        privileges = []
        if level.privileges:
            import json
            try:
                privileges = json.loads(level.privileges)
            except:
                privileges = []
        
        result.append({
            'id': level.id,
            'name': level.name,
            'level': level.level,
            'minIntegral': level.min_integral,
            'maxIntegral': level.max_integral,
            'icon': level.icon,
            'color': level.color,
            'privileges': privileges,
            'discount': level.discount,
            'freeShipping': level.free_shipping,
            'freeShippingAmount': level.free_shipping_amount,
            'extraIntegral': level.extra_integral,
            'birthdayCoupon': level.birthday_coupon
        })
    
    return success_response(result)

@member_bp.route('/levels/<int:level_id>', methods=['GET'])
def get_member_level_detail(level_id):
    level = MemberLevel.query.get(level_id)
    
    if not level or level.status != 1:
        return error_response('会员等级不存在', 404)
    
    privileges = []
    if level.privileges:
        import json
        try:
            privileges = json.loads(level.privileges)
        except:
            privileges = []
    
    result = {
        'id': level.id,
        'name': level.name,
        'level': level.level,
        'minIntegral': level.min_integral,
        'maxIntegral': level.max_integral,
        'icon': level.icon,
        'color': level.color,
        'privileges': privileges,
        'discount': level.discount,
        'freeShipping': level.free_shipping,
        'freeShippingAmount': level.free_shipping_amount,
        'extraIntegral': level.extra_integral,
        'birthdayCoupon': level.birthday_coupon
    }
    
    return success_response(result)

@member_bp.route('/integral-goods', methods=['GET'])
def get_integral_goods_list():
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('pageSize', 10, type=int)
    
    from app.models import db
    
    return success_response({
        'list': [],
        'total': 0
    })

@member_bp.route('/integral-goods/<int:id>', methods=['GET'])
def get_integral_goods_detail(id):
    return success_response(None)

@member_bp.route('/exchange', methods=['POST'])
@jwt_required()
def exchange_integral_goods():
    user_id = get_jwt_identity()
    data = request.get_json()
    
    goods_id = data.get('goodsId', 0)
    quantity = data.get('quantity', 1)
    address_id = data.get('addressId', 0)
    
    return error_response('积分兑换功能暂未开放', 500)

@member_bp.route('/integral-log', methods=['GET'])
@jwt_required()
def get_integral_log_list():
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

@member_bp.route('/integral-rules', methods=['GET'])
def get_integral_rules():
    rules = [
        {
            'name': '消费积分',
            'description': f'每消费1元获得{Config.INTEGRAL_RATE // 100}积分',
            'integral': Config.INTEGRAL_RATE // 100,
            'type': 'consume'
        },
        {
            'name': '签到积分',
            'description': f'每日签到获得{Config.SIGN_IN_INTEGRAL}积分',
            'integral': Config.SIGN_IN_INTEGRAL,
            'type': 'sign'
        },
        {
            'name': '分享积分',
            'description': '分享商品或活动获得积分',
            'integral': 5,
            'type': 'share'
        },
        {
            'name': '评价积分',
            'description': '订单完成后评价获得积分',
            'integral': 20,
            'type': 'review'
        }
    ]
    
    return success_response({
        'rules': rules
    })

@member_bp.route('/sign-in', methods=['POST'])
@jwt_required()
def sign_in():
    user_id = get_jwt_identity()
    
    user = User.query.get(user_id)
    if not user:
        return error_response('用户不存在', 404)
    
    today = datetime.now().date()
    
    from app.models import db
    
    today_log = IntegralLog.query.filter(
        db.and_(
            IntegralLog.user_id == user_id,
            IntegralLog.source == 'sign_in',
            db.func.date(IntegralLog.create_time) == today
        )
    ).first()
    
    if today_log:
        return error_response('今日已签到', 400)
    
    sign_in_records = IntegralLog.query.filter(
        db.and_(
            IntegralLog.user_id == user_id,
            IntegralLog.source == 'sign_in'
        )
    ).order_by(IntegralLog.create_time.desc()).limit(7).all()
    
    continuous_days = 1
    for i, record in enumerate(sign_in_records):
        record_date = record.create_time.date()
        expected_date = today - timedelta(days=i+1)
        if record_date == expected_date:
            continuous_days += 1
        else:
            break
    
    integral_earned = Config.SIGN_IN_INTEGRAL
    if continuous_days >= 7:
        integral_earned = Config.SIGN_IN_INTEGRAL * 2
    
    user.integral += integral_earned
    user.total_integral += integral_earned
    
    integral_log = IntegralLog(
        user_id=user_id,
        type='income',
        amount=integral_earned,
        balance=user.integral,
        source='sign_in',
        description=f'每日签到获得{integral_earned}积分（连续{continuous_days}天）'
    )
    db.session.add(integral_log)
    
    total_days = IntegralLog.query.filter_by(
        user_id=user_id,
        source='sign_in'
    ).count() + 1
    
    db.session.commit()
    
    return success_response({
        'signed': True,
        'integral': integral_earned,
        'continuousDays': continuous_days,
        'totalDays': total_days,
        'todaySigned': True,
        'nextSignIntegral': Config.SIGN_IN_INTEGRAL * 2 if continuous_days + 1 >= 7 else Config.SIGN_IN_INTEGRAL
    })

@member_bp.route('/sign-in/status', methods=['GET'])
@jwt_required()
def get_sign_in_status():
    user_id = get_jwt_identity()
    
    user = User.query.get(user_id)
    if not user:
        return error_response('用户不存在', 404)
    
    today = datetime.now().date()
    
    from app.models import db
    
    today_log = IntegralLog.query.filter(
        db.and_(
            IntegralLog.user_id == user_id,
            IntegralLog.source == 'sign_in',
            db.func.date(IntegralLog.create_time) == today
        )
    ).first()
    
    today_signed = today_log is not None
    
    sign_in_records = IntegralLog.query.filter(
        db.and_(
            IntegralLog.user_id == user_id,
            IntegralLog.source == 'sign_in'
        )
    ).order_by(IntegralLog.create_time.desc()).limit(7).all()
    
    continuous_days = 0
    if today_signed:
        continuous_days = 1
    
    for i, record in enumerate(sign_in_records):
        record_date = record.create_time.date()
        if today_signed:
            expected_date = today - timedelta(days=i+1)
        else:
            expected_date = today - timedelta(days=i)
        
        if record_date == expected_date:
            continuous_days += 1
        else:
            break
    
    total_days = IntegralLog.query.filter_by(
        user_id=user_id,
        source='sign_in'
    ).count()
    
    this_month_start = today.replace(day=1)
    this_month_sign_days = IntegralLog.query.filter(
        db.and_(
            IntegralLog.user_id == user_id,
            IntegralLog.source == 'sign_in',
            IntegralLog.create_time >= this_month_start
        )
    ).count()
    
    sign_records = []
    for day in range(6, -1, -1):
        date = today - timedelta(days=day)
        log = IntegralLog.query.filter(
            db.and_(
                IntegralLog.user_id == user_id,
                IntegralLog.source == 'sign_in',
                db.func.date(IntegralLog.create_time) == date
            )
        ).first()
        
        sign_records.append({
            'date': date.strftime('%Y-%m-%d'),
            'signed': log is not None,
            'integral': log.amount if log else 0
        })
    
    return success_response({
        'todaySigned': today_signed,
        'continuousDays': continuous_days,
        'totalDays': total_days,
        'thisMonthSignDays': this_month_sign_days,
        'signRecords': sign_records
    })

@member_bp.route('/statistics', methods=['GET'])
@jwt_required()
def get_member_statistics():
    user_id = get_jwt_identity()
    
    user = User.query.get(user_id)
    if not user:
        return error_response('用户不存在', 404)
    
    member_info = MemberInfo.query.filter_by(user_id=user_id).first()
    
    levels = MemberLevel.query.filter_by(status=1).order_by(MemberLevel.level).all()
    
    current_level = None
    next_level = None
    next_level_need_integral = 0
    progress = 0.0
    
    for i, level in enumerate(levels):
        if user.integral >= level.min_integral and (i == len(levels) - 1 or user.integral < levels[i+1].min_integral):
            current_level = level
            if i < len(levels) - 1:
                next_level = levels[i+1]
                next_level_need_integral = next_level.min_integral - user.integral
                if next_level.min_integral > level.min_integral:
                    progress = (user.integral - level.min_integral) / (next_level.min_integral - level.min_integral)
                    progress = min(1.0, max(0.0, progress))
            break
    
    if not current_level and levels:
        current_level = levels[0]
    
    join_days = 0
    if user.create_time:
        delta = datetime.now() - user.create_time
        join_days = delta.days
    
    from app.models import Order
    
    total_orders = Order.query.filter_by(
        user_id=user_id,
        status=Order.STATUS_COMPLETED
    ).count()
    
    result = {
        'totalIntegral': user.total_integral,
        'availableIntegral': user.integral,
        'totalConsume': member_info.consume_amount if member_info else 0.0,
        'totalOrders': total_orders,
        'levelName': current_level.name if current_level else '普通会员',
        'joinDays': join_days,
        'nextLevel': {
            'name': next_level.name if next_level else '',
            'needIntegral': next_level_need_integral,
            'progress': round(progress, 4)
        } if next_level else None
    }
    
    return success_response(result)

@member_bp.route('/use-integral', methods=['POST'])
@jwt_required()
def use_integral():
    user_id = get_jwt_identity()
    data = request.get_json()
    
    order_id = data.get('orderId', 0)
    amount = data.get('amount', 0)
    
    if amount <= 0:
        return error_response('积分数量必须大于0', 400)
    
    user = User.query.get(user_id)
    if not user:
        return error_response('用户不存在', 404)
    
    if user.integral < amount:
        return error_response('积分不足', 400)
    
    user.integral -= amount
    
    integral_log = IntegralLog(
        user_id=user_id,
        type='expense',
        amount=amount,
        balance=user.integral,
        source='order',
        description=f'订单{order_id}使用积分抵扣',
        order_id=order_id
    )
    db.session.add(integral_log)
    
    db.session.commit()
    
    return success_response(message='积分使用成功')

@member_bp.route('/refund-integral', methods=['POST'])
@jwt_required()
def refund_integral():
    user_id = get_jwt_identity()
    data = request.get_json()
    
    order_id = data.get('orderId', 0)
    
    from app.models import db
    
    integral_logs = IntegralLog.query.filter_by(
        user_id=user_id,
        order_id=order_id,
        type='expense'
    ).all()
    
    total_refund = 0
    for log in integral_logs:
        total_refund += log.amount
        
        user = User.query.get(user_id)
        if user:
            user.integral += log.amount
            
            new_log = IntegralLog(
                user_id=user_id,
                type='income',
                amount=log.amount,
                balance=user.integral,
                source='refund',
                description=f'订单{order_id}取消，积分返还',
                order_id=order_id
            )
            db.session.add(new_log)
    
    db.session.commit()
    
    return success_response({
        'refunded': total_refund
    })

@member_bp.route('/birthday-coupon', methods=['GET'])
@jwt_required()
def get_birthday_coupon():
    user_id = get_jwt_identity()
    
    user = User.query.get(user_id)
    if not user:
        return error_response('用户不存在', 404)
    
    if not user.birthday:
        return success_response({
            'available': False
        })
    
    today = datetime.now().date()
    birthday = datetime.strptime(user.birthday, '%Y-%m-%d').date()
    
    if today.month != birthday.month or today.day != birthday.day:
        return success_response({
            'available': False
        })
    
    member_info = MemberInfo.query.filter_by(user_id=user_id).first()
    
    if not member_info:
        return success_response({
            'available': False
        })
    
    levels = MemberLevel.query.filter_by(status=1).all()
    current_level = None
    for level in levels:
        if level.level == member_info.level:
            current_level = level
            break
    
    if not current_level or not current_level.birthday_coupon:
        return success_response({
            'available': False
        })
    
    coupon_amount = 50
    min_amount = 200
    
    existing_coupon = UserCoupon.query.filter(
        db.and_(
            UserCoupon.user_id == user_id,
            UserCoupon.coupon_name == '生日专属优惠券',
            db.func.strftime('%Y-%m', UserCoupon.receive_time) == today.strftime('%Y-%m')
        )
    ).first()
    
    if existing_coupon:
        return success_response({
            'available': True,
            'coupon': {
                'id': existing_coupon.id,
                'name': existing_coupon.coupon_name,
                'amount': existing_coupon.amount,
                'minAmount': existing_coupon.min_amount,
                'expireDate': format_datetime(existing_coupon.expire_time)
            }
        })
    
    coupon = Coupon(
        name='生日专属优惠券',
        type='full_reduction',
        amount=coupon_amount,
        min_amount=min_amount,
        scope='all',
        total_quantity=1,
        remain_quantity=1,
        start_time=datetime.now(),
        end_time=datetime.now() + timedelta(days=30),
        description='生日快乐！这是为您准备的生日专属优惠券'
    )
    db.session.add(coupon)
    db.session.flush()
    
    user_coupon = UserCoupon(
        user_id=user_id,
        coupon_id=coupon.id,
        coupon_name=coupon.name,
        type=coupon.type,
        amount=coupon.amount,
        min_amount=coupon.min_amount,
        status='unused',
        expire_time=coupon.end_time
    )
    db.session.add(user_coupon)
    
    db.session.commit()
    
    return success_response({
        'available': True,
        'coupon': {
            'id': user_coupon.id,
            'name': user_coupon.coupon_name,
            'amount': user_coupon.amount,
            'minAmount': user_coupon.min_amount,
            'expireDate': format_datetime(user_coupon.expire_time)
        }
    })

@member_bp.route('/growth', methods=['GET'])
@jwt_required()
def get_member_growth():
    user_id = get_jwt_identity()
    
    user = User.query.get(user_id)
    if not user:
        return error_response('用户不存在', 404)
    
    levels = MemberLevel.query.filter_by(status=1).order_by(MemberLevel.level).all()
    
    current_level = None
    next_level = None
    progress = 0.0
    
    for i, level in enumerate(levels):
        if user.integral >= level.min_integral and (i == len(levels) - 1 or user.integral < levels[i+1].min_integral):
            current_level = level
            if i < len(levels) - 1:
                next_level = levels[i+1]
                if next_level.min_integral > level.min_integral:
                    progress = (user.integral - level.min_integral) / (next_level.min_integral - level.min_integral)
                    progress = min(1.0, max(0.0, progress))
            break
    
    if not current_level and levels:
        current_level = levels[0]
    
    growth_history = []
    integral_logs = IntegralLog.query.filter_by(
        user_id=user_id,
        type='income'
    ).order_by(IntegralLog.create_time.desc()).limit(20).all()
    
    for log in integral_logs:
        growth_history.append({
            'date': format_datetime(log.create_time),
            'type': log.source,
            'description': log.description,
            'integral': log.amount
        })
    
    result = {
        'currentLevel': {
            'name': current_level.name if current_level else '普通会员',
            'icon': current_level.icon if current_level else '',
            'integral': user.integral
        },
        'nextLevel': {
            'name': next_level.name if next_level else '',
            'icon': next_level.icon if next_level else '',
            'needIntegral': next_level.min_integral - user.integral if next_level else 0
        } if next_level else None,
        'progress': round(progress, 4),
        'growthHistory': growth_history
    }
    
    return success_response(result)
