"""
插入测试数据到 t_goods 表的脚本
"""
from flask_shop_1 import db
from flask_shop_1.models import Goods, GoodsClassify
from Config import config_map
from flask import Flask

def insert_test_goods():
    """
    插入测试商品数据
    """
    # 创建Flask应用
    app = Flask(__name__)
    config_class = config_map.get('development')
    app.config.from_object(config_class)
    db.init_app(app)
    
    with app.app_context():
        # 先检查是否有商品分类数据
        classifies = GoodsClassify.query.all()
        print(f"当前商品分类数量: {len(classifies)}")
        
        # 如果没有分类数据，先创建一些基础分类
        if len(classifies) == 0:
            print("没有商品分类数据，先创建基础分类...")
            create_basic_classifies()
            classifies = GoodsClassify.query.all()
        
        # 获取三级分类
        level3_classifies = [c for c in classifies if c.level == 3]
        
        if len(level3_classifies) == 0:
            print("没有三级分类数据，无法插入商品！")
            return
        
        # 测试商品数据
        test_goods_data = [
            {
                'name': '华为Mate 60 Pro智能手机',
                'price': 6999.00,
                'number': 500,
                'introduction': '华为旗舰手机，搭载麒麟9000S芯片，支持卫星通话，鸿蒙4.0系统，超可靠玄武架构，全焦段超清影像。',
                'big_img': '/static/images/goods/huawei_mate60_big.jpg',
                'small_img': '/static/images/goods/huawei_mate60_small.jpg',
                'state': '1',
                'is_promote': '1',
                'hot_number': 100,
                'hot': 999
            },
            {
                'name': '苹果iPhone 15 Pro Max',
                'price': 9999.00,
                'number': 300,
                'introduction': '苹果最新旗舰手机，A17 Pro芯片，钛金属设计，专业级摄像系统，支持USB-C接口。',
                'big_img': '/static/images/goods/iphone15_big.jpg',
                'small_img': '/static/images/goods/iphone15_small.jpg',
                'state': '1',
                'is_promote': '1',
                'hot_number': 150,
                'hot': 888
            },
            {
                'name': '小米14 Ultra旗舰手机',
                'price': 5999.00,
                'number': 800,
                'introduction': '小米影像旗舰，徕卡专业光学镜头，骁龙8 Gen3处理器，小米龙铠架构，90W快充。',
                'big_img': '/static/images/goods/xiaomi14_big.jpg',
                'small_img': '/static/images/goods/xiaomi14_small.jpg',
                'state': '1',
                'is_promote': '0',
                'hot_number': 0,
                'hot': 777
            },
            {
                'name': 'OPPO Find X7 Ultra',
                'price': 5499.00,
                'number': 400,
                'introduction': 'OPPO旗舰手机，双潜望长焦镜头，哈苏影像系统，天玑9300处理器，超级闪充。',
                'big_img': '/static/images/goods/oppo_findx7_big.jpg',
                'small_img': '/static/images/goods/oppo_findx7_small.jpg',
                'state': '2',
                'is_promote': '0',
                'hot_number': 0,
                'hot': 666
            },
            {
                'name': 'vivo X100 Pro',
                'price': 4999.00,
                'number': 600,
                'introduction': 'vivo影像旗舰，蔡司T*镀膜，天玑9300处理器，蓝海续航系统，OriginOS 4。',
                'big_img': '/static/images/goods/vivo_x100_big.jpg',
                'small_img': '/static/images/goods/vivo_x100_small.jpg',
                'state': '0',
                'is_promote': '0',
                'hot_number': 0,
                'hot': 555
            },
            {
                'name': '三星Galaxy S24 Ultra',
                'price': 9699.00,
                'number': 250,
                'introduction': '三星旗舰手机，骁龙8 Gen3处理器，Galaxy AI智能助手，S Pen手写笔，钛金属边框。',
                'big_img': '/static/images/goods/samsung_s24_big.jpg',
                'small_img': '/static/images/goods/samsung_s24_small.jpg',
                'state': '1',
                'is_promote': '1',
                'hot_number': 80,
                'hot': 444
            },
            {
                'name': '荣耀Magic6 Pro',
                'price': 5199.00,
                'number': 450,
                'introduction': '荣耀旗舰手机，青海湖电池技术，骁龙8 Gen3处理器，鹰眼相机系统，MagicOS 8.0。',
                'big_img': '/static/images/goods/honor_magic6_big.jpg',
                'small_img': '/static/images/goods/honor_magic6_small.jpg',
                'state': '1',
                'is_promote': '0',
                'hot_number': 0,
                'hot': 333
            },
            {
                'name': '一加12 Pro',
                'price': 4299.00,
                'number': 350,
                'introduction': '一加旗舰手机，哈苏影像系统，骁龙8 Gen3处理器，100W超级闪充，2K东方屏。',
                'big_img': '/static/images/goods/oneplus12_big.jpg',
                'small_img': '/static/images/goods/oneplus12_small.jpg',
                'state': '2',
                'is_promote': '1',
                'hot_number': 60,
                'hot': 222
            },
            {
                'name': '真我GT5 Pro',
                'price': 3299.00,
                'number': 700,
                'introduction': '真我旗舰手机，骁龙8 Gen3处理器，240W满级秒充，觉醒光环，GT模式5.0。',
                'big_img': '/static/images/goods/realme_gt5_big.jpg',
                'small_img': '/static/images/goods/realme_gt5_small.jpg',
                'state': '1',
                'is_promote': '0',
                'hot_number': 0,
                'hot': 111
            },
            {
                'name': '红魔9 Pro游戏手机',
                'price': 4799.00,
                'number': 200,
                'introduction': '专业游戏手机，骁龙8 Gen3处理器，ICE 13.0魔冷散热系统，165W魔闪快充，红魔姬Mora。',
                'big_img': '/static/images/goods/redmagic9_big.jpg',
                'small_img': '/static/images/goods/redmagic9_small.jpg',
                'state': '1',
                'is_promote': '1',
                'hot_number': 50,
                'hot': 99
            }
        ]
        
        # 插入商品数据
        inserted_count = 0
        for i, goods_data in enumerate(test_goods_data):
            # 检查商品是否已存在
            existing = Goods.query.filter_by(name=goods_data['name']).first()
            if existing:
                print(f"商品 '{goods_data['name']}' 已存在，跳过...")
                continue
            
            # 随机选择一个三级分类
            classify = level3_classifies[i % len(level3_classifies)]
            
            # 获取一级和二级分类
            cid_three = classify.id
            cid_two = classify.pid
            cid_one = None
            if cid_two:
                parent = GoodsClassify.query.get(cid_two)
                if parent:
                    cid_one = parent.pid
            
            # 创建商品对象
            goods = Goods(
                name=goods_data['name'],
                price=goods_data['price'],
                number=goods_data['number'],
                introduction=goods_data['introduction'],
                big_img=goods_data['big_img'],
                small_img=goods_data['small_img'],
                state=goods_data['state'],
                is_promote=goods_data['is_promote'],
                hot_number=goods_data['hot_number'],
                hot=goods_data['hot'],
                cid_one=cid_one,
                cid_two=cid_two,
                cid_three=cid_three
            )
            
            db.session.add(goods)
            inserted_count += 1
            print(f"添加商品: {goods_data['name']}")
        
        # 提交事务
        try:
            db.session.commit()
            print(f"\n成功插入 {inserted_count} 条商品数据！")
        except Exception as e:
            db.session.rollback()
            print(f"插入数据失败: {e}")
        
        # 显示当前商品总数
        total = Goods.query.count()
        print(f"当前商品总数: {total}")


def create_basic_classifies():
    """
    创建基础商品分类数据
    """
    # 一级分类
    classify1 = GoodsClassify(name='手机数码', level=1, pid=None)
    db.session.add(classify1)
    db.session.flush()  # 获取ID
    
    # 二级分类
    classify2_1 = GoodsClassify(name='手机通讯', level=2, pid=classify1.id)
    classify2_2 = GoodsClassify(name='手机配件', level=2, pid=classify1.id)
    db.session.add_all([classify2_1, classify2_2])
    db.session.flush()
    
    # 三级分类
    classify3_1 = GoodsClassify(name='智能手机', level=3, pid=classify2_1.id)
    classify3_2 = GoodsClassify(name='游戏手机', level=3, pid=classify2_1.id)
    classify3_3 = GoodsClassify(name='老人机', level=3, pid=classify2_1.id)
    classify3_4 = GoodsClassify(name='手机壳', level=3, pid=classify2_2.id)
    classify3_5 = GoodsClassify(name='充电器', level=3, pid=classify2_2.id)
    db.session.add_all([classify3_1, classify3_2, classify3_3, classify3_4, classify3_5])
    
    db.session.commit()
    print("基础分类数据创建成功！")


if __name__ == '__main__':
    insert_test_goods()
