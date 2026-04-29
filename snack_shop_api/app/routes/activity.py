from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime, timedelta
from app.models import db, Activity, GroupItem, GroupMember, Order, OrderItem, Goods, GoodsSku, User, IntegralLog
from app.utils import success_response, error_response, format_datetime, generate_group_no
from app.config import Config

activity_bp = Blueprint('activity', __name__)

@activity_bp.route('/seckill/list', methods=['GET'])
def get_seckill_list():
    status = request.args.get('status', None)
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('pageSize', 10, type=int)
    
    now = datetime.now()
    
    query = Activity.query.filter_by(type='seckill')
    
    if status == 'pending':
        query = query.filter(Activity.start_time > now)
    elif status == 'active':
        query = query.filter(
            db.and_(
                Activity.start_time <= now,
                Activity.end_time > now
            )
        )
    elif status == 'ended':
        query = query.filter(Activity.end_time <= now)
    
    query = query.order_by(Activity.start_time.desc())
    pagination = query.paginate(page=page, per_page=page_size, error_out=False)
    
    activities = []
    for activity in pagination.items:
        activities.append({
            'id': activity.id,
            'name': activity.name,
            'type': activity.type,
            'typeText': activity.type_text,
            'goodsId': activity.goods_id,
            'goodsName': activity.goods_name,
            'goodsImage': activity.goods_image,
            'skuId': activity.sku_id,
            'skuName': activity.sku_name,
            'originalPrice': activity.original_price,
            'seckillPrice': activity.activity_price,
            'totalStock': activity.total_stock,
            'sellStock': activity.sell_stock,
            'remainStock': activity.remain_stock,
            'limitQuantity': activity.limit_quantity,
            'perLimit': activity.per_limit,
            'startTime': format_datetime(activity.start_time),
            'endTime': format_datetime(activity.end_time),
            'status': activity.status,
            'isStart': activity.is_start,
            'isEnd': activity.is_end,
            'countdown': activity.countdown
        })
    
    return success_response({
        'list': activities,
        'total': pagination.total
    })

@activity_bp.route('/seckill/current', methods=['GET'])
def get_current_seckill():
    now = datetime.now()
    
    current_activities = Activity.query.filter(
        db.and_(
            Activity.type == 'seckill',
            Activity.start_time <= now,
            Activity.end_time > now,
            Activity.remain_stock > 0
        )
    ).order_by(Activity.end_time).all()
    
    next_activities = Activity.query.filter(
        db.and_(
            Activity.type == 'seckill',
            Activity.start_time > now,
            Activity.remain_stock > 0
        )
    ).order_by(Activity.start_time).limit(10).all()
    
    countdown = 0
    if next_activities:
        next_start = next_activities[0].start_time
        if next_start > now:
            countdown = int((next_start - now).total_seconds())
    
    current_list = []
    for activity in current_activities:
        current_list.append({
            'id': activity.id,
            'name': activity.name,
            'type': activity.type,
            'goodsId': activity.goods_id,
            'goodsName': activity.goods_name,
            'goodsImage': activity.goods_image,
            'originalPrice': activity.original_price,
            'seckillPrice': activity.activity_price,
            'totalStock': activity.total_stock,
            'sellStock': activity.sell_stock,
            'remainStock': activity.remain_stock,
            'startTime': format_datetime(activity.start_time),
            'endTime': format_datetime(activity.end_time),
            'countdown': activity.countdown
        })
    
    next_list = []
    for activity in next_activities:
        next_list.append({
            'id': activity.id,
            'name': activity.name,
            'type': activity.type,
            'goodsId': activity.goods_id,
            'goodsName': activity.goods_name,
            'goodsImage': activity.goods_image,
            'originalPrice': activity.original_price,
            'seckillPrice': activity.activity_price,
            'totalStock': activity.total_stock,
            'startTime': format_datetime(activity.start_time),
            'endTime': format_datetime(activity.end_time)
        })
    
    return success_response({
        'current': current_list,
        'next': next_list,
        'countdown': countdown
    })

