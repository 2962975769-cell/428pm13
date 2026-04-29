from datetime import datetime
from app.models import db

class GoodsCategory(db.Model):
    __tablename__ = 'goods_category'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False)
    icon = db.Column(db.String(255), default='')
    parent_id = db.Column(db.Integer, db.ForeignKey('goods_category.id'), default=0)
    level = db.Column(db.Integer, default=1)
    sort = db.Column(db.Integer, default=0)
    status = db.Column(db.Integer, default=1)
    create_time = db.Column(db.DateTime, default=datetime.now)
    update_time = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)
    
    children = db.relationship('GoodsCategory', backref=db.backref('parent', remote_side=[id]), lazy='dynamic')
    goods = db.relationship('Goods', backref='category', lazy='dynamic')

class Goods(db.Model):
    __tablename__ = 'goods'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    image = db.Column(db.String(255), default='')
    images = db.Column(db.Text, default='')
    price = db.Column(db.Float, nullable=False, default=0.0)
    original_price = db.Column(db.Float, default=0.0)
    stock = db.Column(db.Integer, default=0)
    sales = db.Column(db.Integer, default=0)
    unit = db.Column(db.String(20), default='件')
    category_id = db.Column(db.Integer, db.ForeignKey('goods_category.id'))
    category_name = db.Column(db.String(50), default='')
    brand_id = db.Column(db.Integer, default=0)
    brand_name = db.Column(db.String(50), default='')
    description = db.Column(db.Text, default='')
    details = db.Column(db.Text, default='')
    is_new = db.Column(db.Boolean, default=False)
    is_hot = db.Column(db.Boolean, default=False)
    is_recommend = db.Column(db.Boolean, default=False)
    allergens = db.Column(db.Text, default='')
    expire_date = db.Column(db.DateTime)
    is_expiring_soon = db.Column(db.Boolean, default=False)
    barcode = db.Column(db.String(50), default='')
    status = db.Column(db.Integer, default=1)
    sort = db.Column(db.Integer, default=0)
    create_time = db.Column(db.DateTime, default=datetime.now)
    update_time = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)
    
    specs = db.relationship('GoodsSpec', backref='goods', lazy='dynamic')
    skus = db.relationship('GoodsSku', backref='goods', lazy='dynamic')
    cart_items = db.relationship('CartItem', backref='goods', lazy='dynamic')
    order_items = db.relationship('OrderItem', backref='goods', lazy='dynamic')

class GoodsSpec(db.Model):
    __tablename__ = 'goods_spec'
    
    id = db.Column(db.Integer, primary_key=True)
    goods_id = db.Column(db.Integer, db.ForeignKey('goods.id'), nullable=False, index=True)
    name = db.Column(db.String(50), nullable=False)
    values = db.Column(db.Text, default='')
    sort = db.Column(db.Integer, default=0)
    create_time = db.Column(db.DateTime, default=datetime.now)

class GoodsSku(db.Model):
    __tablename__ = 'goods_sku'
    
    id = db.Column(db.Integer, primary_key=True)
    goods_id = db.Column(db.Integer, db.ForeignKey('goods.id'), nullable=False, index=True)
    name = db.Column(db.String(100), default='')
    specs = db.Column(db.String(255), default='')
    price = db.Column(db.Float, nullable=False, default=0.0)
    original_price = db.Column(db.Float, default=0.0)
    stock = db.Column(db.Integer, default=0)
    image = db.Column(db.String(255), default='')
    barcode = db.Column(db.String(50), default='')
    status = db.Column(db.Integer, default=1)
    create_time = db.Column(db.DateTime, default=datetime.now)
    update_time = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)
