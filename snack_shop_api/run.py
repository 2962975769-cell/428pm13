from app import create_app
from app.models import db

app = create_app()

def print_startup_info():
    print('=' * 60)
    print('零食店小程序后端服务')
    print('=' * 60)
    print('服务地址: http://localhost:5000')
    print('健康检查: http://localhost:5000/api/health')
    print('-' * 60)
    print('可用命令:')
    print('  flask init-db              # 初始化数据库和种子数据')
    print('  flask init-db --force     # 强制重新初始化（清除数据）')
    print('  flask seed-db             # 加载种子数据')
    print('  flask create-merchant     # 创建商家账户')
    print('  flask list-users          # 列出所有用户')
    print('  flask list-merchants      # 列出所有商家')
    print('  flask db migrate          # 创建迁移文件')
    print('  flask db upgrade          # 应用迁移')
    print('=' * 60)

if __name__ == '__main__':
    print_startup_info()
    app.run(debug=True, host='0.0.0.0', port=5000)
