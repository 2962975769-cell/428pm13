from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime, timedelta
from app.models import db, Merchant, Store, Order, OrderItem, OrderTracking, User, Goods, Coupon, Activity, UserCoupon, IntegralLog, MemberLevel
from app.utils import success_response, error_response, format_datetime, get_start_end_date

merchant_bp = Blueprint('merchant', __name__)

@merchant_bp.route('/info', methods=['GET'])
@jwt_required()
def get_merchant_info():
    user_id = get_jwt_identity()
    
    merchant = Merchant.query.filter_by(user_id=user_id).first()
    
    if not merchant:
        return error_response('商家不存在', 404)
    
    result = {
        'id': merchant.id,
        'userId': merchant.user_id,
        'storeId': merchant.store_id,
        'storeName': merchant.store_name,
        'storeLogo': merchant.store_logo,
        'role': merchant.role,
        'roleText': merchant.role_text,
        'permissions': merchant.permission_list,
        'status': merchant.status,
        'statusText': merchant.status_text,
        'createTime': format_datetime(merchant.create_time)
    }
    
    return success_response(result)

@merchant_bp.route('/dashboard', methods=['GET'])
@jwt_required()
def get_dashboard_data():
    user_id = get_jwt_identity()
    
    merchant = Merchant.query.filter_by(user_id=user_id).first()
    if not merchant:
        return error_response('商家不存在', 404)
    
    store_id = merchant.store_id
    now = datetime.now()
    today = now.date()
    yesterday = today - timedelta(days=1)
    week_ago = today - timedelta(days=7)
    month_ago = today - timedelta(days=30)
    
    def get_stats(start_date, end_date):
        start_datetime = datetime.combine(start_date, datetime.min.time())
        end_datetime = datetime.combine(end_date, datetime.max.time())
        
        orders = Order.query.filter(
            db.and_(
                Order.store_id == store_id,
                Order.status == Order.STATUS_COMPLETED,
                Order.pay_time >= start_datetime,
                Order.pay_time <= end_datetime
            )
        ).all()
        
        total_orders = len(orders)
        total_revenue = sum(order.pay_amount for order in orders)
        avg_amount = total_revenue / total_orders if total_orders > 0 else 0
        
        user_ids = set(order.user_id for order in orders)
        new_users = User.query.filter(
            db.and_(
                User.id.in_(user_ids),
                User.create_time >= start_datetime,
                User.create_time <= end_datetime
            )
        ).count()
        
        return {
            'orders': total_orders,
            'revenue': round(total_revenue, 2),
            'newUsers': new_users,
            'avgOrderAmount': round(avg_amount, 2)
        }
    
    today_stats = get_stats(today, today)
    yesterday_stats = get_stats(yesterday, yesterday)
    week_stats = get_stats(week_ago, today)
    month_stats = get_stats(month_ago, today)
    
    pending_payment = Order.query.filter_by(
        store_id=store_id,
        status=Order.STATUS_PENDING_PAYMENT
    ).count()
    
    pending_shipment = Order.query.filter_by(
        store_id=store_id,
        status=Order.STATUS_PENDING_SHIPMENT
    ).count()
    
    shipped = Order.query.filter_by(
        store_id=store_id,
        status=Order.STATUS_SHIPPED
    ).count()
    
    pending_aftersale = Order.query.filter(
        db.and_(
            Order.store_id == store_id,
            Order.status.in_([Order.STATUS_COMPLETED, Order.STATUS_SHIPPED])
        )
    ).count()
    
    hot_goods = db.session.query(
        OrderItem.goods_id,
        OrderItem.goods_name,
        OrderItem.goods_image,
        db.func.sum(OrderItem.quantity).label('total_sales'),
        db.func.sum(OrderItem.total_price).label('total_revenue')
    ).filter(
        OrderItem.order_id == Order.id,
        Order.store_id == store_id,
        Order.status == Order.STATUS_COMPLETED,
        Order.pay_time >= datetime.now() - timedelta(days=7)
    ).group_by(
        OrderItem.goods_id,
        OrderItem.goods_name,
        OrderItem.goods_image
    ).order_by(
        db.desc('total_sales')
    ).limit(10).all()
    
    hot_goods_list = []
    for g in hot_goods:
        hot_goods_list.append({
            'id': g.goods_id,
            'name': g.goods_name,
            'image': g.goods_image,
            'sales': int(g.total_sales or 0),
            'revenue': round(float(g.total_revenue or 0), 2)
        })
    
    recent_orders = Order.query.filter_by(
        store_id=store_id
    ).order_by(
        Order.create_time.desc()
    ).limit(10).all()
    
    recent_orders_list = []
    for order in recent_orders:
        items = OrderItem.query.filter_by(order_id=order.id).limit(3).all()
        item_list = []
        for item in items:
            item_list.append({
                'id': item.id,
                'goodsName': item.goods_name,
                'skuName': item.sku_name,
                'price': item.price,
                'quantity': item.quantity
            })
        
        address = None
        if order.address:
            addr = order.address
            address = {
                'name': addr.name,
                'phone': addr.phone,
                'fullAddress': addr.full_address or f'{addr.province}{addr.city}{addr.district}{addr.detail}'
            }
        
        recent_orders_list.append({
            'id': order.id,
            'orderNo': order.order_no,
            'userId': order.user_id,
            'userName': '',
            'userPhone': order.address.phone if order.address else '',
            'status': order.status,
            'statusText': order.status_text,
            'deliveryType': order.delivery_type,
            'address': address,
            'items': item_list,
            'totalAmount': order.total_amount,
            'payAmount': order.pay_amount,
            'createTime': format_datetime(order.create_time),
            'payTime': format_datetime(order.pay_time),
            'remark': order.remark,
            'canCancel': order.status == Order.STATUS_PENDING_PAYMENT,
            'canShip': order.status == Order.STATUS_PENDING_SHIPMENT,
            'canComplete': order.status == Order.STATUS_SHIPPED,
            'canRefund': order.status in [Order.STATUS_COMPLETED, Order.STATUS_SHIPPED]
        })
    
    sales_trend = []
    for i in range(6, -1, -1):
        date = today - timedelta(days=i)
        stats = get_stats(date, date)
        sales_trend.append({
            'date': date.strftime('%Y-%m-%d'),
            'orders': stats['orders'],
            'revenue': stats['revenue']
        })
    
    result = {
        'today': today_stats,
        'yesterday': yesterday_stats,
        'thisWeek': week_stats,
        'thisMonth': month_stats,
        'pending': {
            'pendingPayment': pending_payment,
            'pendingShipment': pending_shipment,
            'pendingReceive': shipped,
            'pendingAftersale': pending_aftersale
        },
        'hotGoods': hot_goods_list,
        'recentOrders': recent_orders_list,
        'salesTrend': sales_trend
    }
    
    return success_response(result)

