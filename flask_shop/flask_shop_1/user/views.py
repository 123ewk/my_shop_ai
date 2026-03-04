from email.policy import default
from flask_shop_1.user import user_bp, user_api
from flask import request, g
from flask_shop_1 import db,models
import re
from datetime import datetime, timedelta
from flask_shop_1.utils.token import generate_token, verify_token, login_required, admin_required, readonly_allowed
from flask_restful import Resource, reqparse

@user_bp.route('/')
def index():
    return 'Hello User Index'

@user_bp.route('/login/', methods=['POST'])
def login():
    """
    用户登录接口
    
    功能:验证用户名和密码,登录成功后返回token
    输入:JSON格式,包含username和password字段
    输出:JSON格式,包含msg、status和token(成功时)
    """
    request_data = request.get_json()
    if not request_data:
        return {'msg': '请求数据格式错误', 'status': 400}
    
    username = request_data.get('username')
    password = request_data.get('password')
    
    if not username or not password:
        return {'msg': '用户名和密码不能为空', 'status': 400}
    
    if len(username.strip()) == 0 or len(password.strip()) == 0:
        return {'msg': '用户名和密码不能为空白字符', 'status': 400}
    
    if "'" in username or '"' in username:
        return {'msg': '用户名包含非法字符，请联系管理员', 'status': 400}
    
    user = models.User.query.filter_by(username=username).first()
    if not user:
        return {'msg': '用户名或密码错误', 'status': 400}
    
    if not user.check_password(password):
        return {'msg': '用户名或密码错误', 'status': 400}
    
    token = generate_token(user.id, user.level)
    return {'msg': '登录成功', 'status': 200, 'token': token, 'level': user.level, 'user': user.to_dict()}



