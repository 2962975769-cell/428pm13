from app import create_app, init_database

app = create_app()

if __name__ == '__main__':
    init_database(app)
    print('=' * 50)
    print('零食店小程序后端服务启动中...')
    print('=' * 50)
    print('服务地址: http://localhost:5000')
    print('API文档: http://localhost:5000/api/health')
    print('=' * 50)
    app.run(debug=True, host='0.0.0.0', port=5000)
