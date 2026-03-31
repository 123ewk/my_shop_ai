from flask_restful import Resource, reqparse
from flask import g
from flask_shop_1.models import Order, User
from flask_shop_1.utils.token import login_required

def get_current_user_team_id():
    """
    获取当前登录用户的团队ID
    @return: 团队ID，如果用户不存在或没有团队则返回None
    """
    user_id = g.current_user.get('userid')
    if not user_id:
        return None
    user = User.query.get(user_id)
    if user:
        return user.team_id
    return None

class OrderList(Resource):
    @login_required
    def get(self):
        """
        获取所有订单信息
        @return: 订单信息列表
        """
        try:
            team_id = get_current_user_team_id()
            if not team_id:
                return {'msg': '用户未登录或没有团队', 'status': 401}, 401
            
            # get请求一定要有location='args',location指定参数的来源,'args':URL 查询字符串（?key=value）
            parser = reqparse.RequestParser()
            parser.add_argument('page', type=int, default=1,location='args')
            parser.add_argument('per_page', type=int, default=5,location='args')
            parser.add_argument('order_no', type=str,location='args')
            args = parser.parse_args()
            page = args['page']
            per_page = args['per_page']
            order_no = args['order_no']
            
            # 过滤出当前用户团队的订单
            orders = Order.query.filter_by(team_id=team_id)
            if order_no:
                orders = orders.filter(Order.order_no.contains(order_no))
            orders = orders.paginate(page=page, per_page=per_page)
        except Exception as e:
            return {'msg': f'获取订单列表失败: {str(e)}', 'status': 500}, 500
            
        return {
            'status': 200,
            'msg': '获取订单列表成功',
            'orders': [order.to_dict() for order in orders.items],
            'total': orders.total,
            'page': page,
            'per_page': per_page
        }

class OrderDetail(Resource):
    @login_required
    def get(self, order_no):
        """
        获取订单详情
        @param order_no: 订单号
        @return: 订单详情
        """
        try:
            order = Order.query.filter_by(order_no=order_no).first()
            if not order:
                return {'msg': '订单不存在', 'status': 404}, 404
        except Exception as e:
            return {'msg': f'获取订单详情失败: {str(e)}', 'status': 500}, 500
            
        return {
            'status': 200,
            'msg': '获取订单详情成功',
            'order': order.to_dict(),
            'order_details': [order_detail.to_dict() for order_detail in order.order_details]
        }

class Express(Resource):
    @login_required
    def get(self, order_no):
        """
        获取订单快递信息
        @param order_no: 订单号
        @return: 订单快递信息
        """
        try:
            order = Order.query.filter_by(order_no=order_no).first()
            if not order:
                return {'msg': '订单不存在', 'status': 404}, 404
            if not order.express:
                return {'msg': '订单暂无快递信息', 'status': 404}, 404
        except Exception as e:
            return {'msg': f'获取订单快递信息失败: {str(e)}', 'status': 500}, 500
        
        # 返回第一个快递信息（一个订单通常只有一个快递）
        express = order.express[0] if order.express else None
        return {
            'status': 200,
            'msg': '获取订单快递信息成功',
            'express': express.to_dict() if express else None
        }