class Users(Resource):
    method_decorators = {
        'get': [readonly_allowed],
        'put': [admin_required],
        'delete': [admin_required],
        'post': [admin_required]
    }

    def get(self, id):
        """
        获取用户信息接口
        
        功能:根据用户ID获取用户信息
        输入:URL路径参数id(用户id)
        输出:JSON格式,包含用户信息或错误提示
        """
        if not isinstance(id, int) or id <= 0:
            return {'msg': '用户id必须为正整数', 'status': 400}
        
        user = models.User.query.get(id)
        if user:
            return {'msg': '获取用户信息成功', 'status': 200, 'data': user.to_dict()}
        else:
            return {'msg': '用户不存在', 'status': 400}

    def put(self, id):
        """
        更新用户信息接口
        
        功能:根据用户ID更新用户信息,校验昵称、手机号、邮箱
        权限:超级管理员(level=0)可以编辑同团队成员的信息
        输入:JSON格式,包含id、nick_name、phone、email字段
        输出:JSON格式,包含msg、status字段(成功时)
        """
        try:
            current_user_id = g.current_user.get('userid')
            current_user = models.User.query.get(current_user_id)
            
            user = models.User.query.get(id)
            if not user:
                return {'msg': '用户不存在', 'status': 400}
            
            if current_user.level == 0:
                if current_user.team_id and user.team_id != current_user.team_id:
                    return {'msg': '只能编辑同团队成员的信息', 'status': 403}
            else:
                return {'msg': '权限不足，禁止执行该操作', 'status': 403}
            
            #reqparse.RequestParser()核心功能是接收并校验用户信息参数
            parser = reqparse.RequestParser()
            parser.add_argument('nick_name', type=str, default='', location=['json', 'args'])
            parser.add_argument('phone', type=str, default='', location=['json', 'args'])
            parser.add_argument('email', type=str, default='', location=['json', 'args'])
            parser.add_argument('level', type=int, default=None, location=['json', 'args'])
            parser.add_argument('team_id', type=int, default=None, location=['json', 'args'])
            args = parser.parse_args()
            if args['nick_name'].strip() != '':
                user.nick_name = args['nick_name']
            if args['phone'].strip() != '':
                user.phone = args['phone']
            if args['email'].strip() != '':
                user.email = args['email']
            if args['level'] is not None:
                if user.id == current_user_id:
                    return {'msg': '不能修改自己的权限', 'status': 400}
                if args['level'] == 0:
                    if user.team_id:
                        existing_admin_count = models.User.query.filter(
                            models.User.team_id == user.team_id,
                            models.User.level == 0,
                            models.User.id != user.id
                        ).count()
                        if existing_admin_count >= 3:
                            return {'msg': '该团队超级管理员已达上限，每个团队最多只能有3个超级管理员', 'status': 400}
                user.level = args['level']
            if args['team_id'] is not None:
                if args['team_id'] == 0:
                    user.team_id = None
                else:
                    team = models.Team.query.get(args['team_id'])
                    if not team:
                        return {'msg': '团队不存在', 'status': 400}
                    user.team_id = args['team_id']
            db.session.commit()
            return {'msg':'更新用户信息成功', 'status':200 , 'data':user.to_dict()}
        except Exception as e:
            return {'msg':'更新用户信息失败', 'status':500, 'error':str(e)}


    def delete(self, id):
        """
        删除用户接口
        
        功能:根据用户ID删除用户
        权限:超级管理员(level=0)可以删除同团队成员
        输入:URL路径参数,包含uid字段
        输出:JSON格式,包含msg、status字段(成功时)
        """
        try:
            current_user_id = g.current_user.get('userid')
            current_user = models.User.query.get(current_user_id)
            
            user = models.User.query.get(id)
            if user:
                if current_user.level == 0:
                    if current_user.team_id and user.team_id != current_user.team_id:
                        return {'msg': '只能删除同团队成员', 'status': 403}
                else:
                    return {'msg': '权限不足，禁止执行该操作', 'status': 403}
                
                if user.id == current_user_id:
                    return {'msg': '不能删除自己', 'status': 400}
                
                db.session.delete(user)
                db.session.commit()
            return {'msg':'删除成功', 'status':200}
        except Exception as e:
            return {'msg':'删除失败', 'status':500, 'error':str(e)}

    def post(self, id=None):
        """
        注册用户接口
        
        功能:创建新用户
        权限:超级管理员(level=0)可以添加用户,新用户默认属于同一团队
        输入:JSON格式,包含username、password、confirm_password、nick_name、phone、email、team_id、level字段
        输出:JSON格式,包含msg、status字段
        """
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')
        confirm_password = data.get('confirm_password')
        nick_name = data.get('nick_name')
        phone = data.get('phone')
        email = data.get('email')
        team_id = data.get('team_id')
        level = data.get('level', 1)
        
        error_msg = self._validate_required(username, password, confirm_password)
        if error_msg:
            return {'msg': error_msg, 'status': 400}
        
        error_msg = self._validate_username(username)
        if error_msg:
            return {'msg': error_msg, 'status': 400}
        
        error_msg = self._validate_password(password, confirm_password)
        if error_msg:
            return {'msg': error_msg, 'status': 400}
        
        error_msg = self._validate_phone(phone)
        if error_msg:
            return {'msg': error_msg, 'status': 400}
        
        error_msg = self._validate_email(email)
        if error_msg:
            return {'msg': error_msg, 'status': 400}
        
        error_msg = self._check_user_exists(username)
        if error_msg:
            return {'msg': error_msg, 'status': 400}
        
        error_msg = self._check_phone_exists(phone)
        if error_msg:
            return {'msg': error_msg, 'status': 400}
        
        error_msg = self._check_email_exists(email)
        if error_msg:
            return {'msg': error_msg, 'status': 400}
        
        current_user_id = g.current_user.get('userid')
        current_user = models.User.query.get(current_user_id)
        
        if current_user and current_user.team_id:
            if team_id is None:
                team_id = current_user.team_id
            elif team_id != current_user.team_id:
                return {'msg': '只能添加用户到自己的团队', 'status': 403}
        
        if team_id:
            team = models.Team.query.get(team_id)
            if not team:
                return {'msg': '团队不存在', 'status': 400}
            if level == 0:
                existing_admin_count = models.User.query.filter_by(team_id=team_id, level=0).count()
                if existing_admin_count >= 3:
                    return {'msg': '该团队超级管理员已达上限，每个团队最多只能有3个超级管理员', 'status': 400}
        
        # 只有0和1是有效权限，其他值都视为无权限（存储为-1）
        if level not in [0, 1]:
            level = -1
        
        error_msg = self._create_user(username, password, nick_name, phone, email, team_id, level)
        if error_msg:
            return {'msg': error_msg, 'status': 400}
        
        return {'msg': '注册成功', 'status': 200}

    def _validate_required(self, username, password, confirm_password):
        if not all([username, password, confirm_password]):
            return '用户名、密码和确认密码不能为空'
        return None

    def _validate_username(self, username):
        if username is None:
            return '用户名不能为空'
        username_str = username.strip()
        if len(username_str) < 3 or len(username_str) > 20:
            return '用户名长度必须在3-20之间'
        if not re.match(r'^[a-zA-Z0-9_\u4e00-\u9fa5]+$', username_str):
            return '用户名只能包含字母、数字、下划线和中文'
        if "'" in username_str or '"' in username_str:
            return '用户名不能包含单引号或双引号'
        return None

    def _validate_password(self, password, confirm_password):
        if password is None or len(str(password)) < 6:
            return '密码长度至少6个字符'
        if password != confirm_password:
            return '两次密码不一致'
        return None

    def _validate_phone(self, phone):
        if phone is None or not str(phone).strip():
            return '手机号不能为空'
        phone_str = str(phone).strip()
        if not re.match(r'^1[3-9]\d{9}$', phone_str):
            return '手机号格式错误'
        return None

    def _validate_email(self, email):
        if email is None or not str(email).strip():
            return '邮箱不能为空'
        email_str = str(email).strip()
        if not re.match(r'^[a-zA-Z0-9_.-]+@[a-zA-Z0-9-]+(\.[a-zA-Z0-9-]+)*\.[a-zA-Z0-9]{2,6}$', email_str):
            return '邮箱格式错误'
        return None

    def _check_user_exists(self, username):
        if models.User.query.filter_by(username=username).first():
            return '用户名已存在'
        return None

    def _check_phone_exists(self, phone):
        if phone and str(phone).strip() and models.User.query.filter_by(phone=str(phone).strip()).first():
            return '手机号已被注册'
        return None

    def _check_email_exists(self, email):
        if email and str(email).strip() and models.User.query.filter_by(email=str(email).strip()).first():
            return '邮箱已被注册'
        return None

    def _create_user(self, username, password, nick_name, phone, email, team_id=None, level=1):
        try:
            phone_clean = str(phone).strip() if phone else None
            email_clean = str(email).strip() if email else None
            nick_name_clean = str(nick_name).strip() if nick_name else None
            
            user = models.User(
                username=username.strip(), 
                nick_name=nick_name_clean, 
                phone=phone_clean, 
                email=email_clean, 
                team_id=team_id, 
                level=level
            )
            user.password = password
            db.session.add(user)
            db.session.commit()
            return None
        except Exception as e:
            db.session.rollback()
            print(f"创建用户失败: {str(e)}")
            return f'注册失败: {str(e)}'

