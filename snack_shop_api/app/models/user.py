from datetime import datetime
from app.models import db

class User(db.Model):
    __tablename__ = 'user'
    
    id = db.Column(db.Integer, primary_key=True)
    nickname = db.Column(db.String(50), nullable=False, default='用户')
    avatar = db.Column(db.String(255), default='')
    phone = db.Column(db.String(20), unique=True, index=True)
    gender = db.Column(db.Integer, default=0)
    birthday = db.Column(db.String(20), default='')
    balance = db.Column(db.Float, default=0.0)
    freeze_balance = db.Column(db.Float, default=0.0)
    integral = db.Column(db.Integer, default=0)
    total_integral = db.Column(db.Integer, default=0)
    member_level = db.Column(db.Integer, default=0)
    member_name = db.Column(db.String(50), default='普通会员')
    is_merchant = db.Column(db.Boolean, default=False)
    password_hash = db.Column(db.String(255), default='')
    openid = db.Column(db.String(100), unique=True, index=True)
    unionid = db.Column(db.String(100), default='')
    status = db.Column(db.Integer, default=1)
    create_time = db.Column(db.DateTime, default=datetime.now)
    update_time = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)
    
    orders = db.relationship('Order', backref='user', lazy='dynamic')
    cart_items = db.relationship('CartItem', backref='user', lazy='dynamic')
    integral_logs = db.relationship('IntegralLog', backref='user', lazy='dynamic')
    user_coupons = db.relationship('UserCoupon', backref='user', lazy='dynamic')

class MemberLevel(db.Model):
    __tablename__ = 'member_level'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False)
    level = db.Column(db.Integer, unique=True, nullable=False)
    min_integral = db.Column(db.Integer, default=0)
    max_integral = db.Column(db.Integer, default=0)
    icon = db.Column(db.String(255), default='')
    color = db.Column(db.String(20), default='#333333')
    discount = db.Column(db.Float, default=1.0)
    free_shipping = db.Column(db.Boolean, default=False)
    free_shipping_amount = db.Column(db.Float, default=0.0)
    extra_integral = db.Column(db.Integer, default=0)
    birthday_coupon = db.Column(db.Boolean, default=False)
    privileges = db.Column(db.Text, default='')
    sort = db.Column(db.Integer, default=0)
    status = db.Column(db.Integer, default=1)
    create_time = db.Column(db.DateTime, default=datetime.now)

class MemberInfo(db.Model):
    __tablename__ = 'member_info'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), unique=True, nullable=False, index=True)
    level_id = db.Column(db.Integer, db.ForeignKey('member_level.id'))
    level_name = db.Column(db.String(50), default='普通会员')
    level = db.Column(db.Integer, default=0)
    integral = db.Column(db.Integer, default=0)
    total_integral = db.Column(db.Integer, default=0)
    next_level_integral = db.Column(db.Integer, default=0)
    next_level_name = db.Column(db.String(50), default='')
    progress = db.Column(db.Float, default=0.0)
    join_time = db.Column(db.DateTime, default=datetime.now)
    last_consume_time = db.Column(db.DateTime)
    consume_count = db.Column(db.Integer, default=0)
    consume_amount = db.Column(db.Float, default=0.0)
    create_time = db.Column(db.DateTime, default=datetime.now)
    update_time = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)

class IntegralLog(db.Model):
    __tablename__ = 'integral_log'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False, index=True)
    type = db.Column(db.String(20), nullable=False)
    amount = db.Column(db.Integer, nullable=False)
    balance = db.Column(db.Integer, default=0)
    source = db.Column(db.String(50), default='')
    description = db.Column(db.String(255), default='')
    order_id = db.Column(db.Integer, db.ForeignKey('order.id'))
    create_time = db.Column(db.DateTime, default=datetime.now)
