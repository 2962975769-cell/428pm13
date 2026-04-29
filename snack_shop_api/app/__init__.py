from flask import Flask, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from datetime import datetime, timedelta

from app.config import Config
from app.models import db
from app.routes import register_blueprints

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    CORS(app)
    
    db.init_app(app)
    
    jwt = JWTManager(app)
    
    @jwt.unauthorized_loader
    def unauthorized_callback(error):
        return jsonify({
            'code': 401,
            'message': '请先登录'
        }), 401
    
    @jwt.expired_token_loader
    def expired_token_callback(jwt_header, jwt_payload):
        return jsonify({
            'code': 401,
            'message': '登录已过期，请重新登录'
        }), 401
    
    @jwt.invalid_token_loader
    def invalid_token_callback(error):
        return jsonify({
            'code': 401,
            'message': '无效的token'
        }), 401
    
    register_blueprints(app)
    
    @app.route('/api/health', methods=['GET'])
    def health_check():
        return jsonify({
            'code': 200,
            'message': 'OK',
            'timestamp': datetime.now().isoformat()
        })
    
    @app.errorhandler(404)
    def not_found_error(error):
        return jsonify({
            'code': 404,
            'message': '资源不存在'
        }), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()
        return jsonify({
            'code': 500,
            'message': '服务器内部错误'
        }), 500
    
    return app