@merchant_bp.route('/orders', methods=['GET'])
@jwt_required()
def get_merchant_order_list():
    user_id = get_jwt_identity()
    
    merchant = Merchant.query.filter_by(user_id=user_id).first()
    if not merchant:
        return error_response('商家不存在', 404)
    
    store_id = merchant.store_id
    
    status = request.args.get('status', None)
    keyword = request.args.get('keyword', '')
    start_date = request.args.get('startDate', None)
    end_date = request.args.get('endDate', None)
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('pageSize', 10, type=int)
    
    query = Order.query.filter_by(store_id=store_id)
    
    if status:
        query = query.filter_by(status=status)
    
    if keyword:
        query = query.filter(
            db.or_(
                Order.order_no.like(f'%{keyword}%'),
                Order.remark.like(f'%{keyword}%')
            )
        )
    
    if start_date:
        start, _ = get_start_end_date(start_date)
        if start:
            query = query.filter(Order.create_time >= start)
    
    if end_date:
        _, end = get_start_end_date(end_date)
        if end:
            query = query.filter(Order.create_time <= end)
    
    query = query.order_by(Order.create_time.desc())
    pagination = query.paginate(page=page, per_page=page_size, error_out=False)
    
    orders = []
    for order in pagination.items:
        items = OrderItem.query.filter_by(order_id=order.id).limit(5).all()
        item_list = []
        for item in items:
            item_list.append({
                'id': item.id,
                'goodsName': item.goods_name,
                'skuName': item.sku_name,
                'price': item.price,
                'quantity': item.quantity
            })
        
        address = None
        if order.address:
            addr = order.address
            address = {
                'name': addr.name,
                'phone': addr.phone,
                'fullAddress': addr.full_address or f'{addr.province}{addr.city}{addr.district}{addr.detail}'
            }
        
        orders.append({
            'id': order.id,
            'orderNo': order.order_no,
            'userId': order.user_id,
            'userName': '',
            'userPhone': order.address.phone if order.address else '',
            'status': order.status,
            'statusText': order.status_text,
            'deliveryType': order.delivery_type,
            'address': address,
            'items': item_list,
            'totalAmount': order.total_amount,
            'payAmount': order.pay_amount,
            'createTime': format_datetime(order.create_time),
            'payTime': format_datetime(order.pay_time),
            'remark': order.remark,
            'canCancel': order.status == Order.STATUS_PENDING_PAYMENT,
            'canShip': order.status == Order.STATUS_PENDING_SHIPMENT,
            'canComplete': order.status == Order.STATUS_SHIPPED,
            'canRefund': order.status in [Order.STATUS_COMPLETED, Order.STATUS_SHIPPED]
        })
    
    return success_response({
        'list': orders,
        'total': pagination.total
    })