user_api.add_resource(Users, '/register/<int:id>/')



class get_user_info(Resource):
    """
    获取用户信息接口
    
    功能:根据用户id查询用户详细信息
    输入:URL路径参数id(用户id)
    输出:JSON格式,包含用户信息或错误提示
    """
    method_decorators = [readonly_allowed]
    
    def get(self, id):
        if not isinstance(id, int) or id <= 0:
            return {'msg': '用户id必须为正整数', 'status': 400}
        
        user = models.User.query.get(id)
        if user:
            return {'msg': '获取用户信息成功', 'status': 200, 'data': user.to_dict()}
        else:
            return {'msg': '用户不存在', 'status': 400}
        
user_api.add_resource(get_user_info, '/user_info/<int:id>/')

class UserList(Resource):
    """
    用户列表接口
    
    功能:获取用户列表,支持分页和搜索
    团队过滤:所有用户只能看到同团队成员(超级管理员和普通用户都按团队过滤)
    输入:URL查询参数 pnum(页码), psize(每页数量), keyword(搜索关键词)
    输出:JSON格式,包含用户列表和分页信息
    """
    method_decorators = [readonly_allowed]
    
    def get(self):
        parser = reqparse.RequestParser()
        parser.add_argument('pnum', type=int, default=1, location='args')
        parser.add_argument('psize', type=int, default=10, location='args')
        parser.add_argument('keyword', type=str, default='', location='args')
        args = parser.parse_args()
        
        pnum = args['pnum']
        psize = args['psize']
        keyword = args['keyword'].strip()
        
        current_user_id = g.current_user.get('userid')
        current_user = models.User.query.get(current_user_id)
        
        query = models.User.query
        
        if current_user:
            if current_user.team_id:
                query = query.filter(models.User.team_id == current_user.team_id)
            else:
                query = query.filter(models.User.id == current_user_id)
        
        if keyword:
            query = query.filter(
                db.or_(
                    models.User.username.like(f'%{keyword}%'),
                    models.User.phone.like(f'%{keyword}%')
                )
            )
        #分页查询
        user_list = query.order_by(models.User.id.asc()).paginate(page=pnum, per_page=psize, error_out=False)
        
        data = {
            'total': user_list.total,
            'pnum': pnum,
            'psize': psize,
            'list': [user.to_dict() for user in user_list.items]
        }
        return {'msg': '获取用户列表成功', 'status': 200, 'data': data}

user_api.add_resource(UserList, '/list/')


@user_bp.route('/test/', methods=['GET'])
@login_required
def test():
    """
    Token验证接口
    
    功能:验证token是否有效,并返回用户最新的权限信息
    用途:前端用于同步权限变更后的最新状态
    输出:JSON格式,包含验证结果和用户最新权限等级
    """
    user_id = g.current_user.get('userid')
    if not user_id:
        return {'msg': '用户信息获取失败', 'status': 400}
    
    user = models.User.query.get(user_id)
    if not user:
        return {'msg': '用户不存在', 'status': 400}
    
    return {
        'msg': '验证成功', 
        'status': 200,
        'data': {
            'level': user.level,
            'username': user.username,
            'nick_name': user.nick_name
        }
    }


