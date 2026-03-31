from flask_restful import Resource, reqparse
from flask_shop_1.models import Order,User,Goods,OrderItem,GoodsClassify
from datetime import datetime, timedelta
from sqlalchemy import func
from flask_shop_1 import db
from flask_shop_1.utils.token import login_required

class AnalysisOverview(Resource):
    @login_required
    def get(self):
        parser = reqparse.RequestParser()
        parser.add_argument('period', type=str, required=True,location='args',default='month')
        args = parser.parse_args()
        period = args['period']
        now = datetime.now()
        if period == 'month':
            # 计算当前月份的第一天和最后一天
            first_day = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
            last_day = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0) + timedelta(days=32)
            last_day = last_day.replace(day=1) - timedelta(seconds=1)
            old_first_day = (first_day - timedelta(days=1)).replace(day=1, hour=0, minute=0, second=0, microsecond=0)
            old_last_day = first_day - timedelta(seconds=1)
        
        if period == 'week':
            # 计算当前周的第一天和最后一天
            first_day = (now - timedelta(days=now.weekday())).replace(hour=0, minute=0, second=0, microsecond=0)
            last_day = first_day + timedelta(days=7) - timedelta(seconds=1)
            old_first_day = first_day - timedelta(days=7)
            old_last_day = first_day - timedelta(seconds=1)
          
        if period == 'day':
            # 计算当前天的第一天和最后一天
            first_day = now.replace(hour=0, minute=0, second=0, microsecond=0)
            last_day = first_day + timedelta(days=1) - timedelta(seconds=1)
            old_first_day = first_day - timedelta(days=1)
            old_last_day = first_day - timedelta(seconds=1)
        
        if period == 'year':
            # 计算当前年的第一天和最后一天
            first_day = now.replace(month=1, day=1, hour=0, minute=0, second=0, microsecond=0)
            last_day = now.replace(month=12, day=31, hour=23, minute=59, second=59, microsecond=0)
            old_first_day = first_day.replace(year=first_day.year - 1)
            old_last_day = last_day.replace(year=last_day.year - 1)
        # 使用数据库聚合函数优化查询效率，避免加载全部数据到内存
        # 使用 coalesce 在数据库层处理空值，减少 Python 层判断
        # 当前周期订单统计：数量和总金额
        order_stats = Order.query.filter(
            Order.create_time >= first_day,
            Order.create_time <= last_day,
            Order.status == '4'
        ).with_entities(
            func.count(Order.id).label('order_count'),
            func.coalesce(func.sum(Order.total_price), 0).label('total_sales')
        ).first()
        total_orders = order_stats.order_count
        total_sales = float(order_stats.total_sales)
        
        # 上个周期订单统计：数量和总金额
        old_order_stats = Order.query.filter(
            Order.create_time >= old_first_day,
            Order.create_time <= old_last_day,
            Order.status == '4'
        ).with_entities(
            func.count(Order.id).label('order_count'),
            func.coalesce(func.sum(Order.total_price), 0).label('total_sales')
        ).first()
        old_order_count = old_order_stats.order_count
        old_total_sales = float(old_order_stats.total_sales)
        
        # 当前周期新增用户数量
        new_user_count = User.query.filter(
            User.create_time >= first_day,
            User.create_time <= last_day
        ).count()
        
        # 上个周期新增用户数量
        old_user_count = User.query.filter(
            User.create_time >= old_first_day,
            User.create_time <= old_last_day
        ).count()
        
        # 计算环比增长率（使用三元表达式简化判断）
        sales_trend = (total_sales - old_total_sales) / old_total_sales if old_total_sales else 0
        orders_trend = (total_orders - old_order_count) / old_order_count if old_order_count else 0
        users_trend = (new_user_count - old_user_count) / old_user_count if old_user_count else 0
        
        # 计算转化率
        conversion_rate = total_orders / new_user_count if new_user_count else 0
        old_conversion_rate = old_order_count / old_user_count if old_user_count else 0
        conversion_trend = (conversion_rate - old_conversion_rate) / old_conversion_rate if old_conversion_rate else 0
        return {
            "msg": "success",
            "status": 200,
            "data": {
                "total_orders": total_orders,
                "total_sales": total_sales,
                "new_users": new_user_count,
                "orders_trend": round(orders_trend * 100, 1),
                "users_trend": round(users_trend * 100, 1),
                "sales_trend": round(sales_trend * 100, 1),
                "conversion_rate": round(conversion_rate * 100, 1),
                "conversion_trend": round(conversion_trend * 100, 1)
            }
        }

