from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime, timedelta
from app.models import db, Order, OrderItem, OrderAddress, OrderTracking, CartItem, Goods, GoodsSku, User, IntegralLog, UserCoupon, Coupon
from app.utils import success_response, error_response, format_datetime, generate_order_no, calculate_integral
from app.config import Config

order_bp = Blueprint('order', __name__)

@order_bp.route('/create', methods=['POST'])
@jwt_required()
def create_order():
    user_id = get_jwt_identity()
    data = request.get_json()
    
    cart_ids = data.get('cartIds', [])
    address_id = data.get('addressId')
    delivery_type = data.get('deliveryType', 'delivery')
    store_id = data.get('storeId', 1)
    coupon_id = data.get('couponId')
    use_integral = data.get('useIntegral', False)
    integral_amount = data.get('integralAmount', 0)
    remark = data.get('remark', '')
    
    if not cart_ids:
        return error_response('购物车项不能为空', 400)
    
    cart_items = CartItem.query.filter(
        CartItem.id.in_(cart_ids),
        CartItem.user_id == user_id,
        CartItem.selected == True
    ).all()
    
    if not cart_items:
        return error_response('购物车项不存在或未选中', 400)
    
    user = User.query.get(user_id)
    if not user:
        return error_response('用户不存在', 404)
    
    goods_total = 0.0
    goods_count = 0
    order_items = []
    
    for item in cart_items:
        goods = Goods.query.get(item.goods_id)
        if not goods or goods.status != 1:
            return error_response(f'商品 {item.goods_name} 已下架', 400)
        
        if item.sku_id:
            sku = GoodsSku.query.get(item.sku_id)
            if not sku or sku.status != 1:
                return error_response(f'商品 {item.goods_name} 规格不存在', 400)
            if sku.stock < item.quantity:
                return error_response(f'商品 {item.goods_name} 库存不足', 400)
            price = sku.price
        else:
            if goods.stock < item.quantity:
                return error_response(f'商品 {item.goods_name} 库存不足', 400)
            price = goods.price
        
        item_total = price * item.quantity
        goods_total += item_total
        goods_count += item.quantity
        
        order_items.append({
            'goods_id': item.goods_id,
            'goods_name': item.goods_name,
            'goods_image': item.goods_image,
            'sku_id': item.sku_id,
            'sku_name': item.sku_name,
            'sku_specs': item.sku_specs,
            'price': price,
            'original_price': item.original_price,
            'quantity': item.quantity,
            'total_price': item_total,
            'allergens': item.allergens
        })
    
    delivery_fee = Config.DELIVERY_FEE if delivery_type == 'delivery' else 0.0
    if goods_total >= Config.FREE_DELIVERY_AMOUNT:
        delivery_fee = 0.0
    
    package_fee = 0.0
    
    discount = 0.0
    coupon_discount = 0.0
    integral_discount = 0.0
    
    if coupon_id:
        user_coupon = UserCoupon.query.filter_by(
            id=coupon_id,
            user_id=user_id,
            status='unused'
        ).first()
        if user_coupon:
            coupon = Coupon.query.get(user_coupon.coupon_id)
            if coupon and goods_total >= coupon.min_amount:
                if coupon.type == 'full_reduction':
                    coupon_discount = coupon.amount
                elif coupon.type == 'discount':
                    coupon_discount = goods_total * (1 - coupon.discount)
                discount += coupon_discount
    
    if use_integral and integral_amount > 0:
        if user.integral >= integral_amount:
            integral_discount = integral_amount / 100
            discount += integral_discount
    
    total_amount = goods_total + delivery_fee + package_fee
    pay_amount = max(0, total_amount - discount)
    
    order_no = generate_order_no()
    
    order = Order(
        order_no=order_no,
        user_id=user_id,
        store_id=store_id,
        store_name='零食小店',
        status=Order.STATUS_PENDING_PAYMENT,
        delivery_type=delivery_type,
        goods_count=goods_count,
        goods_total=round(goods_total, 2),
        delivery_fee=round(delivery_fee, 2),
        package_fee=round(package_fee, 2),
        discount=round(discount, 2),
        coupon_discount=round(coupon_discount, 2),
        integral_discount=round(integral_discount, 2),
        total_amount=round(total_amount, 2),
        pay_amount=round(pay_amount, 2),
        remark=remark
    )
    
    db.session.add(order)
    db.session.flush()
    
    for item_data in order_items:
        order_item = OrderItem(
            order_id=order.id,
            **item_data
        )
        db.session.add(order_item)
    
    if coupon_id and user_coupon:
        user_coupon.status = 'used'
        user_coupon.use_time = datetime.now()
        user_coupon.order_id = order.id
        user_coupon.order_no = order_no
    
    if use_integral and integral_amount > 0:
        if user.integral >= integral_amount:
            user.integral -= integral_amount
            integral_log = IntegralLog(
                user_id=user_id,
                type='expense',
                amount=integral_amount,
                balance=user.integral,
                source='order',
                description=f'订单{order_no}使用积分抵扣',
                order_id=order.id
            )
            db.session.add(integral_log)
    
    for item in cart_items:
        db.session.delete(item)
    
    tracking = OrderTracking(
        order_id=order.id,
        status=Order.STATUS_PENDING_PAYMENT,
        status_text='待付款',
        description='订单已创建，等待付款',
        operator='系统'
    )
    db.session.add(tracking)
    
    db.session.commit()
    
    return success_response({
        'orderId': order.id,
        'orderNo': order.order_no,
        'totalAmount': order.total_amount
    })