class MyInfo(Resource):
    """
    个人信息管理接口
    
    功能:用户管理自己的个人信息,支持修改昵称、手机号、邮箱、密码、用户名
    权限:允许level为0或1的用户访问
    限制:密码和用户名修改后半年内不能再次修改
    """
    method_decorators = [readonly_allowed]
    
    def get(self):
        """
        获取当前登录用户的个人信息
        
        功能:根据token中的用户id获取用户详细信息
        输出:JSON格式,包含用户信息或错误提示
        """
        user_id = g.current_user.get('userid')
        if not user_id:
            return {'msg': '用户信息获取失败', 'status': 400}
        
        user = models.User.query.get(user_id)
        if not user:
            return {'msg': '用户不存在', 'status': 400}
        
        return {'msg': '获取个人信息成功', 'status': 200, 'data': user.to_dict()}
    
    def put(self):
        """
        更新当前登录用户的个人信息
        
        功能:更新用户的昵称、手机号、邮箱、密码、用户名
        限制:密码和用户名修改后半年内不能再次修改
        输入:JSON格式,包含需要更新的字段
        输出:JSON格式,包含更新结果
        """
        user_id = g.current_user.get('userid')
        if not user_id:
            return {'msg': '用户信息获取失败', 'status': 400}
        
        user = models.User.query.get(user_id)
        if not user:
            return {'msg': '用户不存在', 'status': 400}
        
        data = request.get_json()
        if not data:
            return {'msg': '请求数据格式错误', 'status': 400}
        
        now = datetime.now()
        seven_days = timedelta(days=7)
        half_year = timedelta(days=180)
        
        nick_name = data.get('nick_name', '').strip()
        phone = data.get('phone', '').strip()
        email = data.get('email', '').strip()
        avatar = data.get('avatar', '').strip()
        new_password = data.get('new_password', '').strip()
        old_password = data.get('old_password', '').strip()
        new_username = data.get('new_username', '').strip()
        
        if avatar:
            try:
                if len(avatar) > 65 * 1024:
                    return {'msg': '头像图片过大，系统会自动压缩，请刷新页面重试', 'status': 400}
                
                if not avatar.startswith('data:image/'):
                    return {'msg': '头像格式错误，请上传有效的图片文件', 'status': 400}
            except Exception as e:
                return {'msg': f'头像数据处理失败：{str(e)}', 'status': 400}
        
        if nick_name:
            user.nick_name = nick_name
        
        if avatar:
            user.avatar = avatar
        
        if phone:
            if not re.match(r'^1[3-9]\d{9}$', phone):
                return {'msg': '手机号格式错误', 'status': 400}
            existing_user = models.User.query.filter_by(phone=phone).first()
            if existing_user and existing_user.id != user_id:
                return {'msg': '手机号已被其他用户使用', 'status': 400}
            user.phone = phone
        
        if email:
            if not re.match(r'^[a-zA-Z0-9_.-]+@[a-zA-Z0-9-]+(\.[a-zA-Z0-9-]+)*\.[a-zA-Z0-9]{2,6}$', email):
                return {'msg': '邮箱格式错误', 'status': 400}
            existing_user = models.User.query.filter_by(email=email).first()
            if existing_user and existing_user.id != user_id:
                return {'msg': '邮箱已被其他用户使用', 'status': 400}
            user.email = email
        
        if new_password:
            if not old_password:
                return {'msg': '修改密码需要提供原密码', 'status': 400}
            
            if not user.check_password(old_password):
                return {'msg': '原密码错误', 'status': 400}
            
            if len(new_password) < 6:
                return {'msg': '新密码长度至少6个字符', 'status': 400}
            
            if user.password_changed_at:
                time_since_last_change = now - user.password_changed_at
                if time_since_last_change < seven_days:
                    remaining_days = (seven_days - time_since_last_change).days
                    return {'msg': f'密码修改后7天内不能再次修改，还需等待{remaining_days}天', 'status': 400}
            
            user.password = new_password
            user.password_changed_at = now
        
        if new_username:
            if len(new_username) < 3 or len(new_username) > 20:
                return {'msg': '用户名长度必须在3-20之间', 'status': 400}
            
            if not re.match(r'^[a-zA-Z0-9_\u4e00-\u9fa5]+$', new_username):
                return {'msg': '用户名只能包含字母、数字、下划线和中文', 'status': 400}
            
            if "'" in new_username or '"' in new_username:
                return {'msg': '用户名不能包含单引号或双引号', 'status': 400}
            
            existing_user = models.User.query.filter_by(username=new_username).first()
            if existing_user and existing_user.id != user_id:
                return {'msg': '用户名已被使用', 'status': 400}
            
            if user.username_changed_at:
                time_since_last_change = now - user.username_changed_at
                if time_since_last_change < half_year:
                    remaining_days = (half_year - time_since_last_change).days
                    return {'msg': f'用户名修改后半年内不能再次修改，还需等待{remaining_days}天', 'status': 400}
            
            user.username = new_username
            user.username_changed_at = now
        
        try:
            db.session.commit()
            return {'msg': '更新个人信息成功', 'status': 200, 'data': user.to_dict()}
        except Exception as e:
            db.session.rollback()
            error_msg = str(e)
            if 'avatar' in error_msg.lower() or 'text' in error_msg.lower():
                return {'msg': f'头像保存失败：图片数据过大或格式不正确，请压缩图片后重试。错误详情：{error_msg}', 'status': 500}
            return {'msg': f'更新个人信息失败：{error_msg}', 'status': 500, 'error': error_msg}

