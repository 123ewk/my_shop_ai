'''
token 工具模块
1.加密的数据
    userid, level
2.加密的算法
    pip install pyjwt
3.加密的密钥
    SECRET_KEY
'''

import jwt
#导入 Flask 提供的 current_app 代理对象
#这个对象代表当前正在运行的 Flask 应用实例
from flask import current_app
from datetime import datetime, timedelta
from functools import wraps
from flask import request, g


def get_user_level_from_db(user_id):
    '''
    从数据库获取用户最新的权限等级
    功能:根据用户id查询数据库获取最新的level值
    返回:用户最新的level值,如果用户不存在返回None
    '''
    try:
        from flask_shop_1 import models
        user = models.User.query.get(user_id)
        if user:
            return user.level
        return None
    except Exception as e:
        return None

def generate_token(userid, level):
    '''
    生成token
    功能:根据用户id和权限等级生成token
    '''
    expires = datetime.now() + timedelta(hours=current_app.config['TOKEN_EXPIRES_HOURS'])
    token = jwt.encode({'userid': userid, 'level': level, 'exp': expires}, current_app.config['SECRET_KEY'], algorithm='HS256')
    if isinstance(token, bytes):
        token = token.decode('utf-8')
    return token

def verify_token(token):
    '''
    验证token是否有效
    功能:验证token是否有效,有效则返回解密后的payload,无效则返回None
    '''
    try:
        payload = jwt.decode(token, current_app.config['SECRET_KEY'], algorithms=['HS256'])
        return payload
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None
    except Exception as e:
        return None

def get_current_user():
    '''
    获取当前用户信息
    功能:从请求头中获取token,验证token是否有效,有效则返回用户信息,无效则返回None
    '''
    token = request.headers.get('token')
    if not token:
        return None
    payload = verify_token(token)
    if not payload:
        return None
    return payload

def login_required(f):
    '''
    登录权限装饰器
    功能:验证token是否有效,有效则将用户信息存储在g.current_user中,无效则返回未登录或登录过期错误
    注意:权限等级从数据库实时获取,确保权限变更后立即生效
    '''
    @wraps(f)
    def decorated_function(*args, **kwargs):
        token = request.headers.get('token')
        if not token:
            return {'msg': '未登录', 'status': 401}, 401
        payload = verify_token(token)
        if not payload:
            return {'msg': '登录过期', 'status': 401}, 401
        user_id = payload.get('userid')
        db_level = get_user_level_from_db(user_id)
        if db_level is not None:
            payload['level'] = db_level
        g.current_user = payload
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    '''
    管理员权限装饰器
    功能:仅允许level为0的用户访问,其他用户返回权限不足错误
    注意:权限等级从数据库实时获取,确保权限变更后立即生效
    '''
    @wraps(f)
    def decorated_function(*args, **kwargs):
        token = request.headers.get('token')
        if not token:
            return {'msg': '未登录', 'status': 401}, 401
        payload = verify_token(token)
        if not payload:
            return {'msg': '登录过期', 'status': 401}, 401
        user_id = payload.get('userid')
        level = get_user_level_from_db(user_id)
        if level is None:
            return {'msg': '用户不存在', 'status': 401}, 401
        if level != 0:
            return {'msg': '权限不足，禁止执行该操作', 'status': 403}, 403
        payload['level'] = level
        g.current_user = payload
        return f(*args, **kwargs)
    return decorated_function

def readonly_allowed(f):
    '''
    只读权限装饰器
    功能:允许level为0或1的用户访问,其他用户返回权限不足错误
    注意:权限等级从数据库实时获取,确保权限变更后立即生效
    '''
    @wraps(f)
    def decorated_function(*args, **kwargs):
        token = request.headers.get('token')
        if not token:
            return {'msg': '未登录', 'status': 401}, 401
        payload = verify_token(token)
        if not payload:
            return {'msg': '登录过期', 'status': 401}, 401
        user_id = payload.get('userid')
        level = get_user_level_from_db(user_id)
        if level is None:
            return {'msg': '用户不存在', 'status': 401}, 401
        if level not in [0, 1]:
            return {'msg': '权限不足，禁止执行该操作', 'status': 403}, 403
        payload['level'] = level
        g.current_user = payload
        return f(*args, **kwargs)
    return decorated_function
