from flask_restful import Resource, reqparse
from flask_shop_1.models import GoodsClassify, Attribute, Goods, GoodsAttribute, User
from flask_shop_1 import db
from flask import request, current_app, g
from flask_shop_1.utils.token import login_required, admin_required
import hashlib
from time import time
import os
from datetime import datetime
import json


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


def check_goods_team_permission(goods_id):
    """
    检查当前用户是否有权限操作指定商品（基于团队）
    @param goods_id: 商品ID
    @return: (Goods对象, 错误响应) 如果有权限返回(goods, None)，否则返回(None, 错误响应)
    """
    current_team_id = get_current_user_team_id()
    goods = Goods.query.get(goods_id)
    if not goods:
        return None, {'message': '商品不存在', 'status': 404}
    if goods.team_id != current_team_id:
        return None, {'message': '无权操作该商品', 'status': 403}
    return goods, None

class GoodsClassifyList(Resource):
    method_decorators = [login_required]
    def get(self):
        try:
            level = request.args.get('level', 3, type=int)
           
            lazy = request.args.get('lazy', type=int)
            parent_id = request.args.get('parent_id', type=int)
            
            if lazy == 1 and parent_id:
                parent = GoodsClassify.query.get(parent_id)
                if not parent:
                    return {'message': '父分类不存在', 'status': 404}
                children = parent.children
                result = [self.to_tree_item(child, level) for child in children]
                return {'classify_list': result, 'status': 200}
            
            base_query = GoodsClassify.query.filter_by(level=1)
            
            classify_list = base_query.all()
            
            if lazy == 1:
                result = [self.to_tree_item_lazy(item) for item in classify_list]
            else:
                result = self.to_tree(classify_list, level)
            return {'classify_list': result}
        except Exception as e:
            print(e)
            return {'message': '获取分类列表失败',"status":400}

    def to_tree(self, classify_list: list, level: int):
        tree = []
        for classify in classify_list:
            classify_dict = classify.to_dict()
            if classify.level < level:
                classify_dict['children'] = self.to_tree(classify.children, level)
            tree.append(classify_dict)
        return tree
    
    def to_tree_item(self, classify, level=3):
        """
        将单个分类转换为树形结构项（用于懒加载子分类）
        @param classify: 分类对象
        @param level: 最大层级
        @return: 分类字典
        """
        classify_dict = classify.to_dict()
        classify_dict['has_children'] = len(classify.children) > 0
        if classify.level < level and classify.children:
            classify_dict['children'] = [self.to_tree_item(child, level) for child in classify.children]
        return classify_dict
    
    def to_tree_item_lazy(self, classify):
        """
        将单个分类转换为懒加载模式的树形结构项（不包含子分类数据）
        @param classify: 分类对象
        @return: 分类字典
        """
        classify_dict = classify.to_dict()
        classify_dict['has_children'] = len(classify.children) > 0
        classify_dict['children_count'] = len(classify.children)
        return classify_dict

class AddGoodsClassify(Resource):
    method_decorators = [admin_required]
    def post(self):
        try:
            parser = reqparse.RequestParser()
            parser.add_argument('name', type=str, required=True, help='分类名称不能为空')
            parser.add_argument('level', type=int, required=True)
            parser.add_argument('pid', type=int)
            args = parser.parse_args()
            name = args['name']
            level = args['level']
            pid = args.get('pid', None)
            # 检查分类名称是否已存在
            existing_classify = GoodsClassify.query.filter_by(name=name).first()
            if existing_classify:
                return {'message': '分类名称已存在'}, 400
            # 创建新的商品分类
            new_classify = GoodsClassify(name=name, level=level, pid=pid)
            db.session.add(new_classify)
            db.session.commit()
            return {'message': '分类添加成功',"status":201}
        except Exception as e:
            print(e)
            return {'message': '分类添加失败',"status":400}

class DeleteGoodsClassify(Resource):
    method_decorators = [admin_required]
    def delete(self, classify_id):
        try:
            classify = GoodsClassify.query.get(classify_id)
            if not classify:
                return {'message': '分类不存在'}, 404
            # 检查分类是否有子分类
            if classify.children:
                return {'message': '分类下有子分类，无法删除'}, 400
            db.session.delete(classify)
            db.session.commit()
            return {'message': '分类删除成功',"status":200}
        except Exception as e:
            print(e)
            return {'message': '分类删除失败',"status":400}

class UpdateGoodsClassify(Resource):
    method_decorators = [admin_required]
    def put(self, classify_id):
        try:
            classify = GoodsClassify.query.get(classify_id)
            if not classify:
                return {'message': '分类不存在'}, 404
            parser = reqparse.RequestParser()
            parser.add_argument('name', type=str)
            args = parser.parse_args()
            name = args.get('name', None)
            if name:
                classify.name = name
            db.session.commit()
            return {'message': '分类更新成功',"status":200}
        except Exception as e:
            print(e)
            return {'message': '分类更新失败',"status":400}