user_api.add_resource(MyInfo, '/my_info/')

class TeamList(Resource):
    """
    团队列表接口
    
    功能:获取所有团队列表
    权限:仅允许超级管理员(level=0)访问
    输出:JSON格式,包含团队列表
    """
    method_decorators = [admin_required]
    
    def get(self):
        teams = models.Team.query.all()
        return {'msg': '获取团队列表成功', 'status': 200, 'data': [team.to_dict() for team in teams]}
    
    def post(self):
        """
        创建团队接口
        
        功能:创建新团队
        输入:JSON格式,包含name、description字段
        输出:JSON格式,包含创建结果
        """
        data = request.get_json()
        name = data.get('name', '').strip()
        description = data.get('description', '').strip()
        
        if not name:
            return {'msg': '团队名称不能为空', 'status': 400}
        
        if len(name) > 64:
            return {'msg': '团队名称不能超过64个字符', 'status': 400}
        
        existing_team = models.Team.query.filter_by(name=name).first()
        if existing_team:
            return {'msg': '团队名称已存在', 'status': 400}
        
        try:
            team = models.Team(name=name, description=description)
            db.session.add(team)
            db.session.commit()
            return {'msg': '创建团队成功', 'status': 200, 'data': team.to_dict()}
        except Exception as e:
            db.session.rollback()
            return {'msg': f'创建团队失败：{str(e)}', 'status': 500}

user_api.add_resource(TeamList, '/teams/')

class TeamListForRegister(Resource):
    """
    注册页面团队列表接口
    
    功能:获取所有团队列表（公开接口，无需登录）
    用于:注册页面选择团队
    输出:JSON格式,包含团队列表
    """
    
    def get(self):
        teams = models.Team.query.all()
        return {'msg': '获取团队列表成功', 'status': 200, 'data': [team.to_dict() for team in teams]}

user_api.add_resource(TeamListForRegister, '/teams/register/')

class RegisterTeam(Resource):
    """
    注册团队接口
    
    功能:已登录用户创建新团队并成为该团队的超级管理员
    权限:允许level为0或1的用户访问
    限制:用户不能已有团队，每个用户只能创建一个团队
    输入:JSON格式,包含name、description字段
    输出:JSON格式,包含创建结果
    """
    method_decorators = [login_required]
    
    def post(self):
        user_id = g.current_user.get('userid')
        if not user_id:
            return {'msg': '用户信息获取失败', 'status': 400}
        
        user = models.User.query.get(user_id)
        if not user:
            return {'msg': '用户不存在', 'status': 400}
        
        if user.team_id:
            return {'msg': '您已属于某个团队，无法创建新团队', 'status': 400}
        
        data = request.get_json()
        name = data.get('name', '').strip()
        description = data.get('description', '').strip()
        
        if not name:
            return {'msg': '团队名称不能为空', 'status': 400}
        
        if len(name) > 64:
            return {'msg': '团队名称不能超过64个字符', 'status': 400}
        
        existing_team = models.Team.query.filter_by(name=name).first()
        if existing_team:
            return {'msg': '团队名称已存在', 'status': 400}
        
        try:
            team = models.Team(name=name, description=description)
            db.session.add(team)
            db.session.flush()
            
            user.team_id = team.id
            user.level = 0
            
            db.session.commit()
            return {
                'msg': '创建团队成功，您已成为该团队的超级管理员', 
                'status': 200, 
                'data': {
                    'team': team.to_dict(),
                    'user': user.to_dict()
                }
            }
        except Exception as e:
            db.session.rollback()
            return {'msg': f'创建团队失败：{str(e)}', 'status': 500}

user_api.add_resource(RegisterTeam, '/register_team/')

