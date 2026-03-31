from flask import Blueprint
from flask_restful import Api

order_bp = Blueprint('orders', __name__, url_prefix='/orders')
order_api = Api(order_bp)

from .views import (
    OrderList,
    OrderDetail,
    Express
)

order_api.add_resource(OrderList, '/list/')
order_api.add_resource(OrderDetail, '/detail/<string:order_no>/')
order_api.add_resource(Express, '/express/<string:order_no>/')
