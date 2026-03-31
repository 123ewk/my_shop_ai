from flask_shop_1 import db
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

class BaseModel(db.Model):
    __abstract__ = True # 告诉 SQLAlchemy：这个类是一个 “抽象基类”，不会被映射到数据库表。
    create_time = db.Column(db.DateTime, nullable=False, default=datetime.now)
    update_time = db.Column(db.DateTime, nullable=False, default=datetime.now, onupdate=datetime.now)

class Team(BaseModel):
    """
    团队模型
    
    用于管理用户分组，每个团队可以有多个成员
    每个团队只能有一个超级管理员(level=0)
    """
    __tablename__ = 't_team'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(64), unique=True, nullable=False)
    description = db.Column(db.String(256), nullable=True)
    
    members = db.relationship('User', backref='team', lazy='dynamic')
    #lazy 参数用于控制关联对象的加载时机和方式 #返回一个 query 对象,需要在运行时动态筛选、分页或排序的场景时使用
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'create_time': self.create_time.strftime('%Y-%m-%d %H:%M:%S') if self.create_time else None,
            'update_time': self.update_time.strftime('%Y-%m-%d %H:%M:%S') if self.update_time else None,
        }

class User(BaseModel):
    __tablename__ = 't_user'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(32), unique=True, nullable=False)
    pwd = db.Column(db.String(255), nullable=False)
    nick_name = db.Column(db.String(32), unique=False, nullable=True)
    phone = db.Column(db.String(11), unique=True, nullable=False)
    email = db.Column(db.String(128), unique=True, nullable=False)
    level = db.Column(db.Integer, nullable=False, default=1)
    avatar = db.Column(db.Text, nullable=True)
    password_changed_at = db.Column(db.DateTime, nullable=True)
    username_changed_at = db.Column(db.DateTime, nullable=True)
    reset_password_at = db.Column(db.DateTime, nullable=True)
    team_id = db.Column(db.Integer, db.ForeignKey('t_team.id'), nullable=True)

    @property
    def password(self):
        return self.pwd

    #使用密码设置器来设置密码,加密存储
    @password.setter
    def password(self, pwd):
        self.pwd = generate_password_hash(pwd)

    # 密码验证方法
    def check_password(self, pwd):
        return check_password_hash(self.pwd, pwd)

    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'nick_name': self.nick_name,
            'phone': self.phone,
            'email': self.email,
            'level': self.level,
            'avatar': self.avatar,
            'team_id': self.team_id,
            'team_name': self.team.name if self.team else None,
            'create_time': self.create_time.strftime('%Y-%m-%d %H:%M:%S') if self.create_time else None,
            'password_changed_at': self.password_changed_at.strftime('%Y-%m-%d %H:%M:%S') if self.password_changed_at else None,
            'username_changed_at': self.username_changed_at.strftime('%Y-%m-%d %H:%M:%S') if self.username_changed_at else None,
            'reset_password_at': self.reset_password_at.strftime('%Y-%m-%d %H:%M:%S') if self.reset_password_at else None,
        }

class TeamInvite(BaseModel):
    """
    团队邀请模型
    
    用于管理团队邀请和申请流程
    invite_type: 1-邀请他人加入团队，2-申请加入他人团队
    status: 0-待处理，1-已同意，2-已拒绝
    """
    __tablename__ = 't_team_invite'
    id = db.Column(db.Integer, primary_key=True)
    invite_type = db.Column(db.Integer, nullable=False, default=1)  # 1-邀请，2-申请
    status = db.Column(db.Integer, nullable=False, default=0)  # 0-待处理，1-已同意，2-已拒绝
    
    inviter_id = db.Column(db.Integer, db.ForeignKey('t_user.id'), nullable=False)  # 邀请人/申请人 ID
    invitee_id = db.Column(db.Integer, db.ForeignKey('t_user.id'), nullable=False)  # 被邀请人/被申请人 ID
    team_id = db.Column(db.Integer, db.ForeignKey('t_team.id'), nullable=False)  # 团队 ID
    invite_level = db.Column(db.Integer, nullable=False, default=1)  # 邀请的权限等级
    
    message = db.Column(db.String(256), nullable=True)  # 邀请消息
    
    inviter = db.relationship('User', foreign_keys=[inviter_id], backref='sent_invites')
    invitee = db.relationship('User', foreign_keys=[invitee_id], backref='received_invites')
    team = db.relationship('Team', backref='invites')
    
    def to_dict(self):
        return {
            'id': self.id,
            'invite_type': self.invite_type,
            'status': self.status,
            'inviter_id': self.inviter_id,
            'inviter_name': self.inviter.username,
            'inviter_nick_name': self.inviter.nick_name,
            'invitee_id': self.invitee_id,
            'invitee_name': self.invitee.username,
            'invitee_nick_name': self.invitee.nick_name,
            'team_id': self.team_id,
            'team_name': self.team.name,
            'invite_level': self.invite_level,
            'message': self.message,
            'create_time': self.create_time.strftime('%Y-%m-%d %H:%M:%S') if self.create_time else None,
        }
    



