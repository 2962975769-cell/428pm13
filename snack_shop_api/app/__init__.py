from flask import Flask, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from flask_migrate import Migrate
from datetime import datetime

from app.config import Config
from app.models import db
from app.routes import register_blueprints

migrate = Migrate()

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    CORS(app)
    
    db.init_app(app)
    migrate.init_app(app, db)
    
    jwt = JWTManager(app)
    
    @jwt.unauthorized_loader
    def unauthorized_callback(error):
        return jsonify({
            'code': 401,
            'message': '请先登录'
        }), 401
    
    @jwt.expired_token_loader
    def expired_token_callback(jwt_header, jwt_payload):
        return jsonify({
            'code': 401,
            'message': '登录已过期，请重新登录'
        }), 401
    
    @jwt.invalid_token_loader
    def invalid_token_callback(error):
        return jsonify({
            'code': 401,
            'message': '无效的token'
        }), 401
    
    register_blueprints(app)
    
    @app.route('/api/health', methods=['GET'])
    def health_check():
        return jsonify({
            'code': 200,
            'message': 'OK',
            'timestamp': datetime.now().isoformat()
        })
    
    @app.errorhandler(404)
    def not_found_error(error):
        return jsonify({
            'code': 404,
            'message': '资源不存在'
        }), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()
        return jsonify({
            'code': 500,
            'message': '服务器内部错误'
        }), 500
    
    return app

app = create_app()

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
