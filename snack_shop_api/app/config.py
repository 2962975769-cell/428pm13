import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'snack-shop-secret-key-2024'
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'sqlite:///' + os.path.join(os.path.dirname(__file__), 'snack_shop.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY') or 'jwt-secret-key-2024'
    JWT_ACCESS_TOKEN_EXPIRES = 86400
    
    UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), 'uploads')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024
    
    INTEGRAL_RATE = 100
    SIGN_IN_INTEGRAL = 10
    DELIVERY_FEE = 5.0
    FREE_DELIVERY_AMOUNT = 50.0
