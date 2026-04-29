from datetime import datetime, timedelta
from app.models import db

class Activity(db.Model):
    __tablename__ = 'activity'
    
    TYPE_SECKILL = 'seckill'
    TYPE_GROUP = 'group'
    TYPE_DISCOUNT = 'discount'
    TYPE_FLASH_SALE = 'flash_sale'
    
    TYPE_TEXT_MAP = {
        TYPE_SECKILL: '秒杀',
        TYPE_GROUP: '拼团',
        TYPE_DISCOUNT: '折扣',
        TYPE_FLASH_SALE: '限时购'
    }
    
    STATUS_PENDING = 'pending'
    STATUS_ACTIVE = 'active'
    STATUS_ENDED = 'ended'
    
    STATUS_TEXT_MAP = {
        STATUS_PENDING: '未开始',
        STATUS_ACTIVE: '进行中',
        STATUS_ENDED: '已结束'
    }
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    type = db.Column(db.String(20), nullable=False)
    goods_id = db.Column(db.Integer, db.ForeignKey('goods.id'))
    goods_name = db.Column(db.String(100), default='')
    goods_image = db.Column(db.String(255), default='')
    sku_id = db.Column(db.Integer, db.ForeignKey('goods_sku.id'))
    sku_name = db.Column(db.String(100), default='')
    original_price = db.Column(db.Float, default=0.0)
    activity_price = db.Column(db.Float, default=0.0)
    discount = db.Column(db.Float, default=1.0)
    min_amount = db.Column(db.Float, default=0.0)
    max_amount = db.Column(db.Float, default=0.0)
    total_stock = db.Column(db.Integer, default=0)
    sell_stock = db.Column(db.Integer, default=0)
    remain_stock = db.Column(db.Integer, default=0)
    limit_quantity = db.Column(db.Integer, default=0)
    per_limit = db.Column(db.Integer, default=1)
    group_count = db.Column(db.Integer, default=3)
    valid_hours = db.Column(db.Integer, default=24)
    scope = db.Column(db.String(20), default='all')
    scope_ids = db.Column(db.Text, default='')
    start_time = db.Column(db.DateTime)
    end_time = db.Column(db.DateTime)
    status = db.Column(db.String(20), default=STATUS_PENDING)
    description = db.Column(db.Text, default='')
    image = db.Column(db.String(255), default='')
    sort = db.Column(db.Integer, default=0)
    is_hot = db.Column(db.Boolean, default=False)
    is_recommend = db.Column(db.Boolean, default=False)
    create_time = db.Column(db.DateTime, default=datetime.now)
    update_time = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)
    
    @property
    def type_text(self):
        return self.TYPE_TEXT_MAP.get(self.type, '未知类型')
    
    @property
    def status_text(self):
        return self.STATUS_TEXT_MAP.get(self.status, '未知状态')
    
    @property
    def is_start(self):
        if self.status == self.STATUS_ACTIVE:
            return True
        now = datetime.now()
        return self.start_time and self.start_time <= now
    
    @property
    def is_end(self):
        if self.status == self.STATUS_ENDED:
            return True
        now = datetime.now()
        return self.end_time and self.end_time <= now
    
    @property
    def countdown(self):
        now = datetime.now()
        if not self.end_time:
            return 0
        if now >= self.end_time:
            return 0
        return int((self.end_time - now).total_seconds())

class GroupItem(db.Model):
    __tablename__ = 'group_item'
    
    STATUS_PENDING = 'pending'
    STATUS_PROGRESSING = 'progressing'
    STATUS_SUCCESS = 'success'
    STATUS_FAILED = 'failed'
    
    STATUS_TEXT_MAP = {
        STATUS_PENDING: '待支付',
        STATUS_PROGRESSING: '进行中',
        STATUS_SUCCESS: '拼团成功',
        STATUS_FAILED: '拼团失败'
    }
    
    id = db.Column(db.Integer, primary_key=True)
    activity_id = db.Column(db.Integer, db.ForeignKey('activity.id'), nullable=False, index=True)
    group_no = db.Column(db.String(50), unique=True, nullable=False, index=True)
    leader_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    leader_name = db.Column(db.String(50), default='')
    leader_avatar = db.Column(db.String(255), default='')
    current_count = db.Column(db.Integer, default=1)
    need_count = db.Column(db.Integer, default=3)
    expire_time = db.Column(db.DateTime)
    status = db.Column(db.String(20), default=STATUS_PENDING)
    create_time = db.Column(db.DateTime, default=datetime.now)
    update_time = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)
    
    members = db.relationship('GroupMember', backref='group', lazy='dynamic')
    
    @property
    def status_text(self):
        return self.STATUS_TEXT_MAP.get(self.status, '未知状态')

class GroupMember(db.Model):
    __tablename__ = 'group_member'
    
    id = db.Column(db.Integer, primary_key=True)
    group_id = db.Column(db.Integer, db.ForeignKey('group_item.id'), nullable=False, index=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False, index=True)
    user_name = db.Column(db.String(50), default='')
    user_avatar = db.Column(db.String(255), default='')
    is_leader = db.Column(db.Boolean, default=False)
    order_id = db.Column(db.Integer, db.ForeignKey('order.id'))
    join_time = db.Column(db.DateTime, default=datetime.now)
