from app.routes.auth import auth_bp
from app.routes.user import user_bp
from app.routes.goods import goods_bp
from app.routes.cart import cart_bp
from app.routes.order import order_bp
from app.routes.member import member_bp
from app.routes.coupon import coupon_bp
from app.routes.activity import activity_bp
from app.routes.merchant import merchant_bp

def register_blueprints(app):
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(user_bp, url_prefix='/api/user')
    app.register_blueprint(goods_bp, url_prefix='/api/goods')
    app.register_blueprint(cart_bp, url_prefix='/api/cart')
    app.register_blueprint(order_bp, url_prefix='/api/order')
    app.register_blueprint(member_bp, url_prefix='/api/member')
    app.register_blueprint(coupon_bp, url_prefix='/api/coupon')
    app.register_blueprint(activity_bp, url_prefix='/api/activity')
    app.register_blueprint(merchant_bp, url_prefix='/api/merchant')
