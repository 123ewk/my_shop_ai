# Active: 1769840967100@@127.0.0.1@3306@flask_shop
from flask_shop_1 import create_app
from flask_migrate import Migrate
from flask_shop_1 import db
from flask_cors import CORS
import traceback
import atexit



app = create_app('development')

@app.errorhandler(Exception)
def handle_exception(e):
    print(f"服务器错误: {str(e)}")
    print(f"错误堆栈: {traceback.format_exc()}")
    return {'msg': f'服务器内部错误: {str(e)}', 'status': 500}, 500

# 完善 CORS 配置，明确允许的来源和方法
CORS(
    app,
    resources={
        r"/*": {
            "origins": ["http://localhost:8080", "http://127.0.0.1:8080"],
            "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
            "allow_headers": ["Content-Type", "Authorization", "token"],
            "supports_credentials": True  #支持携带 Cookie 或其它的认证信息。
        }
    }
)

#创建Flask-Migrate数据库迁移实例
Migrate(app, db)

# 初始化定时任务调度器
from flask_shop_1.scheduler import init_scheduler, shutdown_scheduler
init_scheduler(app)

# 注册退出处理函数
atexit.register(shutdown_scheduler)


if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000, debug=True)