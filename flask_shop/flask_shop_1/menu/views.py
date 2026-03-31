from flask_restful import Resource
from flask_shop_1.menu import menu_api
from flask_shop_1.models import Menu
from flask import request
from flask_shop_1.utils.token import readonly_allowed

class Menus(Resource):
    method_decorators = [readonly_allowed]
    
    def get(self):
        type_ = request.args.get('type_')
        if type_ == 'tree':
            menus = Menu.query.filter_by(level=1).all()
            menu_list = []
            for menu in menus:
                menu_dict = menu.to_dict()
                menu_list.append(menu_dict)

            return {'msg': '获取菜单树成功', 'status': 200, 'data': menu_list}
        elif type_ == 'list':
            menus = Menu.query.order_by(Menu.level).all()
            menu_list = []
            for menu in menus:
                menu_dict = menu.to_dict_list()
                menu_list.append(menu_dict)
            return {'msg': '获取菜单列表成功', 'status': 200, 'data': menu_list}
        else:
            return {'message': 'type_参数错误', 'status': 400}

menu_api.add_resource(Menus, '/menus/')