class AttributeResource(Resource):
    method_decorators = {'get': [login_required],
                         'post': [admin_required]}
    def get(self, classify_id):
        try:
            classify = GoodsClassify.query.get(classify_id)
            if not classify:
                return {'message': '分类不存在'}, 404
            attribute_list = classify.attributes
            result = [attribute.to_dict() for attribute in attribute_list]
            return {'attribute_list': result}
        except Exception as e:
            print(e)
            return {'message': '获取属性列表失败',"status":400}
    
    def post(self, classify_id):
        try:
            parser = reqparse.RequestParser()
            parser.add_argument('name', type=str, required=True, help='属性名称不能为空')
            parser.add_argument('value', type=str, required=True, help='属性值不能为空')
            parser.add_argument('_type', type=str, required=True, help='属性类型不能为空')
            args = parser.parse_args()
            name = args['name']
            value = args['value']
            _type = args['_type']
            # 检查属性名称是否已存在
            existing_attribute = Attribute.query.filter_by(name=name).first()
            if existing_attribute:
                return {'message': '属性名称已存在'}, 400
            # 检查商品分类等级是否为3
            classify = GoodsClassify.query.get(classify_id)
            if classify.level != 3:
                return {'message': '只有商品分类等级为3才能添加属性',"status":400}
            new_attribute = Attribute(name=name, value=value, _type=_type, classify_id=classify_id)
            db.session.add(new_attribute)
            db.session.commit()
            return {'message': '属性添加成功',"status":201}
        except Exception as e:
            print(e)
            return {'message': '属性添加失败',"status":400}
    

class AttributeDeleteResource(Resource):
    method_decorators = [admin_required]
    def delete(self, classify_id, attribute_id):
        try:
            attribute = Attribute.query.get(attribute_id)
            if not attribute:
                return {'message': '属性不存在'}, 404
            if attribute.classify_id != classify_id:
                return {'message': '属性不属于该分类'}, 400
            db.session.delete(attribute)
            db.session.commit()
            return {'message': '属性删除成功', "status": 200}
        except Exception as e:
            print(e)
            return {'message': '属性删除失败', "status": 400}

class AttributeUpdateResource(Resource):
    method_decorators = [admin_required]
    def put(self, classify_id, attribute_id):
        try:
            attribute = Attribute.query.get(attribute_id)
            if not attribute:
                return {'message': '属性不存在'}, 404
            if attribute.classify_id != classify_id:
                return {'message': '属性不属于该分类'}, 400
            parser = reqparse.RequestParser()
            parser.add_argument('name', type=str)
            parser.add_argument('value', type=str)
            parser.add_argument('_type', type=str)
            args = parser.parse_args()
            name = args.get('name', None)
            value = args.get('value', None)
            _type = args.get('_type', None)
            if name:
                attribute.name = name
            if value:
                attribute.value = value
            if _type:
                attribute._type = _type
            db.session.commit()
            return {'message': '属性更新成功', "status": 200}
        except Exception as e:
            print(e)
            return {'message': '属性更新失败', "status": 400}

class GoodsListResource(Resource):
    method_decorators = [login_required]
    def get(self):
        try:
            current_user_team_id = get_current_user_team_id()
            if current_user_team_id is None:
                return {'message': '用户未加入团队', 'status': 403}

            name = request.args.get('name', type=str)
            category_id = request.args.get('category_id', type=int)
            status = request.args.get('status', type=int)
            is_promote = request.args.get('is_promote', type=int)
            min_price = request.args.get('min_price', type=float)
            max_price = request.args.get('max_price', type=float)
            pnum = request.args.get('pnum', default=1, type=int)
            psize = request.args.get('psize', default=5, type=int)
            
            offset = (pnum - 1) * psize
            #防N+1查询问题
            goods_query = Goods.query.options(db.joinedload(Goods.team))
            goods_query = goods_query.filter_by(team_id=current_user_team_id)

            if name:
                goods_query = goods_query.filter(Goods.name.like(f'%{name}%'))
            if category_id:
                goods_query = goods_query.filter_by(cid_three=category_id)
            if status is not None:
                goods_query = goods_query.filter_by(state=str(status))
            if is_promote is not None:
                goods_query = goods_query.filter_by(is_promote=str(is_promote))
            if min_price is not None and max_price is not None:
                goods_query = goods_query.filter(Goods.price.between(min_price, max_price))
            elif min_price is not None:
                goods_query = goods_query.filter(Goods.price >= min_price)
            elif max_price is not None:
                goods_query = goods_query.filter(Goods.price <= max_price)
            
            total = goods_query.count()
            goods_list = goods_query.order_by(Goods.hot.asc()).offset(offset).limit(psize).all()
            result = [goods.to_dict() for goods in goods_list]
            return {'goods_list': result, 'total': total, 'status': 200}
        except Exception as e:
            print(e)
            return {'message': '获取商品列表失败', 'status': 400}