@order_bp.route('/list', methods=['GET'])
@jwt_required()
def get_order_list():
    user_id = get_jwt_identity()
    
    status = request.args.get('status', None)
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('pageSize', 10, type=int)
    
    query = Order.query.filter_by(user_id=user_id)
    
    if status:
        query = query.filter_by(status=status)
    
    query = query.order_by(Order.create_time.desc())
    pagination = query.paginate(page=page, per_page=page_size, error_out=False)
    
    orders = []
    for order in pagination.items:
        items = OrderItem.query.filter_by(order_id=order.id).limit(3).all()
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
                'quantity': item.quantity,
                'totalPrice': item.total_price,
                'allergens': allergens
            })
        
        orders.append({
            'id': order.id,
            'orderNo': order.order_no,
            'userId': order.user_id,
            'storeId': order.store_id,
            'storeName': order.store_name,
            'status': order.status,
            'statusText': order.status_text,
            'deliveryType': order.delivery_type,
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
            'createTime': format_datetime(order.create_time),
            'canCancel': order.can_cancel,
            'canPay': order.can_pay,
            'canReceive': order.can_receive,
            'canReview': order.can_review,
            'canAftersale': order.can_aftersale
        })
    
    return success_response({
        'list': orders,
        'total': pagination.total
    })

@order_bp.route('/<int:order_id>', methods=['GET'])
@jwt_required()
def get_order_detail(order_id):
    user_id = get_jwt_identity()
    
    order = Order.query.filter_by(id=order_id, user_id=user_id).first()
    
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
            'detail': addr.detail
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
        'createTime': format_datetime(order.create_time),
        'tracking': tracking,
        'canCancel': order.can_cancel,
        'canPay': order.can_pay,
        'canReceive': order.can_receive,
        'canReview': order.can_review,
        'canAftersale': order.can_aftersale
    }
    
    return success_response(result)

@order_bp.route('/<int:order_id>/cancel', methods=['PUT'])
@jwt_required()
def cancel_order(order_id):
    user_id = get_jwt_identity()
    data = request.get_json()
    
    reason = data.get('reason', '用户取消')
    
    order = Order.query.filter_by(id=order_id, user_id=user_id).first()
    
    if not order:
        return error_response('订单不存在', 404)
    
    if order.status != Order.STATUS_PENDING_PAYMENT:
        return error_response('只有待付款订单可以取消', 400)
    
    order.status = Order.STATUS_CANCELLED
    order.cancel_time = datetime.now()
    order.cancel_reason = reason
    
    if order.integral_discount > 0:
        integral_amount = int(order.integral_discount * 100)
        user = User.query.get(user_id)
        if user:
            user.integral += integral_amount
            integral_log = IntegralLog(
                user_id=user_id,
                type='income',
                amount=integral_amount,
                balance=user.integral,
                source='order_cancel',
                description=f'订单{order.order_no}取消，积分返还',
                order_id=order.id
            )
            db.session.add(integral_log)
    
    if order.coupon_discount > 0:
        user_coupon = UserCoupon.query.filter_by(order_id=order.id, status='used').first()
        if user_coupon:
            user_coupon.status = 'unused'
            user_coupon.use_time = None
            user_coupon.order_id = None
            user_coupon.order_no = ''
    
    tracking = OrderTracking(
        order_id=order.id,
        status=Order.STATUS_CANCELLED,
        status_text='已取消',
        description=f'订单已取消：{reason}',
        operator='用户'
    )
    db.session.add(tracking)
    
    db.session.commit()
    
    return success_response(message='订单已取消')