@merchant_bp.route('/orders/<int:order_id>', methods=['GET'])
@jwt_required()
def get_merchant_order_detail(order_id):
    user_id = get_jwt_identity()
    
    merchant = Merchant.query.filter_by(user_id=user_id).first()
    if not merchant:
        return error_response('商家不存在', 404)
    
    order = Order.query.filter_by(id=order_id, store_id=merchant.store_id).first()
    
    if not order:
        return error_response('订单不存在', 404)
    
    items = OrderItem.query.filter_by(order_id=order.id).all()
    item_list = []
    for item in items:
        allergens = item.allergens.split(',') if item.allergens else []
        item_list.append({
            'id': item.id,
            'orderId': item.order_id,
            'goodsId': item.goods_id,
            'goodsName': item.goods_name,
            'goodsImage': item.goods_image,
            'skuId': item.sku_id,
            'skuName': item.sku_name,
            'skuSpecs': item.sku_specs,
            'price': item.price,
            'originalPrice': item.original_price,
            'quantity': item.quantity,
            'totalPrice': item.total_price,
            'allergens': allergens
        })
    
    address = None
    if order.address:
        addr = order.address
        address = {
            'id': addr.id,
            'name': addr.name,
            'phone': addr.phone,
            'province': addr.province,
            'city': addr.city,
            'district': addr.district,
            'detail': addr.detail,
            'fullAddress': addr.full_address or f'{addr.province}{addr.city}{addr.district}{addr.detail}'
        }
    
    tracking = []
    trackings = OrderTracking.query.filter_by(order_id=order.id).order_by(
        OrderTracking.create_time.desc()
    ).all()
    for t in trackings:
        tracking.append({
            'id': t.id,
            'orderId': t.order_id,
            'status': t.status,
            'statusText': t.status_text,
            'description': t.description,
            'operator': t.operator,
            'createTime': format_datetime(t.create_time)
        })
    
    result = {
        'id': order.id,
        'orderNo': order.order_no,
        'userId': order.user_id,
        'storeId': order.store_id,
        'storeName': order.store_name,
        'status': order.status,
        'statusText': order.status_text,
        'deliveryType': order.delivery_type,
        'address': address,
        'items': item_list,
        'goodsCount': order.goods_count,
        'goodsTotal': order.goods_total,
        'deliveryFee': order.delivery_fee,
        'packageFee': order.package_fee,
        'discount': order.discount,
        'couponDiscount': order.coupon_discount,
        'integralDiscount': order.integral_discount,
        'totalAmount': order.total_amount,
        'payAmount': order.pay_amount,
        'payMethod': order.pay_method,
        'payTime': format_datetime(order.pay_time),
        'shipTime': format_datetime(order.ship_time),
        'receiveTime': format_datetime(order.receive_time),
        'completeTime': format_datetime(order.complete_time),
        'cancelTime': format_datetime(order.cancel_time),
        'cancelReason': order.cancel_reason,
        'remark': order.remark,
        'courierCompany': order.courier_company,
        'trackingNumber': order.tracking_number,
        'createTime': format_datetime(order.create_time),
        'tracking': tracking,
        'canCancel': order.status == Order.STATUS_PENDING_PAYMENT,
        'canShip': order.status == Order.STATUS_PENDING_SHIPMENT,
        'canComplete': order.status == Order.STATUS_SHIPPED,
        'canRefund': order.status in [Order.STATUS_COMPLETED, Order.STATUS_SHIPPED]
    }
    
    return success_response(result)