class GoodsAddResource(Resource):
    method_decorators = [admin_required]
    def post(self):
        """
        添加商品
            @param name: 商品名称
            @param cid_three: 商品分类 ID（三级分类）
            @param price: 商品价格
            @param stock: 商品库存
            @param state: 商品状态（0-下架，1-上架）
            @param description: 商品描述
            @param big_img: 大照片链接（多个用逗号分隔）
            @param small_img: 小照片链接（多个用逗号分隔）
            @param is_promote: 是否促销商品（0-否，1-是）
            @param promote_price: 促销价格
            @param promote_start_time: 促销开始时间（格式：YYYY-MM-DD HH:MM:SS）
            @param promote_end_time: 促销结束时间（格式：YYYY-MM-DD HH:MM:SS）
            @return: 商品添加成功
            """
        try:
            current_user_team_id = get_current_user_team_id()
            if current_user_team_id is None:
                return {'message': '用户未加入团队，无法添加商品', 'status': 403}
            
            data = request.get_json()
            if not data:
                return {'message': '请求数据不能为空', 'status': 400}
            
            name = data.get('name')
            cid_three = data.get('cid_three')
            price = data.get('price')
            stock = data.get('stock')
            state = data.get('state')
            is_promote = data.get('is_promote')
            promote_price = data.get('promote_price')
            promote_start_time = data.get('promote_start_time')
            promote_end_time = data.get('promote_end_time')
            hot_number = data.get('hot_number')
            hot = data.get('hot')
            description = data.get('description')
            big_img = data.get('big_img')
            small_img = data.get('small_img')
            attributes = data.get('attributes')
            
            if not name or not cid_three or price is None or stock is None or state is None or hot is None or is_promote is None:
                return {'message': '缺少必填字段', 'status': 400}
            
            if hot < 0:
                return {'message': '权重不能小于0', 'status': 400}
            
            goods = Goods(
                name=name, 
                cid_three=cid_three, 
                price=price, 
                number=stock, 
                state=str(state), 
                is_promote=str(is_promote), 
                introduction=description, 
                big_img=big_img, 
                small_img=small_img,
                hot=hot,
                team_id=current_user_team_id
            )
            
            # 处理促销信息
            if is_promote == 1:
                if promote_price is None or promote_start_time is None or promote_end_time is None:
                    return {'message': '促销商品必须提供促销价格、开始时间和结束时间', 'status': 400}
                goods.promote_price = promote_price
                try:
                    goods.promote_start_time = datetime.strptime(promote_start_time, '%Y-%m-%d %H:%M:%S')
                except ValueError:
                    return {'message': '促销商品开始时间格式错误，必须为 YYYY-MM-DD HH:MM:SS', 'status': 400}
                try:
                    goods.promote_end_time = datetime.strptime(promote_end_time, '%Y-%m-%d %H:%M:%S')
                except ValueError:
                    return {'message': '促销商品结束时间格式错误，必须为 YYYY-MM-DD HH:MM:SS', 'status': 400}

                # 设置热销数量
                if hot_number is not None:
                    goods.hot_number = hot_number
            
            db.session.add(goods)
            db.session.flush()
            
            if attributes and isinstance(attributes, list):
                for attr_data in attributes:
                    if not attr_data or not attr_data.get('name'):
                        continue
                    
                    attr_name = attr_data.get('name', '').strip()
                    attr_value = attr_data.get('value', '').strip()
                    attr_type = attr_data.get('_type', 'static')
                    
                    if not attr_name:
                        continue
                    
                    existing_attr = Attribute.query.filter_by(name=attr_name).first()
                    
                    if existing_attr:
                        attribute = existing_attr
                        if attr_value and attr_value != attribute.value:
                            pass
                    else:
                        attribute = Attribute(
                            name=attr_name,
                            value=attr_value,
                            _type=attr_type,
                            classify_id=cid_three
                        )
                        db.session.add(attribute)
                        db.session.flush()
                    
                    existing_relation = db.session.query(GoodsAttribute).filter(
                        GoodsAttribute.goods_id == goods.id,
                        GoodsAttribute.attribute_id == attribute.id
                    ).first()
                    
                    if existing_relation:
                        existing_relation.attr_value = attr_value
                        existing_relation.is_active = True
                    else:
                        goods_attribute = GoodsAttribute(
                            goods_id=goods.id,
                            attribute_id=attribute.id,
                            attr_value=attr_value,
                            is_active=True
                        )
                        db.session.add(goods_attribute)
            
            db.session.commit()
            return {'message': '商品添加成功', 'status': 200, 'id': goods.id}
        except Exception as e:
            print('添加商品失败:', str(e))
            db.session.rollback()
            return {'message': '商品添加失败', 'status': 400}



class GoodsDeleteResource(Resource):
    method_decorators = [admin_required]
    def delete(self, goods_id):
        """
        删除商品
            @param goods_id: 商品ID（从URL路径获取）
            @return: 商品删除成功
        """
        goods, error = check_goods_team_permission(goods_id)
        if error:
            return error
        db.session.delete(goods)
        db.session.commit()
        return {'message': '商品删除成功', 'status': 200}
      