@order_bp.route('/pay', methods=['POST'])
@jwt_required()
def pay_order():
    user_id = get_jwt_identity()
    data = request.get_json()
    
    order_id = data.get('orderId')
    pay_method = data.get('payMethod', 'wechat')
    pay_amount = data.get('payAmount', 0)
    
    if not order_id:
        return error_response('缺少订单ID', 400)
    
    order = Order.query.filter_by(id=order_id, user_id=user_id).first()
    
    if not order:
        return error_response('订单不存在', 404)
    
    if order.status != Order.STATUS_PENDING_PAYMENT:
        return error_response('订单状态不正确', 400)
    
    user = User.query.get(user_id)
    if not user:
        return error_response('用户不存在', 404)
    
    if pay_method == 'balance':
        if user.balance < order.pay_amount:
            return error_response('余额不足', 400)
        user.balance -= order.pay_amount
    
    order.status = Order.STATUS_PENDING_SHIPMENT
    order.pay_method = pay_method
    order.pay_time = datetime.now()
    
    order_items = OrderItem.query.filter_by(order_id=order.id).all()
    for item in order_items:
        if item.sku_id:
            sku = GoodsSku.query.get(item.sku_id)
            if sku:
                sku.stock -= item.quantity
        goods = Goods.query.get(item.goods_id)
        if goods:
            goods.stock -= item.quantity
            goods.sales += item.quantity
    
    integral_earned = calculate_integral(order.pay_amount, Config.INTEGRAL_RATE)
    if integral_earned > 0:
        user.integral += integral_earned
        user.total_integral += integral_earned
        integral_log = IntegralLog(
            user_id=user_id,
            type='income',
            amount=integral_earned,
            balance=user.integral,
            source='order_pay',
            description=f'订单{order.order_no}支付获得积分',
            order_id=order.id
        )
        db.session.add(integral_log)
    
    tracking = OrderTracking(
        order_id=order.id,
        status=Order.STATUS_PENDING_SHIPMENT,
        status_text='待发货',
        description='订单支付成功，等待发货',
        operator='系统'
    )
    db.session.add(tracking)
    
    db.session.commit()
    
    return success_response({
        'success': True
    })

@order_bp.route('/<int:order_id>/receive', methods=['PUT'])
@jwt_required()
def confirm_receive(order_id):
    user_id = get_jwt_identity()
    
    order = Order.query.filter_by(id=order_id, user_id=user_id).first()
    
    if not order:
        return error_response('订单不存在', 404)
    
    if order.status != Order.STATUS_SHIPPED:
        return error_response('只有已发货订单可以确认收货', 400)
    
    order.status = Order.STATUS_COMPLETED
    order.receive_time = datetime.now()
    order.complete_time = datetime.now()
    
    tracking = OrderTracking(
        order_id=order.id,
        status=Order.STATUS_COMPLETED,
        status_text='已完成',
        description='用户已确认收货，订单完成',
        operator='用户'
    )
    db.session.add(tracking)
    
    db.session.commit()
    
    return success_response(message='确认收货成功')

@order_bp.route('/<int:order_id>', methods=['DELETE'])
@jwt_required()
def delete_order(order_id):
    user_id = get_jwt_identity()
    
    order = Order.query.filter_by(id=order_id, user_id=user_id).first()
    
    if not order:
        return error_response('订单不存在', 404)
    
    if order.status not in [Order.STATUS_CANCELLED, Order.STATUS_COMPLETED]:
        return error_response('只能删除已取消或已完成的订单', 400)
    
    OrderItem.query.filter_by(order_id=order.id).delete()
    OrderTracking.query.filter_by(order_id=order.id).delete()
    if order.address:
        db.session.delete(order.address)
    db.session.delete(order)
    
    db.session.commit()
    
    return success_response(message='删除成功')

@order_bp.route('/status-count', methods=['GET'])
@jwt_required()
def get_order_status_count():
    user_id = get_jwt_identity()
    
    pending_payment = Order.query.filter_by(
        user_id=user_id,
        status=Order.STATUS_PENDING_PAYMENT
    ).count()
    
    pending_shipment = Order.query.filter_by(
        user_id=user_id,
        status=Order.STATUS_PENDING_SHIPMENT
    ).count()
    
    shipped = Order.query.filter_by(
        user_id=user_id,
        status=Order.STATUS_SHIPPED
    ).count()
    
    completed = Order.query.filter_by(
        user_id=user_id,
        status=Order.STATUS_COMPLETED
    ).count()
    
    return success_response({
        'pendingPayment': pending_payment,
        'pendingShipment': pending_shipment,
        'shipped': shipped,
        'completed': completed
    })