@merchant_bp.route('/orders/<int:order_id>/status', methods=['PUT'])
@jwt_required()
def update_order_status(order_id):
    user_id = get_jwt_identity()
    
    merchant = Merchant.query.filter_by(user_id=user_id).first()
    if not merchant:
        return error_response('商家不存在', 404)
    
    order = Order.query.filter_by(id=order_id, store_id=merchant.store_id).first()
    
    if not order:
        return error_response('订单不存在', 404)
    
    data = request.get_json()
    status = data.get('status', '')
    reason = data.get('reason', '')
    
    if status == Order.STATUS_CANCELLED:
        if order.status != Order.STATUS_PENDING_PAYMENT:
            return error_response('只能取消待付款订单', 400)
        
        order.status = Order.STATUS_CANCELLED
        order.cancel_time = datetime.now()
        order.cancel_reason = reason or '商家取消'
        
        tracking = OrderTracking(
            order_id=order.id,
            status=Order.STATUS_CANCELLED,
            status_text='已取消',
            description=f'订单已取消：{order.cancel_reason}',
            operator=f'商家({merchant.role_text})'
        )
        db.session.add(tracking)
    
    elif status == Order.STATUS_COMPLETED:
        if order.status != Order.STATUS_SHIPPED:
            return error_response('只能完成已发货订单', 400)
        
        order.status = Order.STATUS_COMPLETED
        order.complete_time = datetime.now()
        
        tracking = OrderTracking(
            order_id=order.id,
            status=Order.STATUS_COMPLETED,
            status_text='已完成',
            description='订单已完成',
            operator=f'商家({merchant.role_text})'
        )
        db.session.add(tracking)
    
    else:
        return error_response('不支持的状态变更', 400)
    
    db.session.commit()
    
    return success_response(message='订单状态已更新')

@merchant_bp.route('/orders/<int:order_id>/ship', methods=['POST'])
@jwt_required()
def ship_order(order_id):
    user_id = get_jwt_identity()
    
    merchant = Merchant.query.filter_by(user_id=user_id).first()
    if not merchant:
        return error_response('商家不存在', 404)
    
    order = Order.query.filter_by(id=order_id, store_id=merchant.store_id).first()
    
    if not order:
        return error_response('订单不存在', 404)
    
    if order.status != Order.STATUS_PENDING_SHIPMENT:
        return error_response('只能发货待发货订单', 400)
    
    data = request.get_json()
    courier_company = data.get('courierCompany', '')
    tracking_number = data.get('trackingNumber', '')
    
    order.status = Order.STATUS_SHIPPED
    order.ship_time = datetime.now()
    order.courier_company = courier_company
    order.tracking_number = tracking_number
    
    tracking = OrderTracking(
        order_id=order.id,
        status=Order.STATUS_SHIPPED,
        status_text='已发货',
        description=f'订单已发货，快递公司：{courier_company}，快递单号：{tracking_number}',
        operator=f'商家({merchant.role_text})'
    )
    db.session.add(tracking)
    
    db.session.commit()
    
    return success_response(message='发货成功')

@merchant_bp.route('/goods', methods=['GET'])
@jwt_required()
def get_merchant_goods_list():
    user_id = get_jwt_identity()
    
    merchant = Merchant.query.filter_by(user_id=user_id).first()
    if not merchant:
        return error_response('商家不存在', 404)
    
    category_id = request.args.get('categoryId', None, type=int)
    keyword = request.args.get('keyword', '')
    status = request.args.get('status', None)
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('pageSize', 10, type=int)
    
    query = Goods.query
    
    if category_id:
        query = query.filter_by(category_id=category_id)
    
    if keyword:
        query = query.filter(
            db.or_(
                Goods.name.like(f'%{keyword}%'),
                Goods.description.like(f'%{keyword}%')
            )
        )
    
    if status == 'on':
        query = query.filter_by(status=1)
    elif status == 'off':
        query = query.filter_by(status=0)
    
    query = query.order_by(Goods.sort.desc(), Goods.id.desc())
    pagination = query.paginate(page=page, per_page=page_size, error_out=False)
    
    goods_list = []
    for goods in pagination.items:
        goods_list.append({
            'id': goods.id,
            'name': goods.name,
            'image': goods.image,
            'categoryId': goods.category_id,
            'categoryName': goods.category_name,
            'price': goods.price,
            'originalPrice': goods.original_price,
            'stock': goods.stock,
            'sales': goods.sales,
            'status': 'on' if goods.status == 1 else 'off',
            'sort': goods.sort,
            'isRecommend': goods.is_recommend,
            'isHot': goods.is_hot,
            'isNew': goods.is_new,
            'createTime': format_datetime(goods.create_time)
        })
    
    return success_response({
        'list': goods_list,
        'total': pagination.total
    })