class GoodsUpdateResource(Resource):
    method_decorators = [admin_required]
    def post(self, goods_id):
        """
        更新商品
            @param goods_id: 商品ID（从URL路径获取）
            @param name: 商品名称
            @param cid_three: 商品分类ID（三级分类）
            @param price: 商品价格
            @param number: 商品库存
            @param state: 商品状态（0-下架，1-上架）
            @param description: 商品描述
            @param attributes: 商品属性列表
            @return: 商品更新成功
            """
        try:
            goods, error = check_goods_team_permission(goods_id)
            if error:
                return error
            
            data = request.get_json()
            
            name = data.get('name')
            cid_three = data.get('cid_three')
            price = data.get('price')
            number = data.get('number')
            state = data.get('state')
            is_promote = data.get('is_promote')
            hot = data.get('hot')
            hot_number = data.get('hot_number')
            promote_price = data.get('promote_price')
            promote_start_time = data.get('promote_start_time')
            promote_end_time = data.get('promote_end_time')
            description = data.get('description')
            big_img = data.get('big_img')
            small_img = data.get('small_img')
            attributes = data.get('attributes')
            
            if name:
                goods.name = name
            if cid_three:
                goods.cid_three = cid_three
            if price is not None:
                goods.price = price
            if number is not None:
                goods.number = number
            if state is not None:
                goods.state = str(state)
            if is_promote is not None:
                goods.is_promote = str(is_promote)
            if hot is not None:
                if hot < 0:
                    return {'message': '权重不能小于0', 'status': 400}
                goods.hot = hot
            if is_promote == 1:
                if promote_price is None or promote_start_time is None or promote_end_time is None:
                    return {'message': '促销商品必须提供促销价格、开始时间和结束时间', 'status': 400}
                goods.promote_price = promote_price
                try:
                    goods.promote_start_time = datetime.strptime(promote_start_time, '%Y-%m-%d %H:%M:%S')
                except ValueError:
                    return {'message': '促销商品开始时间格式错误，必须为YYYY-MM-DD HH:MM:SS', 'status': 400}
                try:
                    goods.promote_end_time = datetime.strptime(promote_end_time, '%Y-%m-%d %H:%M:%S')
                except ValueError:
                    return {'message': '促销商品结束时间格式错误，必须为YYYY-MM-DD HH:MM:SS', 'status': 400}
                try:
                    if goods.promote_end_time <= goods.promote_start_time:
                        return {'message': '促销商品结束时间必须晚于开始时间', 'status': 400}
                except TypeError:
                    return {'message': '促销商品开始时间或结束时间格式错误', 'status': 400}
                try:
                    if hot_number is not None:
                        goods.hot_number = hot_number
                except ValueError:
                    return {'message': '热门商品数量必须为整数', 'status': 400}
            if description is not None:
                goods.introduction = description
            if big_img is not None and big_img != '':
                goods.big_img = big_img
            if small_img is not None and small_img != '':
                goods.small_img = small_img
            
            if attributes is not None and isinstance(attributes, list):
                db.session.query(GoodsAttribute).filter(
                    GoodsAttribute.goods_id == goods_id
                ).update({'is_active': False})
                
                for attr_data in attributes:
                    if not attr_data or not attr_data.get('name'):
                        continue
                    
                    attr_name = attr_data.get('name', '').strip()
                    attr_value = attr_data.get('value', '').strip()
                    attr_type = attr_data.get('_type', 'static')
                    
                    if not attr_name:
                        continue
                    
                    existing_attr = Attribute.query.filter_by(name=attr_name).first()
                    
                    if existing_attr:
                        attribute = existing_attr
                    else:
                        attribute = Attribute(
                            name=attr_name,
                            value=attr_value,
                            _type=attr_type,
                            classify_id=cid_three or goods.cid_three
                        )
                        db.session.add(attribute)
                        db.session.flush()
                    
                    existing_relation = db.session.query(GoodsAttribute).filter(
                        GoodsAttribute.goods_id == goods_id,
                        GoodsAttribute.attribute_id == attribute.id
                    ).first()
                    
                    if existing_relation:
                        existing_relation.attr_value = attr_value
                        existing_relation.is_active = True
                    else:
                        goods_attribute = GoodsAttribute(
                            goods_id=goods_id,
                            attribute_id=attribute.id,
                            attr_value=attr_value,
                            is_active=True
                        )
                        db.session.add(goods_attribute)
            
            db.session.commit()
            return {'message': '商品更新成功', 'status': 200}
        except Exception as e:
            print('更新商品失败:', str(e))
            db.session.rollback()
            return {'message': '商品更新失败', 'status': 400}

