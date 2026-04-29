from datetime import datetime, timedelta

MEMBER_LEVELS = [
    {
        'name': '普通会员',
        'level': 0,
        'min_integral': 0,
        'max_integral': 999,
        'icon': '',
        'color': '#999999',
        'discount': 1.0,
        'free_shipping': False,
        'free_shipping_amount': 50.0,
        'extra_integral': 0,
        'birthday_coupon': False,
        'sort': 0
    },
    {
        'name': '银卡会员',
        'level': 1,
        'min_integral': 1000,
        'max_integral': 4999,
        'icon': '',
        'color': '#C0C0C0',
        'discount': 0.95,
        'free_shipping': False,
        'free_shipping_amount': 30.0,
        'extra_integral': 10,
        'birthday_coupon': False,
        'sort': 1
    },
    {
        'name': '金卡会员',
        'level': 2,
        'min_integral': 5000,
        'max_integral': 19999,
        'icon': '',
        'color': '#FFD700',
        'discount': 0.9,
        'free_shipping': True,
        'free_shipping_amount': 0.0,
        'extra_integral': 20,
        'birthday_coupon': True,
        'sort': 2
    },
    {
        'name': '钻石会员',
        'level': 3,
        'min_integral': 20000,
        'max_integral': 999999999,
        'icon': '',
        'color': '#B9F2FF',
        'discount': 0.85,
        'free_shipping': True,
        'free_shipping_amount': 0.0,
        'extra_integral': 50,
        'birthday_coupon': True,
        'sort': 3
    }
]

GOODS_CATEGORIES = [
    {'name': '休闲零食', 'icon': '', 'parent_id': 0, 'level': 1, 'sort': 1},
    {'name': '坚果炒货', 'icon': '', 'parent_id': 0, 'level': 1, 'sort': 2},
    {'name': '糖果巧克力', 'icon': '', 'parent_id': 0, 'level': 1, 'sort': 3},
    {'name': '饼干糕点', 'icon': '', 'parent_id': 0, 'level': 1, 'sort': 4},
    {'name': '卤味熟食', 'icon': '', 'parent_id': 0, 'level': 1, 'sort': 5},
    {'name': '饮料饮品', 'icon': '', 'parent_id': 0, 'level': 1, 'sort': 6},
]

STORE_DATA = {
    'name': '零食小店',
    'logo': '',
    'description': '精选全球优质零食，为您带来美味体验',
    'phone': '400-123-4567',
    'province': '广东省',
    'city': '深圳市',
    'district': '南山区',
    'address': '科技园南路88号',
    'full_address': '广东省深圳市南山区科技园南路88号',
    'latitude': 22.5431,
    'longitude': 113.9413,
    'delivery_range': 5.0,
    'delivery_fee': 5.0,
    'free_delivery_amount': 50.0,
    'self_pickup': True,
    'delivery': True
}

GOODS_DATA = [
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

def get_coupon_data(now):
    return [
        {
            'name': '新用户专享券',
            'type': 'full_reduction',
            'amount': 10.0,
            'min_amount': 50.0,
            'scope': 'all',
            'total_quantity': 1000,
            'remain_quantity': 1000,
            'per_limit': 1,
            'start_time': now,
            'end_time': now + timedelta(days=30),
            'description': '新用户专享，满50减10',
            'sort': 1
        },
        {
            'name': '满100减20',
            'type': 'full_reduction',
            'amount': 20.0,
            'min_amount': 100.0,
            'scope': 'all',
            'total_quantity': 500,
            'remain_quantity': 500,
            'per_limit': 2,
            'start_time': now,
            'end_time': now + timedelta(days=15),
            'description': '全场通用，满100减20',
            'sort': 2
        },
        {
            'name': '8.8折优惠券',
            'type': 'discount',
            'discount': 0.88,
            'min_amount': 0.0,
            'scope': 'category',
            'scope_ids': '1',
            'total_quantity': 300,
            'remain_quantity': 300,
            'per_limit': 1,
            'start_time': now,
            'end_time': now + timedelta(days=7),
            'description': '休闲零食8.8折',
            'sort': 3
        }
    ]

def get_activity_data(now):
    return [
        {
            'name': '限时秒杀',
            'type': 'seckill',
            'goods_id': 1,
            'goods_name': '日本卡乐比薯片原味',
            'goods_image': '',
            'original_price': 29.9,
            'activity_price': 19.9,
            'total_stock': 50,
            'remain_stock': 50,
            'limit_quantity': 2,
            'per_limit': 2,
            'start_time': now - timedelta(hours=1),
            'end_time': now + timedelta(hours=23),
            'status': 'active',
            'is_hot': True,
            'sort': 1
        },
        {
            'name': '拼团特惠',
            'type': 'group',
            'goods_id': 2,
            'goods_name': '三只松鼠夏威夷果',
            'goods_image': '',
            'original_price': 45.9,
            'activity_price': 35.9,
            'group_count': 3,
            'total_stock': 100,
            'remain_stock': 100,
            'per_limit': 3,
            'valid_hours': 24,
            'start_time': now,
            'end_time': now + timedelta(days=7),
            'status': 'active',
            'is_recommend': True,
            'sort': 2
        },
        {
            'name': '满减活动',
            'type': 'discount',
            'discount': 0.9,
            'min_amount': 99.0,
            'max_amount': 500.0,
            'start_time': now,
            'end_time': now + timedelta(days=10),
            'status': 'active',
            'scope': 'all',
            'sort': 3
        }
    ]