@activity_bp.route('/seckill/<int:activity_id>', methods=['GET'])
def get_seckill_detail(activity_id):
    activity = Activity.query.filter_by(id=activity_id, type='seckill').first()
    
    if not activity:
        return error_response('活动不存在', 404)
    
    result = {
        'id': activity.id,
        'name': activity.name,
        'type': activity.type,
        'typeText': activity.type_text,
        'goodsId': activity.goods_id,
        'goodsName': activity.goods_name,
        'goodsImage': activity.goods_image,
        'skuId': activity.sku_id,
        'skuName': activity.sku_name,
        'originalPrice': activity.original_price,
        'seckillPrice': activity.activity_price,
        'totalStock': activity.total_stock,
        'sellStock': activity.sell_stock,
        'remainStock': activity.remain_stock,
        'limitQuantity': activity.limit_quantity,
        'perLimit': activity.per_limit,
        'startTime': format_datetime(activity.start_time),
        'endTime': format_datetime(activity.end_time),
        'status': activity.status,
        'isStart': activity.is_start,
        'isEnd': activity.is_end,
        'countdown': activity.countdown,
        'description': activity.description
    }
    
    return success_response(result)

@activity_bp.route('/group/list', methods=['GET'])
def get_group_list():
    status = request.args.get('status', None)
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('pageSize', 10, type=int)
    
    now = datetime.now()
    
    query = Activity.query.filter_by(type='group')
    
    if status == 'pending':
        query = query.filter(Activity.start_time > now)
    elif status == 'active':
        query = query.filter(
            db.and_(
                Activity.start_time <= now,
                Activity.end_time > now
            )
        )
    elif status == 'ended':
        query = query.filter(Activity.end_time <= now)
    
    query = query.order_by(Activity.start_time.desc())
    pagination = query.paginate(page=page, per_page=page_size, error_out=False)
    
    activities = []
    for activity in pagination.items:
        progress_groups = GroupItem.query.filter(
            db.and_(
                GroupItem.activity_id == activity.id,
                GroupItem.status == 'progressing'
            )
        ).limit(5).all()
        
        groups = []
        for group in progress_groups:
            members = GroupMember.query.filter_by(group_id=group.id).all()
            member_list = []
            for member in members:
                member_list.append({
                    'id': member.id,
                    'groupId': member.group_id,
                    'userId': member.user_id,
                    'userName': member.user_name,
                    'userAvatar': member.user_avatar,
                    'isLeader': member.is_leader,
                    'joinTime': format_datetime(member.join_time)
                })
            
            groups.append({
                'id': group.id,
                'activityId': group.activity_id,
                'groupNo': group.group_no,
                'leaderId': group.leader_id,
                'leaderName': group.leader_name,
                'leaderAvatar': group.leader_avatar,
                'currentCount': group.current_count,
                'needCount': group.need_count,
                'expireTime': format_datetime(group.expire_time),
                'status': group.status,
                'statusText': group.status_text,
                'members': member_list
            })
        
        activities.append({
            'id': activity.id,
            'name': activity.name,
            'type': activity.type,
            'typeText': activity.type_text,
            'goodsId': activity.goods_id,
            'goodsName': activity.goods_name,
            'goodsImage': activity.goods_image,
            'skuId': activity.sku_id,
            'skuName': activity.sku_name,
            'originalPrice': activity.original_price,
            'groupPrice': activity.activity_price,
            'groupCount': activity.group_count,
            'totalStock': activity.total_stock,
            'sellStock': activity.sell_stock,
            'remainStock': activity.remain_stock,
            'perLimit': activity.per_limit,
            'startTime': format_datetime(activity.start_time),
            'endTime': format_datetime(activity.end_time),
            'validHours': activity.valid_hours,
            'status': activity.status,
            'statusText': activity.status_text,
            'groups': groups,
            'isStart': activity.is_start,
            'isEnd': activity.is_end,
            'countdown': activity.countdown
        })
    
    return success_response({
        'list': activities,
        'total': pagination.total
    })

