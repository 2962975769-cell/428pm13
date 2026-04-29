from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

from app.models.user import User, MemberLevel, MemberInfo, IntegralLog
from app.models.goods import GoodsCategory, Goods, GoodsSpec, GoodsSku
from app.models.cart import CartItem
from app.models.order import Order, OrderItem, OrderTracking, OrderAddress
from app.models.coupon import Coupon, UserCoupon
from app.models.activity import Activity, GroupActivity, GroupItem, GroupMember
from app.models.merchant import Merchant, Store
