from datetime import datetime
from app.models import db

class Coupon(db.Model):
    __tablename__ = 'coupon'
    
    TYPE_DISCOUNT = 'discount'
    TYPE_FULL_REDUCTION = 'full_reduction'
    TYPE_FREE_SHIPPING = 'free_shipping'
    
    TYPE_TEXT_MAP = {
        TYPE_DISCOUNT: '折扣券',
        TYPE_FULL_REDUCTION: '满减券',
        TYPE_FREE_SHIPPING: '免邮券'
    }
    
    SCOPE_ALL = 'all'
    SCOPE_CATEGORY = 'category'
    SCOPE_GOODS = 'goods'
    
    SCOPE_TEXT_MAP = {
        SCOPE_ALL: '全场通用',
        SCOPE_CATEGORY: '指定分类',
        SCOPE_GOODS: '指定商品'
    }
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    type = db.Column(db.String(20), default=TYPE_FULL_REDUCTION)
    discount = db.Column(db.Float, default=1.0)
    amount = db.Column(db.Float, default=0.0)
    min_amount = db.Column(db.Float, default=0.0)
    scope = db.Column(db.String(20), default=SCOPE_ALL)
    scope_ids = db.Column(db.Text, default='')
    total_quantity = db.Column(db.Integer, default=0)
    used_quantity = db.Column(db.Integer, default=0)
    remain_quantity = db.Column(db.Integer, default=0)
    per_limit = db.Column(db.Integer, default=1)
    start_time = db.Column(db.DateTime)
    end_time = db.Column(db.DateTime)
    validity_days = db.Column(db.Integer, default=0)
    description = db.Column(db.String(500), default='')
    image = db.Column(db.String(255), default='')
    status = db.Column(db.Integer, default=1)
    create_time = db.Column(db.DateTime, default=datetime.now)
    update_time = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)
    
    user_coupons = db.relationship('UserCoupon', backref='coupon', lazy='dynamic')
    
    @property
    def type_text(self):
        return self.TYPE_TEXT_MAP.get(self.type, '未知类型')
    
    @property
    def scope_text(self):
        return self.SCOPE_TEXT_MAP.get(self.scope, '未知范围')

class UserCoupon(db.Model):
    __tablename__ = 'user_coupon'
    
    STATUS_UNUSED = 'unused'
    STATUS_USED = 'used'
    STATUS_EXPIRED = 'expired'
    
    STATUS_TEXT_MAP = {
        STATUS_UNUSED: '未使用',
        STATUS_USED: '已使用',
        STATUS_EXPIRED: '已过期'
    }
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False, index=True)
    coupon_id = db.Column(db.Integer, db.ForeignKey('coupon.id'), nullable=False, index=True)
    coupon_name = db.Column(db.String(100), default='')
    type = db.Column(db.String(20), default='')
    discount = db.Column(db.Float, default=1.0)
    amount = db.Column(db.Float, default=0.0)
    min_amount = db.Column(db.Float, default=0.0)
    status = db.Column(db.String(20), default=STATUS_UNUSED)
    receive_time = db.Column(db.DateTime, default=datetime.now)
    use_time = db.Column(db.DateTime)
    expire_time = db.Column(db.DateTime)
    order_id = db.Column(db.Integer, db.ForeignKey('order.id'))
    order_no = db.Column(db.String(50), default='')
    create_time = db.Column(db.DateTime, default=datetime.now)
    
    @property
    def status_text(self):
        return self.STATUS_TEXT_MAP.get(self.status, '未知状态')
    
    @property
    def type_text(self):
        return Coupon.TYPE_TEXT_MAP.get(self.type, '未知类型')