@activity_bp.route('/group/<int:activity_id>', methods=['GET'])
def get_group_detail(activity_id):
    activity = Activity.query.filter_by(id=activity_id, type='group').first()
    
    if not activity:
        return error_response('活动不存在', 404)
    
    progress_groups = GroupItem.query.filter(
        db.and_(
            GroupItem.activity_id == activity.id,
            GroupItem.status == 'progressing'
        )
    ).limit(10).all()
    
    groups = []
    for group in progress_groups:
        members = GroupMember.query.filter_by(group_id=group.id).all()
        member_list = []
        for member in members:
            member_list.append({
                'id': member.id,
                'groupId': member.group_id,
                'userId': member.user_id,
                'userName': member.user_name,
                'userAvatar': member.user_avatar,
                'isLeader': member.is_leader,
                'joinTime': format_datetime(member.join_time)
            })
        
        groups.append({
            'id': group.id,
            'activityId': group.activity_id,
            'groupNo': group.group_no,
            'leaderId': group.leader_id,
            'leaderName': group.leader_name,
            'leaderAvatar': group.leader_avatar,
            'currentCount': group.current_count,
            'needCount': group.need_count,
            'expireTime': format_datetime(group.expire_time),
            'status': group.status,
            'statusText': group.status_text,
            'members': member_list
        })
    
    result = {
        'id': activity.id,
        'name': activity.name,
        'type': activity.type,
        'typeText': activity.type_text,
        'goodsId': activity.goods_id,
        'goodsName': activity.goods_name,
        'goodsImage': activity.goods_image,
        'skuId': activity.sku_id,
        'skuName': activity.sku_name,
        'originalPrice': activity.original_price,
        'groupPrice': activity.activity_price,
        'groupCount': activity.group_count,
        'totalStock': activity.total_stock,
        'sellStock': activity.sell_stock,
        'remainStock': activity.remain_stock,
        'perLimit': activity.per_limit,
        'startTime': format_datetime(activity.start_time),
        'endTime': format_datetime(activity.end_time),
        'validHours': activity.valid_hours,
        'status': activity.status,
        'statusText': activity.status_text,
        'groups': groups,
        'description': activity.description,
        'isStart': activity.is_start,
        'isEnd': activity.is_end,
        'countdown': activity.countdown
    }
    
    return success_response(result)

@activity_bp.route('/group/item/<int:group_id>', methods=['GET'])
def get_group_item_detail(group_id):
    group = GroupItem.query.get(group_id)
    
    if not group:
        return error_response('拼团不存在', 404)
    
    activity = Activity.query.get(group.activity_id)
    
    members = GroupMember.query.filter_by(group_id=group.id).all()
    member_list = []
    for member in members:
        member_list.append({
            'id': member.id,
            'groupId': member.group_id,
            'userId': member.user_id,
            'userName': member.user_name,
            'userAvatar': member.user_avatar,
            'isLeader': member.is_leader,
            'joinTime': format_datetime(member.join_time)
        })
    
    result = {
        'id': group.id,
        'activityId': group.activity_id,
        'groupNo': group.group_no,
        'leaderId': group.leader_id,
        'leaderName': group.leader_name,
        'leaderAvatar': group.leader_avatar,
        'currentCount': group.current_count,
        'needCount': group.need_count,
        'expireTime': format_datetime(group.expire_time),
        'status': group.status,
        'statusText': group.status_text,
        'members': member_list,
        'activity': {
            'id': activity.id,
            'name': activity.name,
            'goodsId': activity.goods_id,
            'goodsName': activity.goods_name,
            'goodsImage': activity.goods_image,
            'originalPrice': activity.original_price,
            'groupPrice': activity.activity_price,
            'groupCount': activity.group_count
        } if activity else None
    }
    
    return success_response(result)

@activity_bp.route('/group/create', methods=['POST'])
@jwt_required()
def create_group():
    user_id = get_jwt_identity()
    data = request.get_json()
    
    activity_id = data.get('activityId', 0)
    
    if not activity_id:
        return error_response('缺少活动ID', 400)
    
    activity = Activity.query.filter_by(id=activity_id, type='group').first()
    
    if not activity:
        return error_response('活动不存在', 404)
    
    now = datetime.now()
    if activity.start_time and activity.start_time > now:
        return error_response('活动还未开始', 400)
    if activity.end_time and activity.end_time <= now:
        return error_response('活动已结束', 400)
    
    if activity.remain_stock <= 0:
        return error_response('库存不足', 400)
    
    user = User.query.get(user_id)
    if not user:
        return error_response('用户不存在', 404)
    
    group_no = generate_group_no()
    
    expire_time = now + timedelta(hours=activity.valid_hours)
    
    group = GroupItem(
        activity_id=activity.id,
        group_no=group_no,
        leader_id=user_id,
        leader_name=user.nickname,
        leader_avatar=user.avatar,
        current_count=1,
        need_count=activity.group_count,
        expire_time=expire_time,
        status='progressing'
    )
    db.session.add(group)
    db.session.flush()
    
    member = GroupMember(
        group_id=group.id,
        user_id=user_id,
        user_name=user.nickname,
        user_avatar=user.avatar,
        is_leader=True
    )
    db.session.add(member)
    
    db.session.commit()
    
    return success_response({
        'groupId': group.id,
        'groupNo': group.group_no
    })