class GoodsDetailResource(Resource):
    method_decorators = [login_required]
    def get(self, goods_id):
        """
        获取商品详情
        仅返回商品当前关联的属性（is_active=True）
        @param goods_id: 商品 ID（从 URL 路径获取）
        @return: 商品详情
        """
        from flask_shop_1.models import GoodsDetailImage
        goods, error = check_goods_team_permission(goods_id)
        if error:
            return error
        
        category_name = ''
        if goods.goodclassify:
            category_name = goods.goodclassify.name
        
        active_attributes = goods.get_active_attributes()
        
        detail_images = GoodsDetailImage.query.filter_by(goods_id=goods_id).order_by(GoodsDetailImage.sort_order).all()
        detail_images_list = [img.to_dict() for img in detail_images]
        
        return {
            'id': goods.id,
            'name': goods.name,
            'cid_three': goods.cid_three,
            'category_name': category_name,
            'price': goods.price,
            'number': goods.number,
            'state': goods.state,
            'hot': goods.hot,
            'introduction': goods.introduction,
            'big_img': goods.big_img,
            'small_img': goods.small_img,
            'is_promote': goods.is_promote,
            'hot_number': goods.hot_number,
            'promote_price': goods.promote_price,
            'promote_start_time': goods.promote_start_time.strftime('%Y-%m-%d %H:%M:%S') if goods.promote_start_time else None,
            'promote_end_time': goods.promote_end_time.strftime('%Y-%m-%d %H:%M:%S') if goods.promote_end_time else None,
            'attributes': active_attributes,
            'detail_images': detail_images_list,
        }

class GoodsToggleStatusResource(Resource):
    method_decorators = [admin_required]
    def post(self, goods_id):
        """
        切换商品状态（上架/下架）
            @param goods_id: 商品ID（从URL路径获取）
            @return: 商品状态切换成功
        """
        goods, error = check_goods_team_permission(goods_id)
        if error:
            return error
        if goods.state == '0':
            goods.state = '1'
            message = '商品上架成功'
        else:
            goods.state = '0'
            message = '商品下架成功'
        db.session.commit()
        return {'message': message, 'status': 200}

class GoodsBatchResource(Resource):
    method_decorators = [admin_required]
    def post(self):
        """
        批量操作商品
            @param goods_ids: 商品ID列表（从请求体获取）
            @return: 批量商品状态切换成功
        """
        parser = reqparse.RequestParser()
        parser.add_argument('goods_ids', type=int, action='append', required=True, help='商品ID列表不能为空')
        parser.add_argument('action', type=str, required=True, help='操作类型不能为空（Batch_on,Batch_off或delete）')
        args = parser.parse_args()
        goods_ids = args.get('goods_ids', None)
        action = args.get('action', None)
        if action not in ['Batch_on', 'Batch_off', 'delete']:
            return {'message': '操作类型无效（Batch_on,Batch_off或delete）', 'status': 400}
        if not goods_ids:
            return {'message': '商品ID列表不能为空', 'status': 400}
        
        current_team_id = get_current_user_team_id()
        if current_team_id is None:
            return {'message': '用户未加入团队', 'status': 403}
        
        for goods_id in goods_ids:
            goods, error = check_goods_team_permission(goods_id)
            if error:
                continue
            if action == 'delete':
                db.session.delete(goods)
            else:
                if action == 'Batch_on':
                    goods.state = '1'
                else:
                    goods.state = '0'
        db.session.commit()
        return {'message': '批量商品操作成功', 'status': 200}

class GoodsUploadImagesResource(Resource):
    method_decorators = [admin_required]
    def post(self, goods_id):
        """
        上传商品图片
            @param goods_id: 商品 ID（从 URL 路径获取）
            @param image: 商品图片（从请求体获取）
            @param type: 图片类型（big 或 small，默认为 big）
            @return: 商品图片上传成功
        """
        try:
            goods, error = check_goods_team_permission(goods_id)
            if error:
                return error
            
            if 'image' not in request.files:
                return {'message': '未上传商品图片', 'status': 400}
            
            image = request.files['image']
            
            if image.filename == '':
                return {'message': '未选择商品图片', 'status': 400}
            
            if image and self.allowed_file(image.filename):
                filename = self.secure_filename(image.filename)
                upload_folder = current_app.config['UPLOAD_FOLDER']
                if not os.path.exists(upload_folder):
                    os.makedirs(upload_folder)
                
                image_path = os.path.join(upload_folder, filename)
                image.save(image_path)
                
                image_type = request.form.get('type', 'big')
                image_url = f'/static/images/goods/{filename}'
                
                if image_type == 'small':
                    if goods.small_img:
                        goods.small_img = goods.small_img + ',' + image_url
                    else:
                        goods.small_img = image_url
                else:
                    if goods.big_img:
                        goods.big_img = goods.big_img + ',' + image_url
                    else:
                        goods.big_img = image_url
                
                db.session.commit()
                return {'message': '商品图片上传成功', 'status': 200, 'url': image_url}
            else:
                #print(f'图片格式不允许，filename: {image.filename}')
                return {'message': '商品图片格式无效 (支持 JPG、PNG、GIF、WebP 等格式)', 'status': 400}
        except Exception as e:
            #print(f'图片上传异常：{str(e)}')
            #traceback（堆栈跟踪）：可以理解为程序报错时的 “行动轨迹”
            # 错误发生在哪个文件（xxx.py）
            # 错误出现在第几行（line xx）
            # 错误是哪个函数 / 方法调用导致的
            # 具体的异常类型和错误描述
            import traceback
            traceback.print_exc() #完整的异常堆栈信息打印到控制台 / 终端
            return {'message': f'图片上传失败：{str(e)}', 'status': 500}

    def allowed_file(self,filename):
        return '.' in filename and filename.rsplit('.', 1)[1].lower() in current_app.config['ALLOWED_EXTENSIONS']

    def secure_filename(self,filename):
        """
        安全处理文件名，防止路径遍历攻击
        """
        return str(time()) + hashlib.md5(filename.encode()).hexdigest() + os.path.splitext(filename)[1]