class PublicRegister(Resource):
    """
    公开注册接口
    
    功能:允许用户公开注册账号，可输入团队名称加入已有团队
    权限:无需登录
    输入:JSON格式,包含username、password、confirm_password、nick_name、phone、email、team_name字段
    输出:JSON格式,包含注册结果
    """
    
    def post(self):
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')
        confirm_password = data.get('confirm_password')
        nick_name = data.get('nick_name')
        phone = data.get('phone')
        email = data.get('email')
        team_name = data.get('team_name', '').strip()
        
        if not all([username, password, confirm_password, nick_name, phone, email]):
            return {'msg': '用户名、密码、确认密码、昵称、手机号和邮箱不能为空', 'status': 400}
        
        if len(username.strip()) < 3 or len(username.strip()) > 20:
            return {'msg': '用户名长度必须在3-20之间', 'status': 400}
        
        if not re.match(r'^[a-zA-Z0-9_\u4e00-\u9fa5]+$', username):
            return {'msg': '用户名只能包含字母、数字、下划线和中文', 'status': 400}
        
        if "'" in username or '"' in username:
            return {'msg': '用户名不能包含单引号或双引号', 'status': 400}
        
        if len(password) < 6:
            return {'msg': '密码长度至少6个字符', 'status': 400}
        
        if password != confirm_password:
            return {'msg': '两次密码不一致', 'status': 400}
        
        if not re.match(r'^1[3-9]\d{9}$', phone):
            return {'msg': '手机号格式错误', 'status': 400}
        
        if not re.match(r'^[a-zA-Z0-9_.-]+@[a-zA-Z0-9-]+(\.[a-zA-Z0-9-]+)*\.[a-zA-Z0-9]{2,6}$', email):
            return {'msg': '邮箱格式错误', 'status': 400}
        
        if models.User.query.filter_by(username=username).first():
            return {'msg': '用户名已存在', 'status': 400}
        
        if models.User.query.filter_by(phone=phone).first():
            return {'msg': '手机号已被注册', 'status': 400}
        
        if models.User.query.filter_by(email=email).first():
            return {'msg': '邮箱已被注册', 'status': 400}
        
        team_id = None
        pending_team_apply = None
        if team_name:
            team = models.Team.query.filter_by(name=team_name).first()
            if not team:
                return {'msg': '团队不存在，请检查团队名称是否正确', 'status': 400}
            pending_team_apply = team
        
        try:
            user = models.User(
                username=username, 
                nick_name=nick_name, 
                phone=phone, 
                email=email, 
                team_id=None,
                level=1
            )
            user.password = password
            db.session.add(user)
            db.session.flush()
            
            if pending_team_apply:
                admin_users = models.User.query.filter_by(team_id=pending_team_apply.id, level=0).all()
                if admin_users:
                    team_admin = admin_users[0]
                    invite = models.TeamInvite(
                        invite_type=2,
                        status=0,
                        inviter_id=user.id,
                        invitee_id=team_admin.id,
                        team_id=pending_team_apply.id,
                        invite_level=1,
                        message=f'注册用户申请加入团队'
                    )
                    db.session.add(invite)
            
            db.session.commit()
            if team_name:
                return {'msg': f'注册成功，已发送加入团队"{team_name}"的申请，等待管理员审核', 'status': 200}
            return {'msg': '注册成功', 'status': 200}
        except Exception as e:
            db.session.rollback()
            return {'msg': f'注册失败：{str(e)}', 'status': 500}

user_api.add_resource(PublicRegister, '/register/')

class SendSMSCode(Resource):
    """
    发送验证码接口
    
    功能:根据手机号发送验证码,用于密码重置
    流程:
    1. 验证手机号格式
    2. 验证手机号是否已注册
    3. 检查是否可以发送(防止频繁发送)
    4. 生成并发送验证码
    
    输入:JSON格式,包含phone字段
    输出:JSON格式,包含msg、status字段
    """
    
    def post(self):
        data = request.get_json()
        if not data:
            return {'msg': '请求数据格式错误', 'status': 400}
        
        phone = data.get('phone', '').strip()
        
        if not phone:
            return {'msg': '手机号不能为空', 'status': 400}
        
        if not re.match(r'^1[3-9]\d{9}$', phone):
            return {'msg': '手机号格式错误', 'status': 400}
        
        user = models.User.query.filter_by(phone=phone).first()
        if not user:
            return {'msg': '该手机号未注册', 'status': 400}
        
        from flask_shop_1.utils.sms_code import sms_code_manager
        can_send, wait_seconds = sms_code_manager.can_send(phone)
        if not can_send:
            return {'msg': f'验证码发送过于频繁,请{wait_seconds}秒后重试', 'status': 400}
        
        code = sms_code_manager.generate_code(phone)
        
        print(f"[SMS] 手机号: {phone}, 验证码: {code}")
        
        return {'msg': '验证码发送成功', 'status': 200, 'code': code}