@activity_bp.route('/group/join', methods=['POST'])
@jwt_required()
def join_group():
    user_id = get_jwt_identity()
    data = request.get_json()
    
    group_id = data.get('groupId', 0)
    
    if not group_id:
        return error_response('缺少拼团ID', 400)
    
    group = GroupItem.query.get(group_id)
    
    if not group:
        return error_response('拼团不存在', 404)
    
    if group.status != 'progressing':
        return error_response('拼团状态不正确', 400)
    
    now = datetime.now()
    if group.expire_time and group.expire_time <= now:
        group.status = 'failed'
        db.session.commit()
        return error_response('拼团已过期', 400)
    
    existing_member = GroupMember.query.filter_by(group_id=group_id, user_id=user_id).first()
    if existing_member:
        return error_response('您已参与该拼团', 400)
    
    if group.current_count >= group.need_count:
        return error_response('拼团已满', 400)
    
    activity = Activity.query.get(group.activity_id)
    if not activity or activity.remain_stock <= 0:
        return error_response('库存不足', 400)
    
    user = User.query.get(user_id)
    if not user:
        return error_response('用户不存在', 404)
    
    member = GroupMember(
        group_id=group.id,
        user_id=user_id,
        user_name=user.nickname,
        user_avatar=user.avatar,
        is_leader=False
    )
    db.session.add(member)
    
    group.current_count += 1
    
    if group.current_count >= group.need_count:
        group.status = 'success'
    
    db.session.commit()
    
    return success_response({
        'success': True
    })

@activity_bp.route('/group/my', methods=['GET'])
@jwt_required()
def get_my_groups():
    user_id = get_jwt_identity()
    
    status = request.args.get('status', None)
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('pageSize', 10, type=int)
    
    group_ids = [m.group_id for m in GroupMember.query.filter_by(user_id=user_id).all()]
    
    if not group_ids:
        return success_response({
            'list': [],
            'total': 0
        })
    
    query = GroupItem.query.filter(GroupItem.id.in_(group_ids))
    
    if status:
        query = query.filter_by(status=status)
    
    query = query.order_by(GroupItem.create_time.desc())
    pagination = query.paginate(page=page, per_page=page_size, error_out=False)
    
    groups = []
    for group in pagination.items:
        activity = Activity.query.get(group.activity_id)
        members = GroupMember.query.filter_by(group_id=group.id).all()
        member_list = []
        for member in members:
            member_list.append({
                'id': member.id,
                'userId': member.user_id,
                'userName': member.user_name,
                'userAvatar': member.user_avatar,
                'isLeader': member.is_leader,
                'joinTime': format_datetime(member.join_time)
            })
        
        groups.append({
            'id': group.id,
            'activityId': group.activity_id,
            'groupNo': group.group_no,
            'leaderId': group.leader_id,
            'leaderName': group.leader_name,
            'leaderAvatar': group.leader_avatar,
            'currentCount': group.current_count,
            'needCount': group.need_count,
            'expireTime': format_datetime(group.expire_time),
            'status': group.status,
            'statusText': group.status_text,
            'members': member_list,
            'activity': {
                'id': activity.id,
                'name': activity.name,
                'goodsName': activity.goods_name,
                'goodsImage': activity.goods_image,
                'originalPrice': activity.original_price,
                'activityPrice': activity.activity_price
            } if activity else None
        })
    
    return success_response({
        'list': groups,
        'total': pagination.total
    })

@activity_bp.route('/banners', methods=['GET'])
def get_activity_banners():
    position = request.args.get('position', 'home')
    
    from app.models import Activity
    
    now = datetime.now()
    
    banners = Activity.query.filter(
        db.and_(
            Activity.status == 'active',
            Activity.is_recommend == True,
            Activity.start_time <= now,
            Activity.end_time > now
        )
    ).order_by(Activity.sort.desc()).limit(5).all()
    
    result = []
    for activity in banners:
        result.append({
            'id': activity.id,
            'title': activity.name,
            'image': activity.image or activity.goods_image,
            'link': f'/pages/activity/detail?id={activity.id}',
            'type': 'activity',
            'targetId': activity.id,
            'startTime': format_datetime(activity.start_time),
            'endTime': format_datetime(activity.end_time)
        })
    
    return success_response(result)