@order_bp.route('/<int:order_id>/tracking', methods=['GET'])
@jwt_required()
def get_order_tracking(order_id):
    user_id = get_jwt_identity()
    
    order = Order.query.filter_by(id=order_id, user_id=user_id).first()
    
    if not order:
        return error_response('订单不存在', 404)
    
    trackings = OrderTracking.query.filter_by(order_id=order.id).order_by(
        OrderTracking.create_time.desc()
    ).all()
    
    result = []
    for t in trackings:
        result.append({
            'id': t.id,
            'orderId': t.order_id,
            'status': t.status,
            'statusText': t.status_text,
            'description': t.description,
            'operator': t.operator,
            'createTime': format_datetime(t.create_time)
        })
    
    return success_response(result)

@order_bp.route('/by-no', methods=['GET'])
@jwt_required()
def get_order_by_no():
    user_id = get_jwt_identity()
    order_no = request.args.get('orderNo', '')
    
    if not order_no:
        return error_response('缺少订单号', 400)
    
    order = Order.query.filter_by(order_no=order_no, user_id=user_id).first()
    
    if not order:
        return error_response('订单不存在', 404)
    
    return get_order_detail(order.id)

@order_bp.route('/preview', methods=['POST'])
@jwt_required()
def get_order_preview():
    user_id = get_jwt_identity()
    data = request.get_json()
    
    cart_ids = data.get('cartIds', [])
    address_id = data.get('addressId')
    delivery_type = data.get('deliveryType', 'delivery')
    store_id = data.get('storeId', 1)
    coupon_id = data.get('couponId')
    use_integral = data.get('useIntegral', False)
    
    if not cart_ids:
        return error_response('购物车项不能为空', 400)
    
    cart_items = CartItem.query.filter(
        CartItem.id.in_(cart_ids),
        CartItem.user_id == user_id,
        CartItem.selected == True
    ).all()
    
    if not cart_items:
        return error_response('购物车项不存在或未选中', 400)
    
    goods_total = 0.0
    goods_count = 0
    items = []
    
    for item in cart_items:
        goods = Goods.query.get(item.goods_id)
        if not goods or goods.status != 1:
            return error_response(f'商品 {item.goods_name} 已下架', 400)
        
        if item.sku_id:
            sku = GoodsSku.query.get(item.sku_id)
            if not sku or sku.status != 1:
                return error_response(f'商品 {item.goods_name} 规格不存在', 400)
            price = sku.price
        else:
            price = goods.price
        
        item_total = price * item.quantity
        goods_total += item_total
        goods_count += item.quantity
        
        allergens = item.allergens.split(',') if item.allergens else []
        items.append({
            'id': item.id,
            'orderId': 0,
            'goodsId': item.goods_id,
            'goodsName': item.goods_name,
            'goodsImage': item.goods_image,
            'skuId': item.sku_id,
            'skuName': item.sku_name,
            'skuSpecs': item.sku_specs,
            'price': price,
            'quantity': item.quantity,
            'totalPrice': item_total,
            'allergens': allergens
        })
    
    delivery_fee = Config.DELIVERY_FEE if delivery_type == 'delivery' else 0.0
    if goods_total >= Config.FREE_DELIVERY_AMOUNT:
        delivery_fee = 0.0
    
    package_fee = 0.0
    
    discount = 0.0
    coupon_discount = 0.0
    integral_discount = 0.0
    
    user = User.query.get(user_id)
    available_integral = user.integral if user else 0
    
    if use_integral and available_integral > 0:
        integral_discount = available_integral / 100
        discount += integral_discount
    
    available_coupons = []
    user_coupons = UserCoupon.query.filter_by(
        user_id=user_id,
        status='unused'
    ).all()
    
    for uc in user_coupons:
        coupon = Coupon.query.get(uc.coupon_id)
        if coupon and goods_total >= coupon.min_amount:
            available_coupons.append({
                'id': uc.id,
                'couponId': uc.coupon_id,
                'couponName': uc.coupon_name,
                'type': uc.type,
                'discount': uc.discount,
                'amount': uc.amount,
                'minAmount': uc.min_amount,
                'status': uc.status,
                'receiveTime': format_datetime(uc.receive_time),
                'expireTime': format_datetime(uc.expire_time)
            })
    
    total_amount = goods_total + delivery_fee + package_fee
    final_price = max(0, total_amount - discount)
    
    return success_response({
        'items': items,
        'goodsCount': goods_count,
        'goodsTotal': round(goods_total, 2),
        'deliveryFee': round(delivery_fee, 2),
        'packageFee': round(package_fee, 2),
        'discount': round(discount, 2),
        'couponDiscount': round(coupon_discount, 2),
        'integralDiscount': round(integral_discount, 2),
        'totalAmount': round(total_amount, 2),
        'availableCoupons': available_coupons,
        'availableIntegral': available_integral
    })