class AnalysisSalesTrend(Resource):
    @login_required
    def get(self):
        """
        获取销售趋势数据
        根据时间周期（日/周/月/年）返回对应的销售趋势统计
        
        Returns:
            dict: 包含趋势数据的响应，每个时间点包含订单数和销售额
        """
        parser = reqparse.RequestParser()
        parser.add_argument('period', type=str, location='args',default='month')
        args = parser.parse_args()
        period = args['period']
        now = datetime.now()
        data = []
        
        if period == 'month':
            # 计算当前月的第一天和最后一天
            first_day = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
            last_day = now
            trend = db.session.query(
                func.date_format(Order.create_time, '%d').label('day'),
                func.count(Order.id).label('orders'),
                func.coalesce(func.sum(Order.total_price), 0).label('sales')
            ).filter(
                Order.create_time >= first_day,
                Order.create_time <= last_day,
                Order.status == '4'
            ).group_by(
                func.date_format(Order.create_time, '%d')
            ).order_by(
                func.date_format(Order.create_time, '%d')
            ).all()
            # 将查询结果转换为字典，便于按日期查找
            trend_dict = {item.day: (item.orders, float(item.sales)) for item in trend}
            current = first_day
            while current <= last_day:
                day_str = current.strftime('%d')
                orders, sales = trend_dict.get(day_str, (0, 0.0))
                data.append({
                    'label': day_str,
                    'orders': orders,
                    'sales': sales
                })
                current += timedelta(days=1)
                
        elif period == 'week':
            # 计算当前周的第一天和最后一天
            first_day = (now - timedelta(days=now.weekday())).replace(hour=0, minute=0, second=0, microsecond=0)
            last_day = first_day + timedelta(days=6)
            trend = db.session.query(
                func.date_format(Order.create_time, '%Y-%m-%d').label('date'),
                func.count(Order.id).label('orders'),
                func.coalesce(func.sum(Order.total_price), 0).label('sales')
            ).filter(
                Order.create_time >= first_day,
                Order.create_time <= last_day,
                Order.status == '4'
            ).group_by(
                func.date_format(Order.create_time, '%Y-%m-%d')
            ).order_by(
                func.date_format(Order.create_time, '%Y-%m-%d')
            ).all()
            # 将查询结果转换为字典，便于按日期查找
            trend_dict = {item.date: (item.orders, float(item.sales)) for item in trend}
            current = first_day
            while current <= last_day:
                date_str = current.strftime('%Y-%m-%d')
                orders, sales = trend_dict.get(date_str, (0, 0.0))
                data.append({
                    'label': date_str,
                    'weekday': current.strftime('%A'),
                    'orders': orders,
                    'sales': sales
                })
                current += timedelta(days=1)
                
        elif period == 'day':
            # 计算当前天的24小时
            first_day = now.replace(hour=0, minute=0, second=0, microsecond=0)
            last_day = first_day + timedelta(days=1) - timedelta(seconds=1)
            trend = db.session.query(
                func.date_format(Order.create_time, '%H').label('hour'),
                func.count(Order.id).label('orders'),
                func.coalesce(func.sum(Order.total_price), 0).label('sales')
            ).filter(
                Order.create_time >= first_day,
                Order.create_time <= last_day,
                Order.status == '4'
            ).group_by(
                func.date_format(Order.create_time, '%H')
            ).order_by(
                func.date_format(Order.create_time, '%H')
            ).all()
            # 将查询结果转换为字典，便于按小时查找
            trend_dict = {item.hour: (item.orders, float(item.sales)) for item in trend}
            for hour in range(24):
                hour_str = f'{hour:02d}'
                orders, sales = trend_dict.get(hour_str, (0, 0.0))
                data.append({
                    'label': hour_str,
                    'orders': orders,
                    'sales': sales
                })
                
        elif period == 'year':
            # 计算当前年的12个月
            first_day = now.replace(month=1, day=1, hour=0, minute=0, second=0, microsecond=0)
            last_day = now.replace(month=12, day=31, hour=23, minute=59, second=59, microsecond=0)
            trend = db.session.query(
                func.date_format(Order.create_time, '%m').label('month'),
                func.count(Order.id).label('orders'),
                func.coalesce(func.sum(Order.total_price), 0).label('sales')
            ).filter(
                Order.create_time >= first_day,
                Order.create_time <= last_day,
                Order.status == '4'
            ).group_by(
                func.date_format(Order.create_time, '%m')
            ).order_by(
                func.date_format(Order.create_time, '%m')
            ).all()
            # 将查询结果转换为字典，便于按月份查找
            trend_dict = {item.month: (item.orders, float(item.sales)) for item in trend}
            for month in range(1, 13):
                month_str = f'{month:02d}'
                orders, sales = trend_dict.get(month_str, (0, 0.0))
                data.append({
                    'label': month_str,
                    'orders': orders,
                    'sales': sales
                })
        
        return {
            "msg": "success",
            "status": 200,
            "data": data
        }

