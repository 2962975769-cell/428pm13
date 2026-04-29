from datetime import datetime
from app.models import db

class OrderAddress(db.Model):
    __tablename__ = 'order_address'
    
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey('order.id'), unique=True, nullable=False)
    name = db.Column(db.String(50), nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    province = db.Column(db.String(50), default='')
    city = db.Column(db.String(50), default='')
    district = db.Column(db.String(50), default='')
    detail = db.Column(db.String(255), default='')
    full_address = db.Column(db.String(255), default='')
    create_time = db.Column(db.DateTime, default=datetime.now)

class Order(db.Model):
    __tablename__ = 'order'
    
    STATUS_PENDING_PAYMENT = 'pending_payment'
    STATUS_PENDING_SHIPMENT = 'pending_shipment'
    STATUS_SHIPPED = 'shipped'
    STATUS_COMPLETED = 'completed'
    STATUS_CANCELLED = 'cancelled'
    STATUS_REFUNDED = 'refunded'
    
    DELIVERY_SELF_PICKUP = 'self_pickup'
    DELIVERY_DELIVERY = 'delivery'
    
    PAY_METHOD_WECHAT = 'wechat'
    PAY_METHOD_ALIPAY = 'alipay'
    PAY_METHOD_BALANCE = 'balance'
    
    STATUS_TEXT_MAP = {
        STATUS_PENDING_PAYMENT: '待付款',
        STATUS_PENDING_SHIPMENT: '待发货',
        STATUS_SHIPPED: '已发货',
        STATUS_COMPLETED: '已完成',
        STATUS_CANCELLED: '已取消',
        STATUS_REFUNDED: '已退款'
    }
    
    id = db.Column(db.Integer, primary_key=True)
    order_no = db.Column(db.String(50), unique=True, nullable=False, index=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False, index=True)
    store_id = db.Column(db.Integer, db.ForeignKey('store.id'), default=1)
    store_name = db.Column(db.String(100), default='')
    status = db.Column(db.String(50), default=STATUS_PENDING_PAYMENT)
    delivery_type = db.Column(db.String(20), default=DELIVERY_DELIVERY)
    goods_count = db.Column(db.Integer, default=0)
    goods_total = db.Column(db.Float, default=0.0)
    delivery_fee = db.Column(db.Float, default=0.0)
    package_fee = db.Column(db.Float, default=0.0)
    discount = db.Column(db.Float, default=0.0)
    coupon_discount = db.Column(db.Float, default=0.0)
    integral_discount = db.Column(db.Float, default=0.0)
    total_amount = db.Column(db.Float, default=0.0)
    pay_amount = db.Column(db.Float, default=0.0)
    pay_method = db.Column(db.String(20), default='')
    pay_time = db.Column(db.DateTime)
    ship_time = db.Column(db.DateTime)
    receive_time = db.Column(db.DateTime)
    complete_time = db.Column(db.DateTime)
    cancel_time = db.Column(db.DateTime)
    cancel_reason = db.Column(db.String(255), default='')
    remark = db.Column(db.String(500), default='')
    courier_company = db.Column(db.String(50), default='')
    tracking_number = db.Column(db.String(50), default='')
    create_time = db.Column(db.DateTime, default=datetime.now)
    update_time = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)
    
    items = db.relationship('OrderItem', backref='order', lazy='dynamic')
    address = db.relationship('OrderAddress', backref='order', uselist=False, lazy='joined')
    tracking = db.relationship('OrderTracking', backref='order', lazy='dynamic')
    integral_logs = db.relationship('IntegralLog', backref='order', lazy='dynamic')
    
    @property
    def status_text(self):
        return self.STATUS_TEXT_MAP.get(self.status, '未知状态')
    
    @property
    def can_cancel(self):
        return self.status == self.STATUS_PENDING_PAYMENT
    
    @property
    def can_pay(self):
        return self.status == self.STATUS_PENDING_PAYMENT
    
    @property
    def can_receive(self):
        return self.status == self.STATUS_SHIPPED
    
    @property
    def can_review(self):
        return self.status == self.STATUS_COMPLETED
    
    @property
    def can_aftersale(self):
        return self.status in [self.STATUS_COMPLETED, self.STATUS_SHIPPED]

class OrderItem(db.Model):
    __tablename__ = 'order_item'
    
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey('order.id'), nullable=False, index=True)
    goods_id = db.Column(db.Integer, db.ForeignKey('goods.id'), nullable=False)
    goods_name = db.Column(db.String(100), default='')
    goods_image = db.Column(db.String(255), default='')
    sku_id = db.Column(db.Integer, db.ForeignKey('goods_sku.id'))
    sku_name = db.Column(db.String(100), default='')
    sku_specs = db.Column(db.String(255), default='')
    price = db.Column(db.Float, default=0.0)
    original_price = db.Column(db.Float, default=0.0)
    quantity = db.Column(db.Integer, default=1)
    total_price = db.Column(db.Float, default=0.0)
    allergens = db.Column(db.Text, default='')
    is_reviewed = db.Column(db.Boolean, default=False)
    review_time = db.Column(db.DateTime)
    create_time = db.Column(db.DateTime, default=datetime.now)

class OrderTracking(db.Model):
    __tablename__ = 'order_tracking'
    
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey('order.id'), nullable=False, index=True)
    status = db.Column(db.String(50), nullable=False)
    status_text = db.Column(db.String(50), default='')
    description = db.Column(db.String(255), default='')
    operator = db.Column(db.String(50), default='')
    create_time = db.Column(db.DateTime, default=datetime.now)