class GoodsDeleteImageResource(Resource):
    """
    删除商品照片（支持删除指定单张图片）
    """
    method_decorators = [admin_required]
    
    def delete(self, goods_id):
        """
        删除商品照片
        @param goods_id: 商品ID
        @param image_url: 要删除的图片URL（从请求体获取）
        @param type: 图片类型 big 或 small（从请求体获取）
        @return: 删除成功消息
        """
        try:
            goods, error = check_goods_team_permission(goods_id)
            if error:
                return error
            
            data = request.get_json()
            if not data:
                return {'message': '请求参数不能为空', 'status': 400}
            
            image_url = data.get('image_url')
            image_type = data.get('type', 'big')
            
            if not image_url:
                return {'message': '图片URL不能为空', 'status': 400}
            
            if image_type not in ['big', 'small']:
                return {'message': '图片类型只能是 big 或 small', 'status': 400}
            
            img_field = goods.big_img if image_type == 'big' else goods.small_img
            
            if not img_field:
                return {'message': '该商品没有图片', 'status': 400}
            
            img_list = [url.strip() for url in img_field.split(',') if url.strip()]
            
            if image_url not in img_list:
                return {'message': '要删除的图片不存在', 'status': 400}
            
            img_list.remove(image_url)
            
            new_img_value = ','.join(img_list) if img_list else None
            if image_type == 'big':
                goods.big_img = new_img_value
            else:
                goods.small_img = new_img_value
            
            try:
                filename = image_url.split('/')[-1]
                upload_folder = current_app.config['UPLOAD_FOLDER']
                file_path = os.path.join(upload_folder, filename)
                
                if os.path.exists(file_path):
                    os.remove(file_path)
            except Exception as file_error:
                print(f'删除物理文件失败: {file_error}')
            
            db.session.commit()
            return {'message': '商品照片删除成功', 'status': 200}
        except Exception as e:
            print(f'删除图片异常: {e}')
            import traceback
            traceback.print_exc()
            return {'message': '删除商品照片失败', 'status': 400}
class GoodsAttributeListResource(Resource):
    """
    商品属性关联列表资源
    
    获取商品分类下所有属性，并标记每个属性是否已关联到当前商品
    """
    method_decorators = [admin_required]
    
    def get(self, goods_id):
        """
        获取商品分类下所有属性，标记关联状态
        @param goods_id: 商品ID
        @return: 属性列表，每个属性包含is_linked字段表示是否已关联
        """
        try:
            goods, error = check_goods_team_permission(goods_id)
            if error:
                return error
            
            if not goods.goodclassify:
                return {'attribute_list': [], 'status': 200}
            
            classify_attributes = goods.goodclassify.attributes
            
            linked_relations = db.session.query(GoodsAttribute).filter(
                GoodsAttribute.goods_id == goods_id,
                GoodsAttribute.is_active == True
            ).all()
            linked_attr_ids = {rel.attribute_id for rel in linked_relations}
            
            result = []
            for attr in classify_attributes:
                attr_dict = attr.to_dict()
                attr_dict['is_linked'] = attr.id in linked_attr_ids
                result.append(attr_dict)
            
            return {'attribute_list': result, 'status': 200}
        except Exception as e:
            print(e)
            return {'message': '获取商品属性列表失败', 'status': 400}


class GoodsAttributeLinkResource(Resource):
    """
    商品属性关联管理资源
    
    用于添加/移除商品与属性的关联关系
    """
    method_decorators = [admin_required]
    
    def post(self, goods_id, attribute_id):
        """
        添加商品属性关联
        @param goods_id: 商品ID
        @param attribute_id: 属性ID
        @return: 关联成功消息
        """
        try:
            goods, error = check_goods_team_permission(goods_id)
            if error:
                return error
            
            attribute = Attribute.query.get(attribute_id)
            if not attribute:
                return {'message': '属性不存在', 'status': 404}
            
            if goods.goodclassify and attribute.classify_id != goods.cid_three:
                return {'message': '属性不属于该商品的分类', 'status': 400}
            
            existing = db.session.query(GoodsAttribute).filter(
                GoodsAttribute.goods_id == goods_id,
                GoodsAttribute.attribute_id == attribute_id
            ).first()
            
            if existing:
                if existing.is_active:
                    return {'message': '该属性已关联到商品', 'status': 400}
                existing.is_active = True
                data = request.get_json()
                if data and 'attr_value' in data:
                    existing.attr_value = data['attr_value']
            else:
                data = request.get_json() or {}
                new_relation = GoodsAttribute(
                    goods_id=goods_id,
                    attribute_id=attribute_id,
                    attr_value=data.get('attr_value'),
                    is_active=True
                )
                db.session.add(new_relation)
            
            db.session.commit()
            return {'message': '属性关联成功', 'status': 200}
        except Exception as e:
            print(e)
            db.session.rollback()
            return {'message': '属性关联失败', 'status': 400}
    
    def delete(self, goods_id, attribute_id):
        """
        移除商品属性关联（软删除，设置is_active=False）
        @param goods_id: 商品ID
        @param attribute_id: 属性ID
        @return: 移除成功消息
        """
        try:
            goods, error = check_goods_team_permission(goods_id)
            if error:
                return error
            
            relation = db.session.query(GoodsAttribute).filter(
                GoodsAttribute.goods_id == goods_id,
                GoodsAttribute.attribute_id == attribute_id,
                GoodsAttribute.is_active == True
            ).first()
            
            if not relation:
                return {'message': '商品未关联该属性', 'status': 404}
            
            relation.is_active = False
            db.session.commit()
            return {'message': '属性关联已移除', 'status': 200}
        except Exception as e:
            print(e)
            db.session.rollback()
            return {'message': '移除属性关联失败', 'status': 400}