@merchant_bp.route('/coupons', methods=['GET'])
@jwt_required()
def get_merchant_coupon_list():
    user_id = get_jwt_identity()
    
    merchant = Merchant.query.filter_by(user_id=user_id).first()
    if not merchant:
        return error_response('商家不存在', 404)
    
    status = request.args.get('status', None)
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('pageSize', 10, type=int)
    
    query = Coupon.query
    
    now = datetime.now()
    if status == 'active':
        query = query.filter(
            db.and_(
                Coupon.status == 1,
                Coupon.start_time <= now,
                Coupon.end_time > now
            )
        )
    elif status == 'inactive':
        query = query.filter(
            db.or_(
                Coupon.status == 0,
                Coupon.end_time <= now
            )
        )
    elif status == 'expired':
        query = query.filter(Coupon.end_time <= now)
    
    query = query.order_by(Coupon.create_time.desc())
    pagination = query.paginate(page=page, per_page=page_size, error_out=False)
    
    coupons = []
    for coupon in pagination.items:
        coupon_status = 'active'
        if coupon.status == 0:
            coupon_status = 'inactive'
        elif coupon.end_time and coupon.end_time <= now:
            coupon_status = 'expired'
        
        coupons.append({
            'id': coupon.id,
            'name': coupon.name,
            'type': coupon.type,
            'discount': coupon.discount,
            'amount': coupon.amount,
            'minAmount': coupon.min_amount,
            'totalQuantity': coupon.total_quantity,
            'usedQuantity': coupon.used_quantity,
            'remainQuantity': coupon.remain_quantity,
            'startTime': format_datetime(coupon.start_time),
            'endTime': format_datetime(coupon.end_time),
            'status': coupon_status,
            'createTime': format_datetime(coupon.create_time)
        })
    
    return success_response({
        'list': coupons,
        'total': pagination.total
    })

@merchant_bp.route('/statistics/sales', methods=['GET'])
@jwt_required()
def get_sales_statistics():
    user_id = get_jwt_identity()
    
    merchant = Merchant.query.filter_by(user_id=user_id).first()
    if not merchant:
        return error_response('商家不存在', 404)
    
    store_id = merchant.store_id
    
    start_date = request.args.get('startDate', None)
    end_date = request.args.get('endDate', None)
    stats_type = request.args.get('type', 'day')
    
    if not start_date or not end_date:
        end = datetime.now().date()
        start = end - timedelta(days=7)
    else:
        start = datetime.strptime(start_date, '%Y-%m-%d').date()
        end = datetime.strptime(end_date, '%Y-%m-%d').date()
    
    start_datetime = datetime.combine(start, datetime.min.time())
    end_datetime = datetime.combine(end, datetime.max.time())
    
    orders = Order.query.filter(
        db.and_(
            Order.store_id == store_id,
            Order.status == Order.STATUS_COMPLETED,
            Order.pay_time >= start_datetime,
            Order.pay_time <= end_datetime
        )
    ).all()
    
    total_orders = len(orders)
    total_revenue = sum(order.pay_amount for order in orders)
    avg_amount = total_revenue / total_orders if total_orders > 0 else 0
    
    user_ids = set(order.user_id for order in orders)
    
    goods_sales = {}
    for order in orders:
        items = OrderItem.query.filter_by(order_id=order.id).all()
        for item in items:
            if item.goods_id not in goods_sales:
                goods_sales[item.goods_id] = {
                    'id': item.goods_id,
                    'name': item.goods_name,
                    'image': item.goods_image,
                    'sales': 0,
                    'revenue': 0
                }
            goods_sales[item.goods_id]['sales'] += item.quantity
            goods_sales[item.goods_id]['revenue'] += item.total_price
    
    goods_ranking = sorted(goods_sales.values(), key=lambda x: x['sales'], reverse=True)[:10]
    
    trend = []
    current = start
    while current <= end:
        day_start = datetime.combine(current, datetime.min.time())
        day_end = datetime.combine(current, datetime.max.time())
        
        day_orders = Order.query.filter(
            db.and_(
                Order.store_id == store_id,
                Order.status == Order.STATUS_COMPLETED,
                Order.pay_time >= day_start,
                Order.pay_time <= day_end
            )
        ).all()
        
        day_total = len(day_orders)
        day_revenue = sum(order.pay_amount for order in day_orders)
        day_new_users = User.query.filter(
            db.and_(
                User.id.in_([o.user_id for o in day_orders]),
                User.create_time >= day_start,
                User.create_time <= day_end
            )
        ).count()
        
        trend.append({
            'date': current.strftime('%Y-%m-%d'),
            'orders': day_total,
            'revenue': round(day_revenue, 2),
            'newUsers': day_new_users
        })
        
        current += timedelta(days=1)
    
    result = {
        'total': {
            'orders': total_orders,
            'revenue': round(total_revenue, 2),
            'avgOrderAmount': round(avg_amount, 2),
            'users': len(user_ids)
        },
        'trend': trend,
        'goodsRanking': goods_ranking,
        'categoryRanking': []
    }
    
    return success_response(result)

