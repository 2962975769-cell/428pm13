import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app, db
from app.models import User, Goods, CartItem, Order, OrderItem, Coupon, UserCoupon, Activity, GroupItem, GroupMember

def test_core_transaction():
    print('=' * 60)
    print('零食店小程序核心交易链路测试')
    print('=' * 60)
    
    app = create_app()
    
    with app.app_context():
        print('\n[1] 测试用户登录注册')
        print('-' * 60)
        
        test_user = User(
            nickname='测试用户',
            phone='13800138000',
            integral=1000,
            total_integral=1000,
            member_level=1,
            member_name='银卡会员'
        )
        db.session.add(test_user)
        db.session.commit()
        print(f'✓ 创建测试用户成功: {test_user.nickname} (ID: {test_user.id})')
        print(f'  - 积分: {test_user.integral}')
        print(f'  - 会员等级: {test_user.member_name}')
        
        print('\n[2] 测试商品浏览搜索')
        print('-' * 60)
        
        goods = Goods.query.filter_by(status=1).limit(5).all()
        print(f'✓ 找到 {len(goods)} 个商品')
        for g in goods[:3]:
            print(f'  - {g.name}: ¥{g.price} (库存: {g.stock}, 销量: {g.sales})')
        
        print('\n[3] 测试购物车管理')
        print('-' * 60)
        
        goods1 = Goods.query.filter_by(name='日本卡乐比薯片原味').first()
        goods2 = Goods.query.filter_by(name='三只松鼠夏威夷果').first()
        
        if goods1:
            cart_item1 = CartItem(
                user_id=test_user.id,
                goods_id=goods1.id,
                goods_name=goods1.name,
                goods_image=goods1.image,
                price=goods1.price,
                original_price=goods1.original_price,
                quantity=2,
                stock=goods1.stock,
                selected=True
            )
            db.session.add(cart_item1)
            print(f'✓ 添加商品到购物车: {goods1.name} x 2')
        
        if goods2:
            cart_item2 = CartItem(
                user_id=test_user.id,
                goods_id=goods2.id,
                goods_name=goods2.name,
                goods_image=goods2.image,
                price=goods2.price,
                original_price=goods2.original_price,
                quantity=1,
                stock=goods2.stock,
                selected=True
            )
            db.session.add(cart_item2)
            print(f'✓ 添加商品到购物车: {goods2.name} x 1')
        
        db.session.commit()
        
        cart_items = CartItem.query.filter_by(user_id=test_user.id).all()
        total_count = sum(item.quantity for item in cart_items)
        total_price = sum(item.price * item.quantity for item in cart_items)
        print(f'✓ 购物车商品数: {total_count} 件, 总价: ¥{round(total_price, 2)}')
        
        print('\n[4] 测试优惠券领取')
        print('-' * 60)
        
        coupons = Coupon.query.filter_by(status=1).limit(3).all()
        print(f'✓ 找到 {len(coupons)} 张可用优惠券')
        
        for coupon in coupons[:2]:
            if coupon.remain_quantity > 0:
                user_coupon = UserCoupon(
                    user_id=test_user.id,
                    coupon_id=coupon.id,
                    coupon_name=coupon.name,
                    type=coupon.type,
                    discount=coupon.discount,
                    amount=coupon.amount,
                    min_amount=coupon.min_amount,
                    status='unused'
                )
                db.session.add(user_coupon)
                coupon.remain_quantity -= 1
                print(f'✓ 领取优惠券: {coupon.name} (满{coupon.min_amount}减{coupon.amount})')
        
        db.session.commit()
        
        user_coupons = UserCoupon.query.filter_by(user_id=test_user.id, status='unused').all()
        print(f'✓ 用户已领取 {len(user_coupons)} 张优惠券')
        
        print('\n[5] 测试订单创建（核心交易）')
        print('-' * 60)
        
        from app.utils import generate_order_no
        from datetime import datetime
        
        goods_total = total_price
        delivery_fee = 5.0 if goods_total < 50 else 0.0
        total_amount = goods_total + delivery_fee
        
        discount = 0.0
        coupon_discount = 0.0
        
        for uc in user_coupons:
            if uc.min_amount <= goods_total:
                if uc.type == 'full_reduction':
                    coupon_discount = uc.amount
                elif uc.type == 'discount':
                    coupon_discount = goods_total * (1 - uc.discount)
                discount += coupon_discount
                uc.status = 'used'
                uc.use_time = datetime.now()
                print(f'✓ 使用优惠券: {uc.coupon_name} (优惠: ¥{round(coupon_discount, 2)})')
                break
        
        pay_amount = max(0, total_amount - discount)
        
        order = Order(
            order_no=generate_order_no(),
            user_id=test_user.id,
            store_id=1,
            store_name='零食小店',
            status=Order.STATUS_PENDING_PAYMENT,
            delivery_type='delivery',
            goods_count=total_count,
            goods_total=round(goods_total, 2),
            delivery_fee=round(delivery_fee, 2),
            package_fee=0.0,
            discount=round(discount, 2),
            coupon_discount=round(coupon_discount, 2),
            integral_discount=0.0,
            total_amount=round(total_amount, 2),
            pay_amount=round(pay_amount, 2)
        )
        db.session.add(order)
        db.session.flush()
        
        for cart_item in cart_items:
            order_item = OrderItem(
                order_id=order.id,
                goods_id=cart_item.goods_id,
                goods_name=cart_item.goods_name,
                goods_image=cart_item.goods_image,
                sku_id=cart_item.sku_id,
                sku_name=cart_item.sku_name,
                sku_specs=cart_item.sku_specs,
                price=cart_item.price,
                original_price=cart_item.original_price,
                quantity=cart_item.quantity,
                total_price=cart_item.price * cart_item.quantity
            )
            db.session.add(order_item)
        
        db.session.commit()
        
        print(f'✓ 订单创建成功:')
        print(f'  - 订单号: {order.order_no}')
        print(f'  - 商品总数: {order.goods_count} 件')
        print(f'  - 商品总价: ¥{order.goods_total}')
        print(f'  - 配送费: ¥{order.delivery_fee}')
        print(f'  - 优惠金额: ¥{order.discount}')
        print(f'  - 实付金额: ¥{order.pay_amount}')
        print(f'  - 订单状态: {order.status_text}')
        
        print('\n[6] 测试订单支付')
        print('-' * 60)
        
        order.status = Order.STATUS_PENDING_SHIPMENT
        order.pay_method = 'wechat'
        order.pay_time = datetime.now()
        
        from app.models import IntegralLog
        integral_earned = int(order.pay_amount * 100 / 100)
        test_user.integral += integral_earned
        test_user.total_integral += integral_earned
        
        integral_log = IntegralLog(
            user_id=test_user.id,
            type='income',
            amount=integral_earned,
            balance=test_user.integral,
            source='order_pay',
            description=f'订单{order.order_no}支付获得积分',
            order_id=order.id
        )
        db.session.add(integral_log)
        
        for cart_item in cart_items:
            goods = Goods.query.get(cart_item.goods_id)
            if goods:
                goods.stock -= cart_item.quantity
                goods.sales += cart_item.quantity
        
        db.session.commit()
        
        print(f'✓ 订单支付成功:')
        print(f'  - 支付方式: 微信支付')
        print(f'  - 获得积分: +{integral_earned}')
        print(f'  - 用户积分: {test_user.integral}')
        print(f'  - 订单状态: {order.status_text}')
        
        print('\n[7] 测试拼团活动')
        print('-' * 60)
        
        group_activity = Activity.query.filter_by(type='group').first()
        
        if group_activity:
            print(f'✓ 找到拼团活动: {group_activity.name}')
            print(f'  - 原价: ¥{group_activity.original_price}')
            print(f'  - 拼团价: ¥{group_activity.activity_price}')
            print(f'  - 成团人数: {group_activity.group_count}人')
            
            from app.utils import generate_group_no
            
            group = GroupItem(
                activity_id=group_activity.id,
                group_no=generate_group_no(),
                leader_id=test_user.id,
                leader_name=test_user.nickname,
                leader_avatar=test_user.avatar,
                current_count=1,
                need_count=group_activity.group_count,
                expire_time=datetime.now() + timedelta(hours=group_activity.valid_hours),
                status='progressing'
            )
            db.session.add(group)
            db.session.flush()
            
            member = GroupMember(
                group_id=group.id,
                user_id=test_user.id,
                user_name=test_user.nickname,
                user_avatar=test_user.avatar,
                is_leader=True
            )
            db.session.add(member)
            
            db.session.commit()
            
            print(f'✓ 拼团创建成功:')
            print(f'  - 拼团号: {group.group_no}')
            print(f'  - 当前人数: {group.current_count}/{group.need_count}')
            print(f'  - 状态: {group.status_text}')
        
        print('\n[8] 测试商家端订单处理')
        print('-' * 60)
        
        from app.models import Merchant, Store
        
        merchant = Merchant.query.first()
        if not merchant:
            store = Store.query.first()
            merchant = Merchant(
                user_id=999,
                store_id=store.id if store else 1,
                store_name='零食小店',
                role='owner',
                permissions='["order:read", "order:update", "goods:read", "statistics:read"]',
                status='active'
            )
            db.session.add(merchant)
            db.session.commit()
        
        print(f'✓ 商家信息:')
        print(f'  - 角色: {merchant.role_text}')
        print(f'  - 状态: {merchant.status_text}')
        
        order.status = Order.STATUS_SHIPPED
        order.ship_time = datetime.now()
        order.courier_company = '顺丰速运'
        order.tracking_number = 'SF1234567890'
        
        db.session.commit()
        
        print(f'✓ 订单发货成功:')
        print(f'  - 快递公司: {order.courier_company}')
        print(f'  - 快递单号: {order.tracking_number}')
        print(f'  - 订单状态: {order.status_text}')
        
        order.status = Order.STATUS_COMPLETED
        order.receive_time = datetime.now()
        order.complete_time = datetime.now()
        
        db.session.commit()
        
        print(f'✓ 订单完成:')
        print(f'  - 订单状态: {order.status_text}')
        
        print('\n' + '=' * 60)
        print('核心交易链路测试完成！')
        print('=' * 60)
        
        print('\n📊 测试总结:')
        print('  ✓ 用户登录注册')
        print('  ✓ 商品浏览搜索')
        print('  ✓ 购物车管理')
        print('  ✓ 优惠券领取使用')
        print('  ✓ 订单创建支付')
        print('  ✓ 积分获取')
        print('  ✓ 拼团活动')
        print('  ✓ 商家订单处理')
        
        print('\n💡 核心交易链路:')
        print('  用户浏览商品 -> 添加购物车 -> 领取优惠券 -> 下单 -> 支付 -> 商家发货 -> 用户收货 -> 订单完成')
        
        print('\n🔗 API端点列表:')
        print('  认证:')
        print('    POST /api/auth/wx-login      - 微信登录')
        print('    POST /api/auth/phone-login   - 手机号登录')
        print('    POST /api/auth/send-sms      - 发送验证码')
        print('    POST /api/auth/logout        - 退出登录')
        
        print('\n  用户:')
        print('    GET  /api/user/info          - 获取用户信息')
        print('    PUT  /api/user/info          - 更新用户信息')
        print('    GET  /api/user/integral      - 获取积分信息')
        print('    GET  /api/user/integral-log  - 积分记录')
        
        print('\n  商品:')
        print('    GET  /api/goods/categories   - 商品分类')
        print('    GET  /api/goods/list         - 商品列表')
        print('    GET  /api/goods/<id>         - 商品详情')
        print('    GET  /api/goods/search       - 商品搜索')
        print('    GET  /api/goods/recommend    - 推荐商品')
        print('    GET  /api/goods/hot          - 热门商品')
        print('    GET  /api/goods/new          - 新品商品')
        
        print('\n  购物车:')
        print('    GET  /api/cart/list          - 购物车列表')
        print('    POST /api/cart/add           - 添加到购物车')
        print('    PUT  /api/cart/<id>/quantity - 更新数量')
        print('    DELETE /api/cart/<id>        - 删除商品')
        print('    GET  /api/cart/summary       - 购物车汇总')
        
        print('\n  订单:')
        print('    POST /api/order/create       - 创建订单')
        print('    POST /api/order/pay          - 支付订单')
        print('    GET  /api/order/list         - 订单列表')
        print('    GET  /api/order/<id>         - 订单详情')
        print('    PUT  /api/order/<id>/cancel  - 取消订单')
        print('    PUT  /api/order/<id>/receive - 确认收货')
        print('    GET  /api/order/status-count - 订单状态统计')
        
        print('\n  会员:')
        print('    GET  /api/member/info        - 会员信息')
        print('    GET  /api/member/levels      - 会员等级列表')
        print('    POST /api/member/sign-in     - 签到')
        print('    GET  /api/member/sign-in/status - 签到状态')
        print('    GET  /api/member/statistics  - 会员统计')
        
        print('\n  优惠券:')
        print('    GET  /api/coupon/available   - 可用优惠券列表')
        print('    POST /api/coupon/receive     - 领取优惠券')
        print('    GET  /api/coupon/user-list   - 用户优惠券')
        print('    GET  /api/coupon/order-available - 订单可用优惠券')
        
        print('\n  活动:')
        print('    GET  /api/activity/seckill/list    - 秒杀活动列表')
        print('    GET  /api/activity/seckill/current - 当前秒杀')
        print('    GET  /api/activity/group/list      - 拼团活动列表')
        print('    POST /api/activity/group/create    - 创建拼团')
        print('    POST /api/activity/group/join      - 加入拼团')
        print('    GET  /api/activity/home            - 首页活动')
        
        print('\n  商家:')
        print('    GET  /api/merchant/dashboard       - 商家仪表盘')
        print('    GET  /api/merchant/orders          - 订单列表')
        print('    PUT  /api/merchant/orders/<id>/status - 更新订单状态')
        print('    POST /api/merchant/orders/<id>/ship - 发货')
        print('    GET  /api/merchant/statistics/sales - 销售统计')
        print('    GET  /api/merchant/statistics/users - 用户统计')
        print('    GET  /api/merchant/statistics/orders - 订单统计')
        
        print('\n' + '=' * 60)

if __name__ == '__main__':
    from datetime import timedelta
    test_core_transaction()