class ResetPassword(Resource):
    """
    重置密码接口
    
    功能:通过验证码验证后重置密码
    流程:
    1. 验证手机号、验证码、密码参数
    2. 验证验证码是否正确
    3. 重置密码
    
    输入:JSON格式,包含phone、code、password、confirm_password字段
    输出:JSON格式,包含msg、status字段
    """
    
    def post(self):
        data = request.get_json()
        if not data:
            return {'msg': '请求数据格式错误', 'status': 400}
        
        phone = data.get('phone', '').strip()
        code = data.get('code', '').strip()
        password = data.get('password', '').strip()
        confirm_password = data.get('confirm_password', '').strip()
        
        if not all([phone, code, password, confirm_password]):
            return {'msg': '手机号、验证码、密码、确认密码不能为空', 'status': 400}
        
        if not re.match(r'^1[3-9]\d{9}$', phone):
            return {'msg': '手机号格式错误', 'status': 400}
        
        if len(password) < 6:
            return {'msg': '密码长度至少6个字符', 'status': 400}
        
        if password != confirm_password:
            return {'msg': '两次密码不一致', 'status': 400}
        
        from flask_shop_1.utils.sms_code import sms_code_manager
        is_valid, msg = sms_code_manager.verify_code(phone, code)
        if not is_valid:
            return {'msg': msg, 'status': 400}
        
        user = models.User.query.filter_by(phone=phone).first()
        if not user:
            return {'msg': '用户不存在', 'status': 400}
        
        user.password = password
        user.password_changed_at = datetime.now()
        
        try:
            db.session.commit()
            return {'msg': '密码重置成功', 'status': 200}
        except Exception as e:
            db.session.rollback()
            return {'msg': f'密码重置失败: {str(e)}', 'status': 500}


user_api.add_resource(SendSMSCode, '/send_sms_code/')
user_api.add_resource(ResetPassword, '/reset_password/')

class ResPassword(Resource):
    def get(self,id):
        try:
            user = models.User.query.get(id)
            if not user:
                return {'status': 400, 'msg': "用户不存在"}
            
            now = datetime.now()
            seven_days = timedelta(days=7)
            
            if user.reset_password_at:
                time_since_last_reset = now - user.reset_password_at
                if time_since_last_reset < seven_days:
                    remaining_days = (seven_days - time_since_last_reset).days
                    return {'status': 400, 'msg': f"重置密码后7天内不能再次重置，还需等待{remaining_days}天"}
            
            user.password = '123456'
            user.reset_password_at = now
            user.password_changed_at = None
            db.session.commit()
            return {'status': 200, 'msg': "密码重置成功,密码为123456"}
        except Exception as e:
            db.session.rollback()
            return {'status': 500, 'msg': f"密码重置失败{str(e)}"}
user_api.add_resource(ResPassword,'/res_password/<int:id>/')


class SearchUserByUsername(Resource):
    """
    根据用户名搜索用户接口
    
    功能:根据用户名搜索用户信息（不限团队）
    权限:仅允许超级管理员(level=0)访问
    输入:URL查询参数 username(用户名)
    输出:JSON格式,包含用户信息或错误提示
    """
    method_decorators = [admin_required]
    
    def get(self):
        parser = reqparse.RequestParser()
        parser.add_argument('username', type=str, required=True, location='args')
        args = parser.parse_args()
        
        username = args['username'].strip()
        if not username:
            return {'msg': '用户名不能为空', 'status': 400}
        
        user = models.User.query.filter_by(username=username).first()
        if not user:
            return {'msg': '用户不存在', 'status': 400}
        
        current_user_id = g.current_user.get('userid')
        current_user = models.User.query.get(current_user_id)
        
        if user.team_id == current_user.team_id:
            return {'msg': '该用户已在当前团队中', 'status': 200, 'already_in_team': True}
        
        return {
            'msg': '查询成功', 
            'status': 200, 
            'data': user.to_dict()
        }

user_api.add_resource(SearchUserByUsername, '/search_by_username/')


class InviteToTeam(Resource):
    """
    邀请用户加入团队接口
    
    功能:向已存在的用户发送团队邀请，用户需要同意后才能加入
    权限:仅允许超级管理员(level=0)访问
    输入:JSON格式,包含user_id、level、message字段
    输出:JSON格式,包含操作结果
    """
    method_decorators = [admin_required]
    
    def post(self):
        """
        发送团队邀请
        
        业务逻辑:
        1. 验证邀请人是否为团队管理员
        2. 验证被邀请人是否存在且未加入团队
        3. 检查是否已有待处理的邀请
        4. 创建邀请记录(invite_type=1)
        """
        data = request.get_json()
        if not data:
            return {'msg': '请求数据格式错误', 'status': 400}
        
        user_id = data.get('user_id')
        level = data.get('level', 1)
        message = data.get('message', '')
        
        if not user_id:
            return {'msg': '用户ID不能为空', 'status': 400}
        
        current_user_id = g.current_user.get('userid')
        current_user = models.User.query.get(current_user_id)
        
        if not current_user.team_id:
            return {'msg': '您还未加入任何团队，无法邀请用户', 'status': 400}
        
        target_user = models.User.query.get(user_id)
        if not target_user:
            return {'msg': '目标用户不存在', 'status': 400}
        
        if target_user.team_id == current_user.team_id:
            return {'msg': '该用户已在当前团队中', 'status': 400}
        
        if target_user.team_id is not None:
            return {'msg': '该用户已加入其他团队', 'status': 400}
        
        if level == 0:
            existing_admin_count = models.User.query.filter_by(
                team_id=current_user.team_id, 
                level=0
            ).count()
            if existing_admin_count >= 3:
                return {'msg': '当前团队超级管理员已达上限，每个团队最多只能有3个超级管理员', 'status': 400}
        
        if level not in [0, 1]:
            level = 1
        
        existing_invite = models.TeamInvite.query.filter_by(
            inviter_id=current_user_id,
            invitee_id=user_id,
            team_id=current_user.team_id,
            status=0,
            invite_type=1
        ).first()
        
        if existing_invite:
            return {'msg': '该用户已有待处理的邀请', 'status': 400}
        
        try:
            invite = models.TeamInvite(
                invite_type=1,
                status=0,
                inviter_id=current_user_id,
                invitee_id=user_id,
                team_id=current_user.team_id,
                invite_level=level,
                message=message
            )
            db.session.add(invite)
            db.session.commit()
            return {
                'msg': '邀请已发送，等待对方确认', 
                'status': 200, 
                'data': invite.to_dict()
            }
        except Exception as e:
            db.session.rollback()
            return {'msg': f'邀请用户失败：{str(e)}', 'status': 500}