@merchant_bp.route('/statistics/users', methods=['GET'])
@jwt_required()
def get_user_statistics():
    user_id = get_jwt_identity()
    
    merchant = Merchant.query.filter_by(user_id=user_id).first()
    if not merchant:
        return error_response('商家不存在', 404)
    
    start_date = request.args.get('startDate', None)
    end_date = request.args.get('endDate', None)
    
    if not start_date or not end_date:
        end = datetime.now().date()
        start = end - timedelta(days=7)
    else:
        start = datetime.strptime(start_date, '%Y-%m-%d').date()
        end = datetime.strptime(end_date, '%Y-%m-%d').date()
    
    start_datetime = datetime.combine(start, datetime.min.time())
    end_datetime = datetime.combine(end, datetime.max.time())
    
    total_users = User.query.count()
    new_users = User.query.filter(
        User.create_time >= start_datetime,
        User.create_time <= end_datetime
    ).count()
    
    order_users = db.session.query(Order.user_id).filter(
        Order.status == Order.STATUS_COMPLETED,
        Order.pay_time >= start_datetime,
        Order.pay_time <= end_datetime
    ).distinct().count()
    
    active_users = db.session.query(Order.user_id).filter(
        Order.pay_time >= datetime.now() - timedelta(days=30)
    ).distinct().count()
    
    conversion_rate = f'{(order_users / new_users * 100):.1f}%' if new_users > 0 else '0%'
    
    trend = []
    current = start
    while current <= end:
        day_start = datetime.combine(current, datetime.min.time())
        day_end = datetime.combine(current, datetime.max.time())
        
        day_new = User.query.filter(
            User.create_time >= day_start,
            User.create_time <= day_end
        ).count()
        
        day_active = db.session.query(Order.user_id).filter(
            Order.pay_time >= day_start,
            Order.pay_time <= day_end
        ).distinct().count()
        
        day_order = db.session.query(Order.user_id).filter(
            Order.status == Order.STATUS_COMPLETED,
            Order.pay_time >= day_start,
            Order.pay_time <= day_end
        ).distinct().count()
        
        trend.append({
            'date': current.strftime('%Y-%m-%d'),
            'newUsers': day_new,
            'activeUsers': day_active,
            'orderUsers': day_order
        })
        
        current += timedelta(days=1)
    
    new_count = new_users
    active_count = active_users
    silent_count = total_users - active_count
    
    result = {
        'total': {
            'totalUsers': total_users,
            'newUsers': new_users,
            'activeUsers': active_users,
            'orderUsers': order_users,
            'conversionRate': conversion_rate
        },
        'trend': trend,
        'distribution': {
            'new': new_count,
            'active': active_count,
            'silent': silent_count
        }
    }
    
    return success_response(result)

