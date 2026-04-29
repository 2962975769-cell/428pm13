from datetime import datetime
from app.models import db

class CartItem(db.Model):
    __tablename__ = 'cart_item'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False, index=True)
    goods_id = db.Column(db.Integer, db.ForeignKey('goods.id'), nullable=False)
    goods_name = db.Column(db.String(100), default='')
    goods_image = db.Column(db.String(255), default='')
    sku_id = db.Column(db.Integer, db.ForeignKey('goods_sku.id'))
    sku_name = db.Column(db.String(100), default='')
    sku_specs = db.Column(db.String(255), default='')
    price = db.Column(db.Float, default=0.0)
    original_price = db.Column(db.Float, default=0.0)
    quantity = db.Column(db.Integer, default=1)
    stock = db.Column(db.Integer, default=0)
    selected = db.Column(db.Boolean, default=True)
    allergens = db.Column(db.Text, default='')
    is_expiring_soon = db.Column(db.Boolean, default=False)
    create_time = db.Column(db.DateTime, default=datetime.now)
    update_time = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)