class Menu(db.Model):
    __tablename__ = 't_menu'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(32), unique=True, nullable=False)
    path = db.Column(db.String(128), unique=True, nullable=True)
    level = db.Column(db.Integer, nullable=False)
    pid = db.Column(db.Integer, db.ForeignKey('t_menu.id'), nullable=True)
    # 定义子菜单：当前菜单的子菜单，通过 pid 关联
    children = db.relationship('Menu', backref=db.backref('parent', remote_side=[id]))
    # 定义方法：返回json格式的菜单，将菜单转换为字典格式
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'path': self.path,
            'level': self.level,
            'pid': self.pid,
            'children': [child.to_dict() for child in self.children]
        }

    def to_dict_list(self):
         return {
            'id': self.id,
            'name': self.name,
            'path': self.path,
            'level': self.level,
            'pid': self.pid,
        }

class GoodsClassify(db.Model):
    __tablename__ = 't_goods_classify'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(32), unique=True, nullable=False)
    level = db.Column(db.Integer, nullable=False)
    pid = db.Column(db.Integer, db.ForeignKey('t_goods_classify.id'))
    # 定义子菜单：当前菜单的子菜单，通过 pid 关联
    children = db.relationship('GoodsClassify', backref=db.backref('parent', remote_side=[id]))
    # 定义属性：当前分类的属性，通过 classify_id 关联
    attributes = db.relationship('Attribute', backref='classify', lazy=True)
    # 定义方法：返回json格式的菜单，将菜单转换为字典格式
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'level': self.level,
            'pid': self.pid,
            'attribute_count': len(self.attributes) if self.level == 3 else 0,
        }

class Attribute(db.Model):
    __tablename__ = 't_attribute'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(32), unique=True, nullable=False)
    value = db.Column(db.String(255), nullable=True)
    _type = db.Column(db.Enum('static', 'dynamic'), nullable=False, default='static')
    classify_id = db.Column(db.Integer, db.ForeignKey('t_goods_classify.id'))
    # 定义方法：返回json格式的菜单，将菜单转换为字典格式
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'value': self.value,
            '_type': self._type,
            'classify_id': self.classify_id,
        }

class GoodsAttribute(BaseModel):
    """
    商品-属性关联模型
    
    用于管理商品与属性的多对多关联关系
    实现商品选择性关联属性的功能
    """
    __tablename__ = 't_goods_attribute'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    goods_id = db.Column(db.Integer, db.ForeignKey('t_goods.id'), nullable=False)
    attribute_id = db.Column(db.Integer, db.ForeignKey('t_attribute.id'), nullable=False)
    attr_value = db.Column(db.String(255), nullable=True)  # 属性值（可覆盖默认值）
    is_active = db.Column(db.Boolean, nullable=False, default=True)  # 关联状态标记
    
    goods = db.relationship('Goods', backref=db.backref('goods_attributes', lazy='dynamic'))
    attribute = db.relationship('Attribute', backref=db.backref('goods_attributes', lazy='dynamic'))
    
    #唯一约束，限制 goods_id 和 attribute_id 两个字段的组合值在表中只能出现一次。
    __table_args__ = (
        db.UniqueConstraint('goods_id', 'attribute_id', name='uq_goods_attribute'),
    )
    
    def to_dict(self):
        """
        将商品-属性关联转换为字典格式
        @return: 包含关联信息的字典
        """
        return {
            'id': self.id,
            'goods_id': self.goods_id,
            'attribute_id': self.attribute_id,
            'attr_value': self.attr_value,
            'is_active': self.is_active,
            'attribute': self.attribute.to_dict() if self.attribute else None,
            'create_time': self.create_time.strftime('%Y-%m-%d %H:%M:%S') if self.create_time else None,
            'update_time': self.update_time.strftime('%Y-%m-%d %H:%M:%S') if self.update_time else None,
        }


