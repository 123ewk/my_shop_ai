from flask import Flask, send_from_directory
from flask_sqlalchemy import SQLAlchemy
from Config import config_map


#创建SQLAlchemy数据库实例
db = SQLAlchemy()

def create_app(config_name):
    #创建一个Flask应用实例，配置静态文件路径
    import os
    base_dir = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))
    static_folder = os.path.join(base_dir, 'static')
    
    app = Flask(__name__, static_folder=static_folder, static_url_path='/static')
    # 从配置映射中获取配置类
    config_class = config_map.get(config_name.lower())#转小写
    if config_class is None:
        raise ValueError(f"Invalid config_name: {config_name}")
    #根据config_name来配置Flask应用
    app.config.from_object(config_class)
    #高版本(2.3.0以上)flask,解决中文乱码问题
    app.json.ensure_ascii = False
    #初始化db
    db.init_app(app)
    
    # 添加静态文件路由，确保图片能被正确访问
    @app.route('/static/images/goods/<filename>')
    def serve_goods_image(filename):
        """提供商品图片访问"""
        upload_folder = app.config.get('UPLOAD_FOLDER')
        if upload_folder and os.path.exists(os.path.join(upload_folder, filename)):
            return send_from_directory(upload_folder, filename)
        return send_from_directory(os.path.join(static_folder, 'images', 'goods'), filename)

    #获取蓝图对象
    from .user import user_bp
    #注册蓝图
    app.register_blueprint(user_bp)

    #获取蓝图对象
    from .menu import menu_bp
    #注册蓝图
    app.register_blueprint(menu_bp)

    #获取蓝图对象
    from .team_Invite import trea_invite_bp
    #注册蓝图
    app.register_blueprint(trea_invite_bp)

    #获取蓝图对象
    from .goods import goods_classify_bp
    #注册蓝图
    app.register_blueprint(goods_classify_bp)
    
    #获取蓝图对象
    from .goods import attribute_bp
    #注册蓝图
    app.register_blueprint(attribute_bp)
    
    #获取蓝图对象
    from .goods import goods_bp
    #注册蓝图
    app.register_blueprint(goods_bp)

    
    #获取蓝图对象
    from .orders import order_bp
    #注册蓝图
    app.register_blueprint(order_bp)
    
    #获取蓝图对象
    from .analysis import analysis_bp
    #注册蓝图
    app.register_blueprint(analysis_bp)

    #获取蓝图对象
    from .agent_chat import agent_chat_bp
    #注册蓝图
    app.register_blueprint(agent_chat_bp)

    #返回Flask应用实例
    return app