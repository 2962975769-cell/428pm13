from datetime import datetime
from app.models import db

class Store(db.Model):
    __tablename__ = 'store'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    logo = db.Column(db.String(255), default='')
    description = db.Column(db.Text, default='')
    phone = db.Column(db.String(20), default='')
    province = db.Column(db.String(50), default='')
    city = db.Column(db.String(50), default='')
    district = db.Column(db.String(50), default='')
    address = db.Column(db.String(255), default='')
    full_address = db.Column(db.String(255), default='')
    latitude = db.Column(db.Float, default=0.0)
    longitude = db.Column(db.Float, default=0.0)
    business_hours = db.Column(db.Text, default='')
    delivery_range = db.Column(db.Float, default=5.0)
    delivery_fee = db.Column(db.Float, default=5.0)
    free_delivery_amount = db.Column(db.Float, default=50.0)
    self_pickup = db.Column(db.Boolean, default=True)
    delivery = db.Column(db.Boolean, default=True)
    status = db.Column(db.Integer, default=1)
    create_time = db.Column(db.DateTime, default=datetime.now)
    update_time = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)
    
    merchants = db.relationship('Merchant', backref='store', lazy='dynamic')
    orders = db.relationship('Order', backref='store', lazy='dynamic')

class Merchant(db.Model):
    __tablename__ = 'merchant'
    
    ROLE_OWNER = 'owner'
    ROLE_MANAGER = 'manager'
    ROLE_STAFF = 'staff'
    
    ROLE_TEXT_MAP = {
        ROLE_OWNER: '店主',
        ROLE_MANAGER: '经理',
        ROLE_STAFF: '员工'
    }
    
    STATUS_ACTIVE = 'active'
    STATUS_INACTIVE = 'inactive'
    
    STATUS_TEXT_MAP = {
        STATUS_ACTIVE: '正常',
        STATUS_INACTIVE: '禁用'
    }
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), unique=True, nullable=False, index=True)
    store_id = db.Column(db.Integer, db.ForeignKey('store.id'))
    store_name = db.Column(db.String(100), default='')
    store_logo = db.Column(db.String(255), default='')
    role = db.Column(db.String(20), default=ROLE_STAFF)
    permissions = db.Column(db.Text, default='')
    status = db.Column(db.String(20), default=STATUS_ACTIVE)
    create_time = db.Column(db.DateTime, default=datetime.now)
    update_time = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)
    
    @property
    def role_text(self):
        return self.ROLE_TEXT_MAP.get(self.role, '未知角色')
    
    @property
    def status_text(self):
        return self.STATUS_TEXT_MAP.get(self.status, '未知状态')
    
    @property
    def permission_list(self):
        if not self.permissions:
            return []
        import json
        try:
            return json.loads(self.permissions)
        except:
            return []