user_api.add_resource(InviteToTeam, '/invite_to_team/')

class LeaveTeam(Resource):
    """
    退出团队接口
    
    功能:将当前用户从所在团队中移除
    权限:仅允许已加入团队的用户访问
    输入:无
    输出:JSON格式,包含操作结果和更新后的用户信息
    """
    method_decorators = [login_required]
    
    def post(self):
        current_user_id = g.current_user.get('userid')
        current_user = models.User.query.get(current_user_id)
        
        if not current_user.team_id:
            return {'msg': '您当前未加入任何团队', 'status': 400}
        
        try:
            current_user.team_id = None
            current_user.level = 1
            db.session.commit()
            return {
                'msg': '您已成功退出团队', 
                'status': 200,
                'data': {
                    'user': current_user.to_dict()
                }
            }
        except Exception as e:
            db.session.rollback()
            return {'msg': f'退出团队失败：{str(e)}', 'status': 500}

user_api.add_resource(LeaveTeam, '/leave_team/')


class JoinTeam(Resource):
    """
    加入团队接口
    
    功能:已登录用户通过团队名称加入已有团队
    权限:允许已登录用户访问
    限制:用户不能已有团队
    输入:JSON格式,包含team_name字段
    输出:JSON格式,包含操作结果
    """
    method_decorators = [login_required]
    
    def post(self):
        user_id = g.current_user.get('userid')
        if not user_id:
            return {'msg': '用户信息获取失败', 'status': 400}
        
        user = models.User.query.get(user_id)
        if not user:
            return {'msg': '用户不存在', 'status': 400}
        
        if user.team_id:
            return {'msg': '您已属于某个团队，无法加入其他团队', 'status': 400}
        
        data = request.get_json()
        team_name = data.get('team_name', '').strip()
        
        if not team_name:
            return {'msg': '团队名称不能为空', 'status': 400}
        
        team = models.Team.query.filter_by(name=team_name).first()
        if not team:
            return {'msg': '团队不存在，请检查团队名称是否正确', 'status': 400}
        
        try:
            user.team_id = team.id
            user.level = 1
            db.session.commit()
            return {
                'msg': f'成功加入团队"{team_name}"', 
                'status': 200, 
                'data': {
                    'team': team.to_dict(),
                    'user': user.to_dict()
                }
            }
        except Exception as e:
            db.session.rollback()
            return {'msg': f'加入团队失败：{str(e)}', 'status': 500}

user_api.add_resource(JoinTeam, '/join_team/')


class KickUserFromTeam(Resource):
    """
    踢出团队成员接口
    
    功能:将指定用户从当前团队中移除
    权限:仅允许超级管理员(level=0)访问
    限制:
    1. 不能踢出自己
    2. 只能踢出同团队成员
    输入:URL路径参数 id(用户ID)
    输出:JSON格式,包含操作结果
    """
    method_decorators = [admin_required]
    
    def post(self, id):
        current_user_id = g.current_user.get('userid')
        current_user = models.User.query.get(current_user_id)
        
        if not current_user.team_id:
            return {'msg': '您还未加入任何团队', 'status': 400}
        
        target_user = models.User.query.get(id)
        if not target_user:
            return {'msg': '目标用户不存在', 'status': 400}
        
        if target_user.id == current_user_id:
            return {'msg': '不能将自己踢出团队', 'status': 400}
        
        if target_user.team_id != current_user.team_id:
            return {'msg': '该用户不在您的团队中', 'status': 400}
        
        try:
            target_user.team_id = None
            target_user.level = 1
            db.session.commit()
            return {
                'msg': f'已将用户 "{target_user.username}" 踢出团队', 
                'status': 200,
                'data': {
                    'user': target_user.to_dict()
                }
            }
        except Exception as e:
            db.session.rollback()
            return {'msg': f'踢出用户失败：{str(e)}', 'status': 500}

user_api.add_resource(KickUserFromTeam, '/kick_from_team/<int:id>/')