def init_database(app):
    with app.app_context():
        db.create_all()
        print('数据库表创建完成')
        
        from app.models import MemberLevel, GoodsCategory, Goods, GoodsSku, Coupon, Activity, Store, Merchant, User
        
        if not MemberLevel.query.first():
            levels = [
                MemberLevel(
                    name='普通会员',
                    level=0,
                    min_integral=0,
                    max_integral=999,
                    icon='',
                    color='#999999',
                    discount=1.0,
                    free_shipping=False,
                    free_shipping_amount=50.0,
                    extra_integral=0,
                    birthday_coupon=False,
                    sort=0
                ),
                MemberLevel(
                    name='银卡会员',
                    level=1,
                    min_integral=1000,
                    max_integral=4999,
                    icon='',
                    color='#C0C0C0',
                    discount=0.95,
                    free_shipping=False,
                    free_shipping_amount=30.0,
                    extra_integral=10,
                    birthday_coupon=False,
                    sort=1
                ),
                MemberLevel(
                    name='金卡会员',
                    level=2,
                    min_integral=5000,
                    max_integral=19999,
                    icon='',
                    color='#FFD700',
                    discount=0.9,
                    free_shipping=True,
                    free_shipping_amount=0.0,
                    extra_integral=20,
                    birthday_coupon=True,
                    sort=2
                ),
                MemberLevel(
                    name='钻石会员',
                    level=3,
                    min_integral=20000,
                    max_integral=999999999,
                    icon='',
                    color='#B9F2FF',
                    discount=0.85,
                    free_shipping=True,
                    free_shipping_amount=0.0,
                    extra_integral=50,
                    birthday_coupon=True,
                    sort=3
                )
            ]
            
            for level in levels:
                db.session.add(level)
            db.session.commit()
            print('会员等级初始化完成')
        
        if not GoodsCategory.query.first():
            categories = [
                GoodsCategory(name='休闲零食', icon='', parent_id=0, level=1, sort=1),
                GoodsCategory(name='坚果炒货', icon='', parent_id=0, level=1, sort=2),
                GoodsCategory(name='糖果巧克力', icon='', parent_id=0, level=1, sort=3),
                GoodsCategory(name='饼干糕点', icon='', parent_id=0, level=1, sort=4),
                GoodsCategory(name='卤味熟食', icon='', parent_id=0, level=1, sort=5),
                GoodsCategory(name='饮料饮品', icon='', parent_id=0, level=1, sort=6),
            ]
            
            for cat in categories:
                db.session.add(cat)
            db.session.commit()
            print('商品分类初始化完成')
        
        if not Store.query.first():
            store = Store(
                name='零食小店',
                logo='',
                description='精选全球优质零食，为您带来美味体验',
                phone='400-123-4567',
                province='广东省',
                city='深圳市',
                district='南山区',
                address='科技园南路88号',
                full_address='广东省深圳市南山区科技园南路88号',
                latitude=22.5431,
                longitude=113.9413,
                delivery_range=5.0,
                delivery_fee=5.0,
                free_delivery_amount=50.0,
                self_pickup=True,
                delivery=True
            )
            db.session.add(store)
            db.session.commit()
            print('店铺初始化完成')
        
        if not Goods.query.first():
            categories = GoodsCategory.query.all()
            category_map = {cat.name: cat.id for cat in categories}
            
            goods_list = [
                {
                    'name': '日本卡乐比薯片原味',
                    'image': '',
                    'price': 29.9,
                    'original_price': 35.0,
                    'stock': 100,
                    'sales': 256,
                    'unit': '包',
                    'category_name': '休闲零食',
                    'is_hot': True,
                    'is_recommend': True,
                    'allergens': '小麦,牛奶',
                    'specs': [
                        {'name': '口味', 'values': ['原味', '番茄味', '烧烤味']}
                    ],
                    'skus': [
                        {'name': '原味', 'specs': '口味:原味', 'price': 29.9, 'stock': 50},
                        {'name': '番茄味', 'specs': '口味:番茄味', 'price': 29.9, 'stock': 30},
                        {'name': '烧烤味', 'specs': '口味:烧烤味', 'price': 29.9, 'stock': 20}
                    ]
                },
                {
                    'name': '三只松鼠夏威夷果',
                    'image': '',
                    'price': 45.9,
                    'original_price': 59.0,
                    'stock': 80,
                    'sales': 189,
                    'unit': '袋',
                    'category_name': '坚果炒货',
                    'is_hot': True,
                    'is_new': True,
                    'allergens': '坚果',
                    'specs': [],
                    'skus': []
                },
                {
                    'name': '德芙丝滑牛奶巧克力',
                    'image': '',
                    'price': 39.9,
                    'original_price': 49.9,
                    'stock': 150,
                    'sales': 423,
                    'unit': '盒',
                    'category_name': '糖果巧克力',
                    'is_recommend': True,
                    'allergens': '牛奶,可可',
                    'specs': [
                        {'name': '规格', 'values': ['80g', '150g', '252g']}
                    ],
                    'skus': [
                        {'name': '80g', 'specs': '规格:80g', 'price': 19.9, 'stock': 60},
                        {'name': '150g', 'specs': '规格:150g', 'price': 39.9, 'stock': 50},
                        {'name': '252g', 'specs': '规格:252g', 'price': 59.9, 'stock': 40}
                    ]
                },
                {
                    'name': '良品铺子猪肉脯',
                    'image': '',
                    'price': 35.9,
                    'original_price': 45.0,
                    'stock': 60,
                    'sales': 312,
                    'unit': '袋',
                    'category_name': '卤味熟食',
                    'is_hot': True,
                    'is_recommend': True,
                    'allergens': '',
                    'specs': [
                        {'name': '口味', 'values': ['原味', '香辣味']}
                    ],
                    'skus': [
                        {'name': '原味', 'specs': '口味:原味', 'price': 35.9, 'stock': 35},
                        {'name': '香辣味', 'specs': '口味:香辣味', 'price': 35.9, 'stock': 25}
                    ]
                },
                {
                    'name': '奥利奥夹心饼干',
                    'image': '',
                    'price': 19.9,
                    'original_price': 25.0,
                    'stock': 200,
                    'sales': 567,
                    'unit': '盒',
                    'category_name': '饼干糕点',
                    'is_hot': True,
                    'is_new': True,
                    'allergens': '小麦,牛奶',
                    'specs': [
                        {'name': '口味', 'values': ['原味', '巧克力味', '草莓味']}
                    ],
                    'skus': [
                        {'name': '原味', 'specs': '口味:原味', 'price': 19.9, 'stock': 80},
                        {'name': '巧克力味', 'specs': '口味:巧克力味', 'price': 19.9, 'stock': 60},
                        {'name': '草莓味', 'specs': '口味:草莓味', 'price': 19.9, 'stock': 60}
                    ]
                },
                {
                    'name': '农夫山泉矿泉水',
                    'image': '',
                    'price': 2.5,
                    'original_price': 3.0,
                    'stock': 500,
                    'sales': 892,
                    'unit': '瓶',
                    'category_name': '饮料饮品',
                    'is_recommend': True,
                    'allergens': '',
                    'specs': [],
                    'skus': []
                }
            ]
            
            for goods_data in goods_list:
                category_id = category_map.get(goods_data.get('category_name', ''), 1)
                
                goods = Goods(
                    name=goods_data['name'],
                    image=goods_data['image'],
                    price=goods_data['price'],
                    original_price=goods_data['original_price'],
                    stock=goods_data['stock'],
                    sales=goods_data['sales'],
                    unit=goods_data['unit'],
                    category_id=category_id,
                    category_name=goods_data['category_name'],
                    is_hot=goods_data.get('is_hot', False),
                    is_new=goods_data.get('is_new', False),
                    is_recommend=goods_data.get('is_recommend', False),
                    allergens=goods_data.get('allergens', '')
                )
                db.session.add(goods)
                db.session.flush()
                
                for spec_data in goods_data.get('specs', []):
                    spec = GoodsSpec(
                        goods_id=goods.id,
                        name=spec_data['name'],
                        values=','.join(spec_data['values'])
                    )
                    db.session.add(spec)
                
                for sku_data in goods_data.get('skus', []):
                    sku = GoodsSku(
                        goods_id=goods.id,
                        name=sku_data['name'],
                        specs=sku_data['specs'],
                        price=sku_data['price'],
                        original_price=goods_data['original_price'],
                        stock=sku_data['stock']
                    )
                    db.session.add(sku)
            
            db.session.commit()
            print('商品初始化完成')
        
        if not Coupon.query.first():
            now = datetime.now()
            coupons = [
                Coupon(
                    name='新用户专享券',
                    type='full_reduction',
                    amount=10.0,
                    min_amount=50.0,
                    scope='all',
                    total_quantity=1000,
                    remain_quantity=1000,
                    per_limit=1,
                    start_time=now,
                    end_time=now + timedelta(days=30),
                    description='新用户专享，满50减10',
                    sort=1
                ),
                Coupon(
                    name='满100减20',
                    type='full_reduction',
                    amount=20.0,
                    min_amount=100.0,
                    scope='all',
                    total_quantity=500,
                    remain_quantity=500,
                    per_limit=2,
                    start_time=now,
                    end_time=now + timedelta(days=15),
                    description='全场通用，满100减20',
                    sort=2
                ),
                Coupon(
                    name='8.8折优惠券',
                    type='discount',
                    discount=0.88,
                    min_amount=0.0,
                    scope='category',
                    scope_ids='1',
                    total_quantity=300,
                    remain_quantity=300,
                    per_limit=1,
                    start_time=now,
                    end_time=now + timedelta(days=7),
                    description='休闲零食8.8折',
                    sort=3
                )
            ]
            
            for coupon in coupons:
                db.session.add(coupon)
            db.session.commit()
            print('优惠券初始化完成')
        
        if not Activity.query.first():
            now = datetime.now()
            activities = [
                Activity(
                    name='限时秒杀',
                    type='seckill',
                    goods_id=1,
                    goods_name='日本卡乐比薯片原味',
                    goods_image='',
                    original_price=29.9,
                    activity_price=19.9,
                    total_stock=50,
                    remain_stock=50,
                    limit_quantity=2,
                    per_limit=2,
                    start_time=now - timedelta(hours=1),
                    end_time=now + timedelta(hours=23),
                    status='active',
                    is_hot=True,
                    sort=1
                ),
                Activity(
                    name='拼团特惠',
                    type='group',
                    goods_id=2,
                    goods_name='三只松鼠夏威夷果',
                    goods_image='',
                    original_price=45.9,
                    activity_price=35.9,
                    group_count=3,
                    total_stock=100,
                    remain_stock=100,
                    per_limit=3,
                    valid_hours=24,
                    start_time=now,
                    end_time=now + timedelta(days=7),
                    status='active',
                    is_recommend=True,
                    sort=2
                ),
                Activity(
                    name='满减活动',
                    type='discount',
                    discount=0.9,
                    min_amount=99.0,
                    max_amount=500.0,
                    start_time=now,
                    end_time=now + timedelta(days=10),
                    status='active',
                    scope='all',
                    sort=3
                )
            ]
            
            for activity in activities:
                db.session.add(activity)
            db.session.commit()
            print('活动初始化完成')
        
        print('数据库初始化完成！')

app = create_app()

if __name__ == '__main__':
    init_database(app)
    app.run(debug=True, host='0.0.0.0', port=5000)
