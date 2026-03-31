from flask import Blueprint
from flask_restful import Api
goods_classify_bp = Blueprint('goods_classify', __name__, url_prefix='/goods_classify')

attribute_bp = Blueprint('attribute', __name__, url_prefix='/attribute')
api = Api(goods_classify_bp)
api_attribute = Api(attribute_bp)

goods_bp = Blueprint('goods', __name__, url_prefix='/goods')
api_goods = Api(goods_bp, serve_challenge_on_401=False)



from .views import (
    AddGoodsClassify,
    GoodsClassifyList,
    DeleteGoodsClassify,
    UpdateGoodsClassify,
    AttributeResource,
    AttributeDeleteResource,
    AttributeUpdateResource,
    GoodsListResource,
    GoodsAddResource,
    GoodsDeleteResource,
    GoodsUpdateResource,
    GoodsDetailResource,
    GoodsToggleStatusResource,
    GoodsBatchResource,
    GoodsUploadImagesResource,
    GoodsDeleteImageResource,
    GoodsAttributeListResource,
    GoodsAttributeLinkResource,
    GoodsAttributeBatchResource,
    GoodsDetailImageListResource,
    GoodsDetailImageUploadResource,
    GoodsDetailImageDeleteResource,
    GoodsDetailImageSortResource,
    EditorImageUploadResource,
)


api.add_resource(AddGoodsClassify, '/add/')
api.add_resource(GoodsClassifyList, '/list/')
api.add_resource(DeleteGoodsClassify, '/delete/<int:classify_id>/')
api.add_resource(UpdateGoodsClassify, '/update/<int:classify_id>/')
api_attribute.add_resource(AttributeResource, '/<int:classify_id>/')
api_attribute.add_resource(AttributeDeleteResource, '/<int:classify_id>/<int:attribute_id>/')
api_attribute.add_resource(AttributeUpdateResource, '/<int:classify_id>/<int:attribute_id>/')
api_goods.add_resource(GoodsListResource, '/list/')
api_goods.add_resource(GoodsAddResource, '/add/')
api_goods.add_resource(GoodsDeleteResource, '/delete/<int:goods_id>/')
api_goods.add_resource(GoodsUpdateResource, '/update/<int:goods_id>/')
api_goods.add_resource(GoodsToggleStatusResource, '/toggle_status/<int:goods_id>/')
api_goods.add_resource(GoodsDetailResource, '/detail/<int:goods_id>/')
api_goods.add_resource(GoodsBatchResource, '/batch/')
api_goods.add_resource(GoodsUploadImagesResource, '/images/<int:goods_id>/')
api_goods.add_resource(GoodsDeleteImageResource, '/images/delete/<int:goods_id>/')
api_goods.add_resource(GoodsAttributeListResource, '/attributes/<int:goods_id>/')
api_goods.add_resource(GoodsAttributeLinkResource, '/attributes/<int:goods_id>/<int:attribute_id>/')
api_goods.add_resource(GoodsAttributeBatchResource, '/attributes/batch/<int:goods_id>/')
api_goods.add_resource(GoodsDetailImageListResource, '/detail_images/<int:goods_id>/')
api_goods.add_resource(GoodsDetailImageUploadResource, '/detail_images/upload/<int:goods_id>/')
api_goods.add_resource(GoodsDetailImageDeleteResource, '/detail_images/delete/<int:goods_id>/<int:image_id>/')
api_goods.add_resource(GoodsDetailImageSortResource, '/detail_images/sort/<int:goods_id>/')
api_goods.add_resource(EditorImageUploadResource, '/editor/upload_image/')