class OrderStatus(Resource):
    @login_required
    def get(self):
        parser = reqparse.RequestParser()
        parser.add_argument('period', type=str, location='args',default='month')
        args = parser.parse_args()
        period = args['period']
        now = datetime.now()
        data = []
        if period == 'month':
            # 计算当前月的所有天
            first_day = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
            last_day = (first_day + timedelta(days=32)).replace(day=1) - timedelta(seconds=1)
        elif period == 'week':
            # 计算当前周的所有天
            first_day = now - timedelta(days=now.weekday())
            last_day = first_day + timedelta(days=6)
        elif period == 'year':
            # 计算当前年的所有天
            first_day = now.replace(month=1, day=1, hour=0, minute=0, second=0, microsecond=0)
            last_day = now.replace(month=12, day=31, hour=23, minute=59, second=59, microsecond=0)
        elif period == 'day':
            # 计算当前天的所有秒
            first_day = now.replace(hour=0, minute=0, second=0, microsecond=0)
            last_day = first_day + timedelta(days=1) - timedelta(seconds=1)
        trend = db.session.query(
                Order.status,
                func.count(Order.status).label('count')
            ).filter(
                Order.create_time >= first_day,
                Order.create_time <= last_day,
            ).group_by(
                Order.status
            ).order_by(
                Order.status
            ).all()
        # 订单状态映射：状态码 -> (中文名称, 颜色)
        status_map = {
            '1': ('待支付', '#f56c6c'),
            '2': ('已支付', '#e6a23c'),
            '3': ('配送中', '#409eff'),
            '4': ('已完成', '#67c23a'),
            '5': ('已取消', '#909399'),
        }
        trend_dict = {item.status: item.count for item in trend}
        for status, count in trend_dict.items():
            status_info = status_map.get(str(status), (f'状态{status}', '#909399'))
            data.append({
                'name': status_info[0],
                'count': count,
                'color': status_info[1]
            })
        return{
            'msg':'success',
            'status':200,
            'data':data
        }

class CategorySales(Resource):
    @login_required
    def get(self):
        parser = reqparse.RequestParser()
        parser.add_argument('period', type=str, location='args',default='month')
        parser.add_argument('limit', type=int, location='args',default=8)
        args = parser.parse_args()
        period = args['period']
        limit = args['limit']
        now = datetime.now()
        data = []
        if period == 'month':
            # 计算当前月的所有天
            first_day = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
            last_day = (first_day + timedelta(days=32)).replace(day=1) - timedelta(seconds=1)
        elif period == 'week':
            # 计算当前周的所有天
            first_day = now - timedelta(days=now.weekday())
            last_day = first_day + timedelta(days=6)
        elif period == 'year':
            # 计算当前年的所有天
            first_day = now.replace(month=1, day=1, hour=0, minute=0, second=0, microsecond=0)
            last_day = now.replace(month=12, day=31, hour=23, minute=59, second=59, microsecond=0)
        elif period == 'day':
            # 计算当前天的所有秒
            first_day = now.replace(hour=0, minute=0, second=0, microsecond=0)
            last_day = first_day + timedelta(days=1) - timedelta(seconds=1)
        trend = db.session.query(
            Goods.cid_three,
            func.sum(OrderItem.total_price).label('sales'),
            func.sum(OrderItem.number).label('count')
        ).join(
            Goods,OrderItem.goods_id == Goods.id
        ).filter(
            OrderItem.create_time >= first_day,
            OrderItem.create_time <= last_day,
        ).group_by(
            Goods.cid_three
        ).order_by(
            func.sum(OrderItem.total_price).desc()
        ).limit(limit).all()
        # 关联商品分类信息
        classify_dict = {item.id: item for item in GoodsClassify.query.all()}
        for item in trend:
            cid_three = item.cid_three
            classify = classify_dict.get(cid_three)
            data.append({
                'name': classify.name if classify else str(cid_three),
                'sales': float(item.sales) if item.sales else 0,
                'count': int(item.count) if item.count else 0
            })
        return {
            "msg": "success",
            "status": 200,
            "data": data
        }