class GoodsAttributeBatchResource(Resource):
    """
    商品属性批量关联资源
    
    用于批量设置商品的属性关联
    """
    method_decorators = [admin_required]
    
    def post(self, goods_id):
        """
        批量设置商品属性关联
        @param goods_id: 商品ID
        @param attribute_ids: 要关联的属性ID列表
        @return: 批量关联成功消息
        """
        try:
            goods, error = check_goods_team_permission(goods_id)
            if error:
                return error
            
            data = request.get_json()
            if not data or 'attribute_ids' not in data:
                return {'message': '缺少attribute_ids参数', 'status': 400}
            
            attribute_ids = data['attribute_ids']
            if not isinstance(attribute_ids, list):
                return {'message': 'attribute_ids必须是数组', 'status': 400}
            
            db.session.query(GoodsAttribute).filter(
                GoodsAttribute.goods_id == goods_id
            ).update({'is_active': False})
            
            for attr_id in attribute_ids:
                attribute = Attribute.query.get(attr_id)
                if not attribute:
                    continue
                
                if goods.goodclassify and attribute.classify_id != goods.cid_three:
                    continue
                
                existing = db.session.query(GoodsAttribute).filter(
                    GoodsAttribute.goods_id == goods_id,
                    GoodsAttribute.attribute_id == attr_id
                ).first()
                
                if existing:
                    existing.is_active = True
                else:
                    new_relation = GoodsAttribute(
                        goods_id=goods_id,
                        attribute_id=attr_id,
                        is_active=True
                    )
                    db.session.add(new_relation)
            
            db.session.commit()
            return {'message': '批量属性关联成功', 'status': 200}
        except Exception as e:
            print(e)
            db.session.rollback()
            return {'message': '批量属性关联失败', 'status': 400}


class GoodsDetailImageListResource(Resource):
    """
    商品详情照片列表资源
    
    获取商品的所有详情照片
    """
    method_decorators = [login_required]
    
    def get(self, goods_id):
        """
        获取商品详情照片列表
        @param goods_id: 商品ID
        @return: 详情照片列表
        """
        try:
            from flask_shop_1.models import GoodsDetailImage
            goods, error = check_goods_team_permission(goods_id)
            if error:
                return error
            
            images = GoodsDetailImage.query.filter_by(goods_id=goods_id).order_by(GoodsDetailImage.sort_order).all()
            result = [img.to_dict() for img in images]
            return {'images': result, 'status': 200}
        except Exception as e:
            print(e)
            return {'message': '获取详情照片列表失败', 'status': 400}


class GoodsDetailImageUploadResource(Resource):
    """
    商品详情照片上传资源
    """
    method_decorators = [admin_required]
    
    def post(self, goods_id):
        """
        上传商品详情照片
        @param goods_id: 商品ID
        @param image: 详情照片文件
        @return: 上传成功消息和图片URL
        """
        try:
            from flask_shop_1.models import GoodsDetailImage
            
            goods, error = check_goods_team_permission(goods_id)
            if error:
                return error
            
            if 'image' not in request.files:
                return {'message': '未上传照片', 'status': 400}
            
            image = request.files['image']
            
            if image.filename == '':
                return {'message': '未选择照片', 'status': 400}
            
            if image and self.allowed_file(image.filename):
                filename = self.secure_filename(image.filename)
                upload_folder = current_app.config['UPLOAD_FOLDER']
                if not os.path.exists(upload_folder):
                    os.makedirs(upload_folder)
                
                image_path = os.path.join(upload_folder, filename)
                image.save(image_path)
                
                image_url = f'/static/images/goods/{filename}'
                
                max_order = db.session.query(db.func.max(GoodsDetailImage.sort_order)).filter(
                    GoodsDetailImage.goods_id == goods_id
                ).scalar() or 0
                
                detail_image = GoodsDetailImage(
                    goods_id=goods_id,
                    image_url=image_url,
                    sort_order=max_order + 1
                )
                db.session.add(detail_image)
                db.session.commit()
                
                return {'message': '详情照片上传成功', 'status': 200, 'url': image_url, 'id': detail_image.id}
            else:
                return {'message': '照片格式无效 (支持 JPG、PNG、GIF、WebP 等格式)', 'status': 400}
        except Exception as e:
            print(f'详情照片上传异常：{str(e)}')
            import traceback
            traceback.print_exc()
            db.session.rollback()
            return {'message': f'详情照片上传失败：{str(e)}', 'status': 500}
    
    def allowed_file(self, filename):
        return '.' in filename and filename.rsplit('.', 1)[1].lower() in current_app.config['ALLOWED_EXTENSIONS']
    
    def secure_filename(self, filename):
        """
        安全处理文件名，防止路径遍历攻击
        """
        return str(time()) + hashlib.md5(filename.encode()).hexdigest() + os.path.splitext(filename)[1]