@merchant_bp.route('/statistics/orders', methods=['GET'])
@jwt_required()
def get_order_statistics():
    user_id = get_jwt_identity()
    
    merchant = Merchant.query.filter_by(user_id=user_id).first()
    if not merchant:
        return error_response('商家不存在', 404)
    
    store_id = merchant.store_id
    
    start_date = request.args.get('startDate', None)
    end_date = request.args.get('endDate', None)
    
    if not start_date or not end_date:
        end = datetime.now().date()
        start = end - timedelta(days=7)
    else:
        start = datetime.strptime(start_date, '%Y-%m-%d').date()
        end = datetime.strptime(end_date, '%Y-%m-%d').date()
    
    start_datetime = datetime.combine(start, datetime.min.time())
    end_datetime = datetime.combine(end, datetime.max.time())
    
    total_orders = Order.query.filter(
        Order.store_id == store_id,
        Order.create_time >= start_datetime,
        Order.create_time <= end_datetime
    ).count()
    
    pending_payment = Order.query.filter(
        Order.store_id == store_id,
        Order.status == Order.STATUS_PENDING_PAYMENT,
        Order.create_time >= start_datetime,
        Order.create_time <= end_datetime
    ).count()
    
    pending_shipment = Order.query.filter(
        Order.store_id == store_id,
        Order.status == Order.STATUS_PENDING_SHIPMENT,
        Order.create_time >= start_datetime,
        Order.create_time <= end_datetime
    ).count()
    
    shipped = Order.query.filter(
        Order.store_id == store_id,
        Order.status == Order.STATUS_SHIPPED,
        Order.create_time >= start_datetime,
        Order.create_time <= end_datetime
    ).count()
    
    completed = Order.query.filter(
        Order.store_id == store_id,
        Order.status == Order.STATUS_COMPLETED,
        Order.create_time >= start_datetime,
        Order.create_time <= end_datetime
    ).count()
    
    cancelled = Order.query.filter(
        Order.store_id == store_id,
        Order.status == Order.STATUS_CANCELLED,
        Order.create_time >= start_datetime,
        Order.create_time <= end_datetime
    ).count()
    
    refunded = Order.query.filter(
        Order.store_id == store_id,
        Order.status == Order.STATUS_REFUNDED,
        Order.create_time >= start_datetime,
        Order.create_time <= end_datetime
    ).count()
    
    completion_rate = f'{(completed / total_orders * 100):.1f}%' if total_orders > 0 else '0%'
    refund_rate = f'{(refunded / total_orders * 100):.1f}%' if total_orders > 0 else '0%'
    
    trend = []
    current = start
    while current <= end:
        day_start = datetime.combine(current, datetime.min.time())
        day_end = datetime.combine(current, datetime.max.time())
        
        day_total = Order.query.filter(
            Order.store_id == store_id,
            Order.create_time >= day_start,
            Order.create_time <= day_end
        ).count()
        
        day_completed = Order.query.filter(
            Order.store_id == store_id,
            Order.status == Order.STATUS_COMPLETED,
            Order.complete_time >= day_start,
            Order.complete_time <= day_end
        ).count()
        
        day_cancelled = Order.query.filter(
            Order.store_id == store_id,
            Order.status == Order.STATUS_CANCELLED,
            Order.cancel_time >= day_start,
            Order.cancel_time <= day_end
        ).count()
        
        day_refunded = Order.query.filter(
            Order.store_id == store_id,
            Order.status == Order.STATUS_REFUNDED,
            Order.create_time >= day_start,
            Order.create_time <= day_end
        ).count()
        
        trend.append({
            'date': current.strftime('%Y-%m-%d'),
            'orders': day_total,
            'completed': day_completed,
            'cancelled': day_cancelled,
            'refunded': day_refunded
        })
        
        current += timedelta(days=1)
    
    by_hour = []
    for hour in range(24):
        hour_orders = Order.query.filter(
            Order.store_id == store_id,
            Order.create_time >= start_datetime,
            Order.create_time <= end_datetime,
            db.func.strftime('%H', Order.create_time) == f'{hour:02d}'
        ).count()
        
        by_hour.append({
            'hour': f'{hour:02d}:00',
            'orders': hour_orders
        })
    
    by_day = []
    days = ['周一', '周二', '周三', '周四', '周五', '周六', '周日']
    for i in range(7):
        day_orders = Order.query.filter(
            Order.store_id == store_id,
            Order.create_time >= start_datetime,
            Order.create_time <= end_datetime,
            db.func.strftime('%w', Order.create_time) == str((i + 1) % 7)
        ).count()
        
        by_day.append({
            'day': days[i],
            'orders': day_orders
        })
    
    result = {
        'total': {
            'totalOrders': total_orders,
            'pendingPayment': pending_payment,
            'pendingShipment': pending_shipment,
            'shipped': shipped,
            'completed': completed,
            'cancelled': cancelled,
            'refunded': refunded,
            'completionRate': completion_rate,
            'refundRate': refund_rate
        },
        'trend': trend,
        'byHour': by_hour,
        'byDay': by_day
    }
    
    return success_response(result)