@activity_bp.route('/home', methods=['GET'])
def get_home_activities():
    now = datetime.now()
    
    banners = Activity.query.filter(
        db.and_(
            Activity.status == 'active',
            Activity.is_hot == True,
            Activity.start_time <= now,
            Activity.end_time > now
        )
    ).order_by(Activity.sort.desc()).limit(5).all()
    
    banner_list = []
    for activity in banners:
        banner_list.append({
            'id': activity.id,
            'title': activity.name,
            'image': activity.image or activity.goods_image,
            'link': f'/pages/activity/detail?id={activity.id}',
            'type': 'activity',
            'targetId': activity.id
        })
    
    seckill_activities = Activity.query.filter(
        db.and_(
            Activity.type == 'seckill',
            Activity.status == 'active',
            Activity.start_time <= now,
            Activity.end_time > now,
            Activity.remain_stock > 0
        )
    ).order_by(Activity.end_time).limit(4).all()
    
    seckill_list = []
    for activity in seckill_activities:
        seckill_list.append({
            'id': activity.id,
            'name': activity.name,
            'type': activity.type,
            'goodsId': activity.goods_id,
            'goodsName': activity.goods_name,
            'goodsImage': activity.goods_image,
            'originalPrice': activity.original_price,
            'seckillPrice': activity.activity_price,
            'remainStock': activity.remain_stock,
            'countdown': activity.countdown
        })
    
    group_activities = Activity.query.filter(
        db.and_(
            Activity.type == 'group',
            Activity.status == 'active',
            Activity.start_time <= now,
            Activity.end_time > now,
            Activity.remain_stock > 0
        )
    ).order_by(Activity.sort.desc()).limit(4).all()
    
    group_list = []
    for activity in group_activities:
        group_list.append({
            'id': activity.id,
            'name': activity.name,
            'type': activity.type,
            'goodsId': activity.goods_id,
            'goodsName': activity.goods_name,
            'goodsImage': activity.goods_image,
            'originalPrice': activity.original_price,
            'groupPrice': activity.activity_price,
            'groupCount': activity.group_count,
            'remainStock': activity.remain_stock
        })
    
    discount_activities = Activity.query.filter(
        db.and_(
            Activity.type == 'discount',
            Activity.status == 'active',
            Activity.start_time <= now,
            Activity.end_time > now
        )
    ).order_by(Activity.sort.desc()).limit(3).all()
    
    discount_list = []
    for activity in discount_activities:
        discount_list.append({
            'id': activity.id,
            'name': activity.name,
            'type': activity.type,
            'discount': activity.discount,
            'minAmount': activity.min_amount,
            'maxAmount': activity.max_amount,
            'startTime': format_datetime(activity.start_time),
            'endTime': format_datetime(activity.end_time),
            'status': activity.status,
            'statusText': activity.status_text
        })
    
    return success_response({
        'banners': banner_list,
        'seckill': seckill_list,
        'group': group_list,
        'discount': discount_list
    })

@activity_bp.route('/check-status', methods=['GET'])
def check_activity_status():
    activity_type = request.args.get('type', None)
    activity_id = request.args.get('id', 0, type=int)
    
    if not activity_id:
        return error_response('缺少活动ID', 400)
    
    activity = Activity.query.get(activity_id)
    
    if not activity:
        return error_response('活动不存在', 404)
    
    return success_response({
        'status': activity.status,
        'isStart': activity.is_start,
        'isEnd': activity.is_end,
        'countdown': activity.countdown,
        'remainStock': activity.remain_stock
    })

@activity_bp.route('/rules', methods=['GET'])
def get_activity_rules():
    activity_type = request.args.get('type', None)
    
    rules_map = {
        'seckill': [
            {
                'title': '秒杀规则',
                'content': '1. 秒杀商品数量有限，先到先得；\n2. 每个用户每天最多可参与3次秒杀活动；\n3. 秒杀订单需在15分钟内完成支付，否则订单将自动取消；\n4. 秒杀商品不支持退换货（质量问题除外）。'
            },
            {
                'title': '温馨提示',
                'content': '请确保您的支付账户余额充足，以免错过心仪商品。'
            }
        ],
        'group': [
            {
                'title': '拼团规则',
                'content': '1. 拼团需要邀请好友一起购买；\n2. 拼团成功后，所有团员的订单将统一发货；\n3. 拼团有效期为24小时，超时未完成拼团将自动退款；\n4. 拼团商品享受拼团价，比单独购买更优惠。'
            },
            {
                'title': '分享邀请',
                'content': '您可以分享拼团链接给微信好友，邀请他们一起购买。'
            }
        ],
        'discount': [
            {
                'title': '折扣活动规则',
                'content': '1. 折扣活动可与其他优惠叠加使用（特殊说明除外）；\n2. 折扣活动有时间限制，请在有效期内使用；\n3. 订单取消后，折扣权益将自动返还。'
            }
        ]
    }
    
    default_rules = [
        {
            'title': '活动总则',
            'content': '1. 活动最终解释权归本平台所有；\n2. 如有疑问，请联系客服。'
        }
    ]
    
    return success_response({
        'type': activity_type,
        'rules': rules_map.get(activity_type, default_rules)
    })