class GoodsDetailImageDeleteResource(Resource):
    """
    商品详情照片删除资源
    """
    method_decorators = [admin_required]
    
    def delete(self, goods_id, image_id):
        """
        删除商品详情照片
        @param goods_id: 商品ID
        @param image_id: 详情照片ID
        @return: 删除成功消息
        """
        try:
            from flask_shop_1.models import GoodsDetailImage
            
            goods, error = check_goods_team_permission(goods_id)
            if error:
                return error
            
            detail_image = GoodsDetailImage.query.filter_by(id=image_id, goods_id=goods_id).first()
            if not detail_image:
                return {'message': '详情照片不存在', 'status': 404}
            
            try:
                filename = detail_image.image_url.split('/')[-1]
                upload_folder = current_app.config['UPLOAD_FOLDER']
                file_path = os.path.join(upload_folder, filename)
                
                if os.path.exists(file_path):
                    os.remove(file_path)
            except Exception as file_error:
                print(f'删除物理文件失败: {file_error}')
            
            db.session.delete(detail_image)
            db.session.commit()
            
            return {'message': '详情照片删除成功', 'status': 200}
        except Exception as e:
            print(f'删除详情照片异常: {e}')
            import traceback
            traceback.print_exc()
            db.session.rollback()
            return {'message': '删除详情照片失败', 'status': 400}


class GoodsDetailImageSortResource(Resource):
    """
    商品详情照片排序资源
    """
    method_decorators = [admin_required]
    
    def put(self, goods_id):
        """
        更新详情照片排序
        @param goods_id: 商品ID
        @param image_orders: 照片ID和排序值的列表 [{"id": 1, "sort_order": 1}, ...]
        @return: 排序成功消息
        """
        try:
            from flask_shop_1.models import GoodsDetailImage
            
            goods, error = check_goods_team_permission(goods_id)
            if error:
                return error
            
            data = request.get_json()
            if not data or 'image_orders' not in data:
                return {'message': '缺少image_orders参数', 'status': 400}
            
            image_orders = data['image_orders']
            if not isinstance(image_orders, list):
                return {'message': 'image_orders必须是数组', 'status': 400}
            
            for item in image_orders:
                if 'id' not in item or 'sort_order' not in item:
                    continue
                
                detail_image = GoodsDetailImage.query.filter_by(
                    id=item['id'], 
                    goods_id=goods_id
                ).first()
                
                if detail_image:
                    detail_image.sort_order = item['sort_order']
            
            db.session.commit()
            return {'message': '详情照片排序成功', 'status': 200}
        except Exception as e:
            print(e)
            db.session.rollback()
            return {'message': '详情照片排序失败', 'status': 400}


class EditorImageUploadResource(Resource):
    """
    富文本编辑器图片上传资源
    
    用于 TinyMCE 编辑器上传图片，不需要商品ID
    图片保存到 /static/images/goods/ 目录
    """
    method_decorators = [login_required]
    
    def post(self):
        """
        上传富文本编辑器图片
        @param image: 图片文件
        @return: 上传成功消息和图片URL
        """
        try:
            if 'image' not in request.files:
                return {'message': '未上传照片', 'status': 400}
            
            image = request.files['image']
            
            if image.filename == '':
                return {'message': '未选择照片', 'status': 400}
            
            if image and self.allowed_file(image.filename):
                filename = self.secure_filename(image.filename)
                upload_folder = current_app.config['UPLOAD_FOLDER']
                if not os.path.exists(upload_folder):
                    os.makedirs(upload_folder)
                
                image_path = os.path.join(upload_folder, filename)
                image.save(image_path)
                
                image_url = f'/static/images/goods/{filename}'
                
                return {'message': '图片上传成功', 'status': 200, 'url': image_url}
            else:
                return {'message': '照片格式无效 (支持 JPG、PNG、GIF、WebP 等格式)', 'status': 400}
        except Exception as e:
            print(f'富文本图片上传异常：{str(e)}')
            import traceback
            traceback.print_exc()
            return {'message': f'图片上传失败：{str(e)}', 'status': 500}
    
    def allowed_file(self, filename):
        return '.' in filename and filename.rsplit('.', 1)[1].lower() in current_app.config['ALLOWED_EXTENSIONS']
    
    def secure_filename(self, filename):
        """
        安全处理文件名，防止路径遍历攻击
        """
        return str(time()) + hashlib.md5(filename.encode()).hexdigest() + os.path.splitext(filename)[1]