class GoodsDetailImage(BaseModel):
    """
    商品详情照片模型
    
    用于存储商品详情页的照片，与商品主图(big_img/small_img)分开管理
    照片保存路径与商品照片一致：/static/images/goods/
    """
    __tablename__ = 't_goods_detail_image'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    goods_id = db.Column(db.Integer, db.ForeignKey('t_goods.id'), nullable=False)
    image_url = db.Column(db.String(512), nullable=False)
    sort_order = db.Column(db.Integer, nullable=False, default=0)
    
    goods = db.relationship('Goods', backref=db.backref('detail_images', lazy='dynamic'))
    
    def to_dict(self):
        """
        将详情照片转换为字典格式
        @return: 包含照片信息的字典
        """
        return {
            'id': self.id,
            'goods_id': self.goods_id,
            'image_url': self.image_url,
            'sort_order': self.sort_order,
            'create_time': self.create_time.strftime('%Y-%m-%d %H:%M:%S') if self.create_time else None,
        }


class Goods(db.Model):
    __tablename__ = 't_goods'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(512), unique=True, nullable=False)
    price = db.Column(db.Float, nullable=False)
    number = db.Column(db.Integer, nullable=False)
    introduction = db.Column(db.Text, nullable=True)
    big_img = db.Column(db.String(256), nullable=True)
    small_img = db.Column(db.String(256), nullable=True)
    state = db.Column(db.Enum('0','1','2'), nullable=False, default='2')
    is_promote = db.Column(db.Enum('0','1'), nullable=False, default='0')
    promote_price = db.Column(db.Float, nullable=True, default=0.0)
    promote_start_time = db.Column(db.DateTime, nullable=True, default=datetime.now)
    promote_end_time = db.Column(db.DateTime, nullable=True, default=datetime.now)
    hot_number = db.Column(db.Integer, nullable=True, default=0)
    hot = db.Column(db.Integer, nullable=False, default=0)
    cid_one = db.Column(db.Integer, db.ForeignKey('t_goods_classify.id'), nullable=True)
    cid_two = db.Column(db.Integer, db.ForeignKey('t_goods_classify.id'), nullable=True)
    cid_three = db.Column(db.Integer, db.ForeignKey('t_goods_classify.id'), nullable=True)

    team_id = db.Column(db.Integer, db.ForeignKey('t_team.id'), nullable=True ,default=1)
    team = db.relationship('Team', foreign_keys=[team_id], backref=db.backref('goods', lazy='dynamic'))

    goodclassify = db.relationship('GoodsClassify', foreign_keys=[cid_three])
    def get_active_attributes(self):
        """
        获取商品当前关联的属性列表（仅返回is_active=True的属性）
        @return: 属性字典列表
        """
        from flask_shop_1 import db
        active_relations = db.session.query(GoodsAttribute).filter(
            GoodsAttribute.goods_id == self.id,
            GoodsAttribute.is_active == True
        ).all()
        
        result = []
        for relation in active_relations:
            attr_dict = relation.attribute.to_dict() if relation.attribute else {}
            if relation.attr_value:
                attr_dict['value'] = relation.attr_value
            attr_dict['is_linked'] = True
            result.append(attr_dict)
        return result
    
    def to_dict(self):
        """
        将商品信息转换为字典格式
        @return: 商品信息字典
        """
        category_name = ''
        if self.goodclassify:
            category_name = self.goodclassify.name
        
        # 处理图片 URL，确保返回完整的可访问地址
        def get_full_url(img_path):
            if not img_path:
                return None
            # 如果是相对路径，保持原样（前端会拼接 baseURL）
            if img_path.startswith('/'):
                return img_path
            return img_path
        
        return {
            'id': self.id,
            'name': self.name,
            'price': self.price,
            'stock': self.number,
            'number': self.number,
            'introduction': self.introduction,
            'image': get_full_url(self.big_img or self.small_img),
            'big_img': get_full_url(self.big_img),
            'small_img': get_full_url(self.small_img),
            'status': int(self.state) if self.state else 2,
            'state': self.state,
            'is_promote': self.is_promote,
            'promote_price': self.promote_price,
            'promote_start_time': self.promote_start_time.strftime('%Y-%m-%d %H:%M:%S') if self.promote_start_time else None,
            'promote_end_time': self.promote_end_time.strftime('%Y-%m-%d %H:%M:%S') if self.promote_end_time else None,
            'hot_number': self.hot_number,
            'hot': self.hot,
            'sales': 0,
            'createTime': None,
            'categoryName': category_name,
            'cid_one': self.cid_one,
            'cid_two': self.cid_two,
            'cid_three': self.cid_three,
            'attributes': self.get_active_attributes(),
            'team_id': self.team_id,
        }

