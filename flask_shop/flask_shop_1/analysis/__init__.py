from flask import Blueprint
from flask_restful import Api
analysis_bp = Blueprint('analysis', __name__, url_prefix='/analysis')
analysis_api = Api(analysis_bp)

from .views import (
    AnalysisOverview,
    AnalysisSalesTrend,
    OrderStatus,
    CategorySales,
    AnalysisHot_Products,
    RecentOrders
)
analysis_api.add_resource(AnalysisOverview, '/overview/')
analysis_api.add_resource(AnalysisSalesTrend, '/sales_trend/')
analysis_api.add_resource(OrderStatus, '/order_status/')
analysis_api.add_resource(CategorySales, '/category_sales/')
analysis_api.add_resource(AnalysisHot_Products, '/hot_products/')
analysis_api.add_resource(RecentOrders, '/recent_orders/')