from datetime import datetime
from flask import Flask
from app.models import db, MemberLevel, GoodsCategory, Goods, GoodsSpec, GoodsSku, Coupon, Activity, Store
from app.seeds.data import (
    MEMBER_LEVELS, 
    GOODS_CATEGORIES, 
    STORE_DATA, 
    GOODS_DATA,
    get_coupon_data,
    get_activity_data
)

class Seeder:
    def __init__(self, app: Flask):
        self.app = app

    def run(self, force: bool = False):
        with self.app.app_context():
            print('开始初始化数据库...')
            
            if self._is_seeded() and not force:
                print('数据库已初始化，跳过。使用 --force 参数强制重新初始化。')
                return False
            
            if force:
                print('强制模式：清除现有数据...')
                self._clear_data()
            
            self._seed_member_levels()
            self._seed_goods_categories()
            self._seed_store()
            self._seed_goods()
            self._seed_coupons()
            self._seed_activities()
            
            print('数据库初始化完成！')
            return True

    def _is_seeded(self) -> bool:
        return MemberLevel.query.first() is not None

    def _clear_data(self):
        try:
            Activity.query.delete()
            Coupon.query.delete()
            GoodsSku.query.delete()
            GoodsSpec.query.delete()
            Goods.query.delete()
            GoodsCategory.query.delete()
            Store.query.delete()
            MemberLevel.query.delete()
            db.session.commit()
            print('已清除所有种子数据')
        except Exception as e:
            db.session.rollback()
            print(f'清除数据时出错: {e}')
            raise

    def _seed_member_levels(self):
        if MemberLevel.query.first():
            print('会员等级已存在，跳过')
            return
        
        for level_data in MEMBER_LEVELS:
            level = MemberLevel(**level_data)
            db.session.add(level)
        
        db.session.commit()
        print(f'已创建 {len(MEMBER_LEVELS)} 个会员等级')

    def _seed_goods_categories(self):
        if GoodsCategory.query.first():
            print('商品分类已存在，跳过')
            return
        
        for cat_data in GOODS_CATEGORIES:
            category = GoodsCategory(**cat_data)
            db.session.add(category)
        
        db.session.commit()
        print(f'已创建 {len(GOODS_CATEGORIES)} 个商品分类')

    def _seed_store(self):
        if Store.query.first():
            print('店铺已存在，跳过')
            return
        
        store = Store(**STORE_DATA)
        db.session.add(store)
        db.session.commit()
        print('已创建店铺信息')

    def _seed_goods(self):
        if Goods.query.first():
            print('商品已存在，跳过')
            return
        
        categories = GoodsCategory.query.all()
        category_map = {cat.name: cat.id for cat in categories}
        
        for goods_data in GOODS_DATA:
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
        print(f'已创建 {len(GOODS_DATA)} 个商品')

    def _seed_coupons(self):
        if Coupon.query.first():
            print('优惠券已存在，跳过')
            return
        
        now = datetime.now()
        coupon_data = get_coupon_data(now)
        
        for coupon_data_item in coupon_data:
            coupon = Coupon(**coupon_data_item)
            db.session.add(coupon)
        
        db.session.commit()
        print(f'已创建 {len(coupon_data)} 张优惠券')

    def _seed_activities(self):
        if Activity.query.first():
            print('活动已存在，跳过')
            return
        
        now = datetime.now()
        activity_data = get_activity_data(now)
        
        for activity_data_item in activity_data:
            activity = Activity(**activity_data_item)
            db.session.add(activity)
        
        db.session.commit()
        print(f'已创建 {len(activity_data)} 个活动')