class Order(BaseModel):
    __tablename__ = 't_order'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('t_user.id'), nullable=False)
    user = db.relationship('User', foreign_keys=[user_id], backref=db.backref('orders', lazy='dynamic'))
    order_no = db.Column(db.String(128), unique=True, nullable=False) # 订单号
    number = db.Column(db.Integer, nullable=False) # 订单商品数量
    total_price = db.Column(db.Float, nullable=False) # 订单总金额
    status = db.Column(db.Enum('0','1','2','3','4','5','6','7','8'), nullable=False, default='0')
    # 订单状态：
    # 0：待支付
    # 1：待发货
    # 2：待收货
    # 3：待评价
    # 4：已完成
    # 5：退单中
    # 6：退单成功
    # 7：货已退回
    # 8：送货中
    create_time = db.Column(db.DateTime, nullable=False, default=datetime.now) # 订单创建时间
    pay_time = db.Column(db.DateTime, nullable=True, default=None) # 订单支付时间
    send_time = db.Column(db.DateTime, nullable=True, default=None) # 订单发货时间
    receive_time = db.Column(db.DateTime, nullable=True, default=None) # 订单收货时间
    comment_time = db.Column(db.DateTime, nullable=True, default=None) # 订单评价时间
    cancel_time = db.Column(db.DateTime, nullable=True, default=None) # 订单取消时间
    fapiao_type = db.Column(db.Enum('0','1','2'), nullable=False, default='0') # 发票类型
    # 发票类型：
    # 0：普通发票
    # 1：电子发票
    # 2：不开发票
    fapiao_content = db.Column(db.Text, nullable=True) # 发票内容
    address = db.Column(db.String(256), nullable=False) # 订单地址

    team_id = db.Column(db.Integer, db.ForeignKey('t_team.id'), nullable=False) # 订单所属团队
    team = db.relationship('Team', foreign_keys=[team_id], backref=db.backref('orders', lazy='dynamic'))



    order_details = db.relationship('OrderDetail', foreign_keys='OrderDetail.order_id', backref=db.backref('order'))
    express = db.relationship('Express', foreign_keys='Express.order_id', backref=db.backref('order'))
   
    def to_dict(self):
        """
        将订单信息转换为字典格式
        @return: 订单信息字典
        """
        return {
            'id': self.id,
            'user_id': self.user_id,
            'order_no': self.order_no,
            'number': self.number,
            'total_price': self.total_price,
            'status': self.status,
            'fapiao_type': self.fapiao_type,
            'fapiao_content': self.fapiao_content,
            'address': self.address,
            'team_id': self.team_id,
            'create_time': self.create_time.strftime('%Y-%m-%d %H:%M:%S') if self.create_time else None,
            'pay_time': self.pay_time.strftime('%Y-%m-%d %H:%M:%S') if self.pay_time else None,
            'send_time': self.send_time.strftime('%Y-%m-%d %H:%M:%S') if self.send_time else None,
            'receive_time': self.receive_time.strftime('%Y-%m-%d %H:%M:%S') if self.receive_time else None,
            'comment_time': self.comment_time.strftime('%Y-%m-%d %H:%M:%S') if self.comment_time else None,
            'cancel_time': self.cancel_time.strftime('%Y-%m-%d %H:%M:%S') if self.cancel_time else None,
        }