class AnalysisHot_Products(Resource):
    @login_required
    def get(self):
        parser = reqparse.RequestParser()
        parser.add_argument('period', type=str, location='args',default='month')
        parser.add_argument('limit', type=int, location='args',default=5)
        args = parser.parse_args()
        period = args['period']
        limit = args['limit']
        now = datetime.now()
        data = []
        if period == 'month':
            # 计算当前月的所有天
            first_day = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
            last_day = (first_day + timedelta(days=32)).replace(day=1) - timedelta(seconds=1)
        elif period == 'week':
            # 计算当前周的所有天
            first_day = now - timedelta(days=now.weekday())
            last_day = first_day + timedelta(days=6)
        elif period == 'year':
            # 计算当前年的所有天
            first_day = now.replace(month=1, day=1, hour=0, minute=0, second=0, microsecond=0)
            last_day = now.replace(month=12, day=31, hour=23, minute=59, second=59, microsecond=0)
        elif period == 'day':
            # 计算当前天的所有秒
            first_day = now.replace(hour=0, minute=0, second=0, microsecond=0)
            last_day = first_day + timedelta(days=1) - timedelta(seconds=1)
        trend = db.session.query(
            Goods.id,
            Goods.name,
            Goods.big_img,
            Goods.cid_three,
            func.sum(OrderItem.total_price).label('sales'),
            func.sum(OrderItem.number).label('count')
        ).join(
            Goods, OrderItem.goods_id == Goods.id
        ).filter(
            OrderItem.create_time >= first_day,
            OrderItem.create_time <= last_day,
        ).group_by(
            Goods.id,
        ).order_by(
            func.sum(OrderItem.total_price).desc()
        ).limit(limit).all()
        # 关联商品分类信息
        classify_dict = {item.id: item for item in GoodsClassify.query.all()}
        for item in trend:
            cid_three = item.cid_three
            classify = classify_dict.get(cid_three)
            data.append({
                'id': item.id,
                'name': item.name,
                'image': item.big_img,
                'category': classify.name if classify else cid_three,
                'sales_amount': float(item.sales) if item.sales else 0,
                'sales_count': int(item.count) if item.count else 0
            })
        return {
            "msg": "success",
            "status": 200,
            "data": data
        }

class RecentOrders(Resource):
    @login_required
    def get(self):
        parser = reqparse.RequestParser()
        parser.add_argument('limit', type=int, location='args',default=10)
        args = parser.parse_args()
        limit = args['limit']
        now = datetime.now()
        data = []
        # 计算当前月的所有天
        first_day = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        last_day = (first_day + timedelta(days=32)).replace(day=1) - timedelta(seconds=1)
        trend = db.session.query(
            Order.id,
            Order.user_id,
            Order.order_no,
            User.username,
            Goods.name,
            Order.create_time,
            Order.status,
            func.sum(OrderItem.total_price).label('total_price')
        ).filter(
            Order.create_time >= first_day,
            Order.create_time <= last_day,
        ).join(
            OrderItem,Order.id == OrderItem.order_id
        ).join(
            Goods,OrderItem.goods_id == Goods.id
        ).join(
            User,Order.user_id == User.id
        ).group_by(
             Order.id,
             Order.user_id,
             Order.order_no,
             User.username,
             Goods.name,
             Order.create_time,
             Order.status   
        ).order_by(
            Order.create_time.desc()
        ).limit(limit).all()
        for item in trend:
            # 订单状态映射
            status_map = {
                '1': ('pending', '待支付'),
                '2': ('paid', '已支付'),
                '3': ('shipping', '配送中'),
                '4': ('completed', '已完成'),
                '5': ('cancelled', '已取消'),
            }
            status_info = status_map.get(str(item.status), ('unknown', f'状态{item.status}'))
            data.append({
                'order_no': item.order_no,
                'user_name': item.username,
                'goods_name': item.name,
                'amount': float(item.total_price) if item.total_price else 0,
                'status': status_info[0],
                'status_name': status_info[1],
                'created_at': item.create_time.strftime('%Y-%m-%d %H:%M:%S')
            })
        return {
            "msg": "success",
            "status": 200,
            "data": data
        }