class OrderDetail(db.Model):
    __tablename__ = 't_order_detail'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    order_id = db.Column(db.Integer, db.ForeignKey('t_order.id'), nullable=False)
    
    goods_id = db.Column(db.Integer, db.ForeignKey('t_goods.id'), nullable=False)
    goods = db.relationship('Goods', foreign_keys=[goods_id], backref=db.backref('order_details', lazy='dynamic'))
    
    number = db.Column(db.Integer, nullable=False) # 订单商品数量
    price = db.Column(db.Float, nullable=False) # 订单商品单价
    total_price = db.Column(db.Float, nullable=False) # 订单商品总金额


    def to_dict(self):
        """
        将订单商品信息转换为字典格式
        @return: 订单商品信息字典
        """
        return {
            'id': self.id,
            'order_id': self.order_id,
            'goods_id': self.goods_id,
            'goods_name': self.goods.name if self.goods else None,
            'goods_image': self.goods.big_img if self.goods else None,
            'number': self.number,
            'price': self.price,
            'total_price': self.total_price,
        }

class Express(db.Model):
    __tablename__ = 't_express'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    order_id = db.Column(db.Integer, db.ForeignKey('t_order.id'), nullable=False)
    content = db.Column(db.Text, nullable=True) # 快递内容
    express_no = db.Column(db.String(128), nullable=False) # 快递单号
    update_time = db.Column(db.DateTime, nullable=False, default=datetime.now) # 更新时间
    express_name = db.Column(db.String(128), nullable=False) # 快递公司名称

    def to_dict(self):
        """
        将快递信息转换为字典格式
        物流轨迹按时间升序排序，时间越久显示越下面
        @return: 快递信息字典
        """
        import json
        from datetime import datetime as dt
        
        # 解析 content 中的物流轨迹数据
        sorted_content = None
        if self.content:
            try:
                content_data = json.loads(self.content)
                # 如果 content 是列表格式（物流轨迹列表），按时间排序
                if isinstance(content_data, list):
                    # 尝试找到时间字段并排序
                    def get_sort_time(item):
                        if not isinstance(item, dict):
                            return ''
                        # 常见的时间字段名
                        time_key = None
                        for key in ['time', 'datetime', 'timestamp', 'ftime', 'date', 'acceptTime', 'AcceptTime']:
                            if key in item:
                                time_key = key
                                break
                        if time_key:
                            return item.get(time_key, '')
                        return ''
                    
                    # 按时间升序排序（时间越久越靠前，显示在下面）
                    sorted_content = sorted(content_data, key=get_sort_time)
                else:
                    sorted_content = content_data
            except (json.JSONDecodeError, TypeError):
                # 如果解析失败，保持原样
                sorted_content = self.content
        
        return {
            'id': self.id,
            'order_id': self.order_id,
            'content': sorted_content,
            'express_no': self.express_no,
            'update_time': self.update_time.strftime('%Y-%m-%d %H:%M:%S'),
            'express_name': self.express_name,
        }

class OrderItem(BaseModel):
    __tablename__ = 't_order_item'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    order_id = db.Column(db.Integer, db.ForeignKey('t_order.id'), nullable=False)
    order = db.relationship('Order', foreign_keys=[order_id], backref=db.backref('order_items', lazy='dynamic'))
    goods_id = db.Column(db.Integer, db.ForeignKey('t_goods.id'), nullable=False)
    goods = db.relationship('Goods', foreign_keys=[goods_id], backref=db.backref('order_items', lazy='dynamic'))
    number = db.Column(db.Integer, nullable=False) # 订单商品数量
    price = db.Column(db.Float, nullable=False) # 订单商品单价
    total_price = db.Column(db.Float, nullable=False) # 订单商品总金额

    def to_dict(self):
        """
        将订单商品信息转换为字典格式
        @return: 订单商品信息字典
        """
        return {
            'id': self.id,
            'order_id': self.order_id,
            'goods_id': self.goods_id,
            'goods_name': self.goods.name if self.goods else None,
            'goods_image': self.goods.big_img if self.goods else None,
            'number': self.number,
            'price': self.price,
            'total_price': self.total_price,
        }
