# -*- coding: utf-8 -*-
"""
测试数据生成脚本
用于生成电商后台数据分析所需的测试数据

生成的数据包括：
- 团队数据 (Team)
- 用户数据 (User)
- 商品分类数据 (GoodsClassify)
- 属性数据 (Attribute)
- 商品数据 (Goods)
- 商品属性关联数据 (GoodsAttribute)
- 订单数据 (Order)
- 订单详情数据 (OrderDetail)
- 快递数据 (Express)
"""

import os
import sys
import random
from datetime import datetime, timedelta
from faker import Faker

# 添加项目根目录到系统路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from flask_shop_1 import db
from flask_shop_1.models import (
    Team, User, Menu, GoodsClassify, Attribute, GoodsAttribute,
    Goods, Order, OrderDetail, OrderItem, Express, TeamInvite, GoodsDetailImage
)
from Config import config_map
from flask import Flask

# 创建 Faker 实例，支持中文
fake = Faker('zh_CN')

# 配置参数
NUM_TEAMS = 5
NUM_USERS = 50
NUM_GOODS_CATEGORIES_L1 = 8
NUM_GOODS_CATEGORIES_L2 = 24
NUM_GOODS_CATEGORIES_L3 = 80
NUM_ATTRIBUTES = 200
NUM_GOODS = 200
NUM_ORDERS = 500
NUM_GOODS_DETAIL_IMAGES = 300

# 地址列表（用于订单地址）
ADDRESSES = [
    "北京市朝阳区建国路88号",
    "上海市浦东新区陆家嘴环路1000号",
    "广州市天河区珠江新城华夏路30号",
    "深圳市南山区科技园南区高新南一道",
    "杭州市西湖区文三路269号",
    "成都市武侯区人民南路四段1号",
    "武汉市江汉区解放大道688号",
    "南京市鼓楼区中山北路30号",
    "西安市雁塔区高新路25号",
    "重庆市渝中区解放碑步行街",
    "天津市和平区南京路189号",
    "苏州市姑苏区观前街100号",
    "青岛市市南区香港中路100号",
    "大连市中山区人民路88号",
    "厦门市思明区鹭江道268号",
]

# 快递公司列表
EXPRESS_COMPANIES = [
    "顺丰速运", "中通快递", "圆通速递", "韵达快递", "申通快递",
    "百世快递", "极兔速递", "邮政EMS", "京东物流", "德邦快递"
]

# 一级分类名称
CATEGORY_L1_NAMES = [
    "手机数码", "电脑办公", "家用电器", "服饰鞋包",
    "美妆个护", "食品生鲜", "家居家装", "运动户外"
]

# 二级分类映射
CATEGORY_L2_MAPPING = {
    "手机数码": ["手机", "平板电脑", "智能手表", "耳机音箱"],
    "电脑办公": ["笔记本电脑", "台式电脑", "显示器", "办公设备"],
    "家用电器": ["大家电", "厨房电器", "生活电器", "个护电器"],
    "服饰鞋包": ["男装", "女装", "运动服饰", "鞋靴箱包"],
    "美妆个护": ["面部护肤", "彩妆香水", "个人护理", "美容仪器"],
    "食品生鲜": ["休闲零食", "生鲜水果", "酒水饮料", "营养保健"],
    "家居家装": ["家具", "家纺", "灯具", "家装建材"],
    "运动户外": ["运动装备", "户外装备", "健身器材", "体育用品"]
}

# 三级分类映射
CATEGORY_L3_MAPPING = {
    "手机": ["智能手机", "老人机", "游戏手机", "折叠屏手机"],
    "平板电脑": ["iPad", "安卓平板", "学习平板", "商务平板"],
    "智能手表": ["运动手表", "智能手环", "儿童手表", "健康手表"],
    "耳机音箱": ["无线耳机", "有线耳机", "蓝牙音箱", "智能音箱"],
    "笔记本电脑": ["游戏本", "轻薄本", "商务本", "全能本"],
    "台式电脑": ["游戏主机", "办公主机", "设计主机", "迷你主机"],
    "显示器": ["电竞显示器", "办公显示器", "专业显示器", "便携显示器"],
    "办公设备": ["打印机", "扫描仪", "投影仪", "碎纸机"],
    "大家电": ["空调", "冰箱", "洗衣机", "电视机"],
    "厨房电器": ["电饭煲", "微波炉", "烤箱", "破壁机"],
    "生活电器": ["吸尘器", "扫地机器人", "空气净化器", "加湿器"],
    "个护电器": ["吹风机", "电动牙刷", "剃须刀", "卷发棒"],
    "男装": ["T恤", "衬衫", "夹克", "西装"],
    "女装": ["连衣裙", "半身裙", "针织衫", "风衣"],
    "运动服饰": ["运动T恤", "运动裤", "运动外套", "瑜伽服"],
    "鞋靴箱包": ["运动鞋", "休闲鞋", "皮鞋", "双肩包"],
    "面部护肤": ["洁面", "爽肤水", "精华", "面霜"],
    "彩妆香水": ["口红", "粉底", "眼影", "香水"],
    "个人护理": ["洗发水", "沐浴露", "身体乳", "护手霜"],
    "美容仪器": ["洁面仪", "美容仪", "脱毛仪", "导入仪"],
    "休闲零食": ["坚果", "饼干", "糖果", "巧克力"],
    "生鲜水果": ["水果", "蔬菜", "肉类", "海鲜"],
    "酒水饮料": ["白酒", "红酒", "啤酒", "饮料"],
    "营养保健": ["维生素", "蛋白粉", "益生菌", "鱼油"],
    "家具": ["沙发", "床", "衣柜", "餐桌"],
    "家纺": ["床品套件", "被子", "枕头", "毛巾"],
    "灯具": ["台灯", "吊灯", "吸顶灯", "落地灯"],
    "家装建材": ["地板", "瓷砖", "涂料", "五金"],
    "运动装备": ["篮球", "足球", "羽毛球", "乒乓球"],
    "户外装备": ["帐篷", "睡袋", "登山包", "户外服装"],
    "健身器材": ["跑步机", "哑铃", "瑜伽垫", "动感单车"],
    "体育用品": ["运动护具", "运动服饰", "运动配件", "运动器材"]
}

# 属性名称模板
ATTRIBUTE_NAMES = {
    "颜色": ["黑色", "白色", "红色", "蓝色", "绿色", "金色", "银色", "粉色", "紫色", "灰色"],
    "尺寸": ["S", "M", "L", "XL", "XXL", "均码"],
    "容量": ["64GB", "128GB", "256GB", "512GB", "1TB"],
    "材质": ["棉", "涤纶", "丝绸", "羊毛", "真皮", "PU皮", "金属", "塑料"],
    "品牌": ["品牌A", "品牌B", "品牌C", "品牌D", "品牌E"],
    "产地": ["国产", "进口", "日本", "韩国", "美国", "德国"],
    "重量": ["轻量款", "标准款", "加厚款"],
    "版本": ["标准版", "豪华版", "旗舰版", "青春版"],
}


def create_app():
    """
    创建Flask应用实例
    @return: Flask应用实例
    """
    app = Flask(__name__)
    app.config.from_object(config_map['development'])
    db.init_app(app)
    return app


def generate_teams():
    """
    生成团队数据
    @return: 团队对象列表
    """
    print("正在生成团队数据...")
    teams = []
    team_names = ["技术部", "运营部", "市场部", "客服部", "销售部"]
    
    for i in range(NUM_TEAMS):
        team = Team(
            name=team_names[i],
            description=fake.sentence(nb_words=10)
        )
        db.session.add(team)
        teams.append(team)
    
    db.session.commit()
    print(f"已生成 {len(teams)} 个团队")
    return teams


def generate_users(teams):
    """
    生成用户数据
    @param teams: 团队对象列表
    @return: 用户对象列表
    """
    print("正在生成用户数据...")
    users = []
    
    # 创建一个超级管理员
    admin = User(
        username="admin",
        nick_name="超级管理员",
        phone="13800138000",
        email="admin@example.com",
        level=0,
        team_id=teams[0].id
    )
    admin.password = "admin123"
    db.session.add(admin)
    users.append(admin)
    
    # 生成普通用户
    for i in range(NUM_USERS - 1):
        user = User(
            username=fake.user_name() + str(i),
            nick_name=fake.name(),
            phone=fake.phone_number(),
            email=fake.email(),
            level=random.randint(1, 3),
            team_id=random.choice(teams).id
        )
        user.password = "123456"
        db.session.add(user)
        users.append(user)
    
    db.session.commit()
    print(f"已生成 {len(users)} 个用户")
    return users


def generate_goods_categories():
    """
    生成商品分类数据
    @return: 三级分类对象列表
    """
    print("正在生成商品分类数据...")
    categories_l3 = []
    
    for l1_name in CATEGORY_L1_NAMES:
        # 创建一级分类
        cat_l1 = GoodsClassify(name=l1_name, level=1, pid=None)
        db.session.add(cat_l1)
        db.session.flush()
        
        # 创建二级分类
        for l2_name in CATEGORY_L2_MAPPING.get(l1_name, []):
            # 二级分类名称加上一级分类前缀确保唯一
            unique_l2_name = f"{l1_name[:2]}_{l2_name}"
            cat_l2 = GoodsClassify(name=unique_l2_name, level=2, pid=cat_l1.id)
            db.session.add(cat_l2)
            db.session.flush()
            
            # 创建三级分类
            for l3_name in CATEGORY_L3_MAPPING.get(l2_name, []):
                # 三级分类名称加上二级分类前缀确保唯一
                unique_l3_name = f"{l2_name[:2]}_{l3_name}"
                cat_l3 = GoodsClassify(name=unique_l3_name, level=3, pid=cat_l2.id)
                db.session.add(cat_l3)
                categories_l3.append(cat_l3)
    
    db.session.commit()
    print(f"已生成 {len(categories_l3)} 个三级分类")
    return categories_l3


def generate_attributes(categories_l3):
    """
    生成属性数据
    @param categories_l3: 三级分类对象列表
    @return: 属性对象列表
    """
    print("正在生成属性数据...")
    attributes = []
    
    attr_types = ['static', 'dynamic']
    
    for cat in categories_l3:
        # 每个三级分类生成2-4个属性
        num_attrs = random.randint(2, 4)
        attr_keys = random.sample(list(ATTRIBUTE_NAMES.keys()), min(num_attrs, len(ATTRIBUTE_NAMES)))
        
        for attr_key in attr_keys:
            attr = Attribute(
                name=f"{cat.name}_{attr_key}",
                value=','.join(random.sample(ATTRIBUTE_NAMES[attr_key], min(3, len(ATTRIBUTE_NAMES[attr_key])))),
                _type=random.choice(attr_types),
                classify_id=cat.id
            )
            db.session.add(attr)
            attributes.append(attr)
    
    db.session.commit()
    print(f"已生成 {len(attributes)} 个属性")
    return attributes


def generate_goods(categories_l3, teams, attributes):
    """
    生成商品数据
    @param categories_l3: 三级分类对象列表
    @param teams: 团队对象列表
    @param attributes: 属性对象列表
    @return: 商品对象列表
    """
    print("正在生成商品数据...")
    goods_list = []
    
    # 商品名称模板
    goods_adjectives = ["新款", "热销", "爆款", "精品", "高端", "时尚", "经典", "限量"]
    goods_features = ["超薄", "大容量", "智能", "静音", "节能", "防水", "便携", "多功能"]
    
    for i in range(NUM_GOODS):
        cat = random.choice(categories_l3)
        team = random.choice(teams)
        
        # 获取该分类的父级分类ID
        cat_l2 = GoodsClassify.query.get(cat.pid)
        cat_l1 = GoodsClassify.query.get(cat_l2.pid) if cat_l2 else None
        
        # 生成商品名称
        adj = random.choice(goods_adjectives)
        feature = random.choice(goods_features)
        goods_name = f"{adj}{feature}{cat.name}{fake.word()}"
        
        # 生成价格（根据分类调整价格范围）
        if cat_l1 and cat_l1.name in ["手机数码", "电脑办公", "家用电器"]:
            price = round(random.uniform(1000, 10000), 2)
        elif cat_l1 and cat_l1.name in ["服饰鞋包", "美妆个护"]:
            price = round(random.uniform(50, 2000), 2)
        else:
            price = round(random.uniform(10, 500), 2)
        
        # 促销价格
        is_promote = random.choice(['0', '1'])
        promote_price = round(price * random.uniform(0.6, 0.9), 2) if is_promote == '1' else 0.0
        
        # 促销时间
        promote_start = datetime.now() - timedelta(days=random.randint(1, 30))
        promote_end = promote_start + timedelta(days=random.randint(7, 30))
        
        goods = Goods(
            name=goods_name,
            price=price,
            number=random.randint(0, 1000),
            introduction=fake.text(max_nb_chars=500),
            big_img=f"/static/images/goods/goods_{random.randint(1, 10)}.jpg",
            small_img=f"/static/images/goods/goods_{random.randint(1, 10)}_small.jpg",
            state=random.choice(['0', '1', '2']),
            is_promote=is_promote,
            promote_price=promote_price,
            promote_start_time=promote_start if is_promote == '1' else None,
            promote_end_time=promote_end if is_promote == '1' else None,
            hot_number=random.randint(0, 10000),
            hot=random.randint(0, 1000),
            cid_one=cat_l1.id if cat_l1 else None,
            cid_two=cat_l2.id if cat_l2 else None,
            cid_three=cat.id,
            team_id=team.id
        )
        db.session.add(goods)
        db.session.flush()
        
        # 为商品关联属性
        cat_attrs = [attr for attr in attributes if attr.classify_id == cat.id]
        for attr in random.sample(cat_attrs, min(len(cat_attrs), 3)):
            goods_attr = GoodsAttribute(
                goods_id=goods.id,
                attribute_id=attr.id,
                attr_value=random.choice(attr.value.split(',')) if attr.value else None,
                is_active=True
            )
            db.session.add(goods_attr)
        
        goods_list.append(goods)
    
    db.session.commit()
    print(f"已生成 {len(goods_list)} 个商品")
    return goods_list


def generate_orders(users, goods_list, teams):
    """
    生成订单数据
    @param users: 用户对象列表
    @param goods_list: 商品对象列表
    @param teams: 团队对象列表
    @return: 订单对象列表
    """
    print("正在生成订单数据...")
    orders = []
    order_details = []
    order_items = []
    expresses = []
    
    # 订单状态分布（模拟真实场景）
    status_weights = {
        '0': 10,  # 待支付
        '1': 15,  # 待发货
        '2': 20,  # 待收货
        '3': 10,  # 待评价
        '4': 30,  # 已完成
        '5': 5,   # 退单中
        '6': 3,   # 退单成功
        '7': 2,   # 货已退回
        '8': 5,   # 送货中
    }
    
    status_list = list(status_weights.keys())
    weights = list(status_weights.values())
    
    # 发票类型分布
    fapiao_types = ['0', '1', '2']
    
    for i in range(NUM_ORDERS):
        user = random.choice(users)
        team = random.choice(teams)
        
        # 生成订单号（时间戳 + 随机数）
        order_time = datetime.now() - timedelta(days=random.randint(1, 365))
        order_no = f"{order_time.strftime('%Y%m%d%H%M%S')}{random.randint(100000, 999999)}"
        
        # 随机选择1-5个商品
        selected_goods = random.sample(goods_list, random.randint(1, 5))
        
        # 计算订单总金额和商品数量
        total_price = 0
        total_number = 0
        order_goods_details = []
        
        for goods in selected_goods:
            number = random.randint(1, 5)
            price = goods.promote_price if goods.is_promote == '1' and goods.promote_price > 0 else goods.price
            item_total = round(price * number, 2)
            
            total_price += item_total
            total_number += number
            
            order_goods_details.append({
                'goods': goods,
                'number': number,
                'price': price,
                'total_price': item_total
            })
        
        # 随机选择订单状态
        status = random.choices(status_list, weights=weights, k=1)[0]
        
        # 根据状态设置时间
        pay_time = None
        send_time = None
        receive_time = None
        comment_time = None
        cancel_time = None
        
        if status in ['1', '2', '3', '4', '5', '6', '7', '8']:
            pay_time = order_time + timedelta(hours=random.randint(1, 24))
        if status in ['2', '3', '4', '5', '6', '7', '8']:
            send_time = pay_time + timedelta(days=random.randint(1, 3)) if pay_time else None
        if status in ['3', '4', '5', '6', '7']:
            receive_time = send_time + timedelta(days=random.randint(1, 7)) if send_time else None
        if status in ['4']:
            comment_time = receive_time + timedelta(days=random.randint(1, 7)) if receive_time else None
        if status in ['5', '6', '7']:
            cancel_time = receive_time + timedelta(days=random.randint(1, 3)) if receive_time else None
        
        order = Order(
            user_id=user.id,
            order_no=order_no,
            number=total_number,
            total_price=round(total_price, 2),
            status=status,
            create_time=order_time,
            pay_time=pay_time,
            send_time=send_time,
            receive_time=receive_time,
            comment_time=comment_time,
            cancel_time=cancel_time,
            fapiao_type=random.choice(fapiao_types),
            fapiao_content=fake.sentence(nb_words=5) if random.random() > 0.5 else None,
            address=random.choice(ADDRESSES),
            team_id=team.id
        )
        db.session.add(order)
        db.session.flush()
        
        # 创建订单详情(OrderDetail)和订单商品(OrderItem) - 两者都需要生成
        for detail in order_goods_details:
            # OrderDetail
            order_detail = OrderDetail(
                order_id=order.id,
                goods_id=detail['goods'].id,
                number=detail['number'],
                price=detail['price'],
                total_price=detail['total_price']
            )
            db.session.add(order_detail)
            order_details.append(order_detail)
            
            # OrderItem - 数据分析API使用此表
            order_item = OrderItem(
                order_id=order.id,
                goods_id=detail['goods'].id,
                number=detail['number'],
                price=detail['price'],
                total_price=detail['total_price'],
                create_time=order_time,
                update_time=order_time
            )
            db.session.add(order_item)
            order_items.append(order_item)
        
        # 为已发货的订单创建快递信息
        if status in ['2', '3', '4', '5', '6', '7', '8'] and send_time:
            express = Express(
                order_id=order.id,
                content=f'[\n{{"time": "{send_time.strftime("%Y-%m-%d %H:%M:%S")}", "context": "快件已发出"}},\n{{"time": "{(send_time + timedelta(hours=2)).strftime("%Y-%m-%d %H:%M:%S")}", "context": "快件已到达{fake.city()}转运中心"}},\n{{"time": "{(send_time + timedelta(hours=6)).strftime("%Y-%m-%d %H:%M:%S")}", "context": "快件正在派送中"}}\n]',
                express_no=f"SF{random.randint(1000000000, 9999999999)}",
                express_name=random.choice(EXPRESS_COMPANIES),
                update_time=send_time
            )
            db.session.add(express)
            expresses.append(express)
        
        orders.append(order)
    
    db.session.commit()
    print(f"已生成 {len(orders)} 个订单")
    print(f"已生成 {len(order_details)} 个订单详情(OrderDetail)")
    print(f"已生成 {len(order_items)} 个订单商品(OrderItem)")
    print(f"已生成 {len(expresses)} 个快递信息")
    return orders


def generate_team_invites(users, teams):
    """
    生成团队邀请数据
    @param users: 用户对象列表
    @param teams: 团队对象列表
    @return: 邀请对象列表
    """
    print("正在生成团队邀请数据...")
    invites = []
    
    for i in range(50):
        inviter = random.choice(users)
        invitee = random.choice([u for u in users if u.id != inviter.id])
        team = random.choice(teams)
        
        invite = TeamInvite(
            invite_type=random.choice([1, 2]),
            status=random.choice([0, 1, 2]),
            inviter_id=inviter.id,
            invitee_id=invitee.id,
            team_id=team.id,
            invite_level=random.randint(1, 3),
            message=fake.sentence(nb_words=10)
        )
        db.session.add(invite)
        invites.append(invite)
    
    db.session.commit()
    print(f"已生成 {len(invites)} 个团队邀请")
    return invites


def generate_goods_detail_images(goods_list):
    """
    生成商品详情图片数据
    @param goods_list: 商品对象列表
    @return: 详情图片对象列表
    """
    print("正在生成商品详情图片数据...")
    detail_images = []
    
    for goods in random.sample(goods_list, min(NUM_GOODS_DETAIL_IMAGES, len(goods_list))):
        # 每个商品1-5张详情图
        for j in range(random.randint(1, 5)):
            image = GoodsDetailImage(
                goods_id=goods.id,
                image_url=f"/static/images/goods/detail_{random.randint(1, 20)}.jpg",
                sort_order=j
            )
            db.session.add(image)
            detail_images.append(image)
    
    db.session.commit()
    print(f"已生成 {len(detail_images)} 个商品详情图片")
    return detail_images


def main():
    """
    主函数：生成所有测试数据
    """
    print("=" * 50)
    print("开始生成测试数据...")
    print("=" * 50)
    
    # 创建应用上下文
    app = create_app()
    with app.app_context():
        # 清空现有数据（注意：这会删除所有数据！）
        print("\n警告：即将清空现有数据...")
        confirm = input("是否继续？(yes/no): ")
        if confirm.lower() != 'yes':
            print("已取消操作")
            return
        
        # 删除所有数据（按外键依赖顺序）
        print("\n正在清空现有数据...")
        # 临时禁用外键检查
        db.session.execute(db.text('SET FOREIGN_KEY_CHECKS = 0'))
        db.session.commit()
        
        db.session.query(Express).delete()
        db.session.query(OrderDetail).delete()
        db.session.query(OrderItem).delete()
        db.session.query(Order).delete()
        db.session.query(GoodsAttribute).delete()
        db.session.query(GoodsDetailImage).delete()
        db.session.query(Goods).delete()
        db.session.query(Attribute).delete()
        db.session.query(GoodsClassify).delete()
        db.session.query(TeamInvite).delete()
        db.session.query(User).delete()
        db.session.query(Team).delete()
        db.session.commit()
        
        # 重新启用外键检查
        db.session.execute(db.text('SET FOREIGN_KEY_CHECKS = 1'))
        db.session.commit()
        print("现有数据已清空")
        
        # 生成新数据
        print("\n" + "=" * 50)
        print("开始生成新数据...")
        print("=" * 50 + "\n")
        
        teams = generate_teams()
        users = generate_users(teams)
        categories_l3 = generate_goods_categories()
        attributes = generate_attributes(categories_l3)
        goods_list = generate_goods(categories_l3, teams, attributes)
        orders = generate_orders(users, goods_list, teams)
        invites = generate_team_invites(users, teams)
        detail_images = generate_goods_detail_images(goods_list)
        
        print("\n" + "=" * 50)
        print("测试数据生成完成！")
        print("=" * 50)
        print(f"\n数据统计：")
        print(f"  - 团队数量: {NUM_TEAMS}")
        print(f"  - 用户数量: {NUM_USERS}")
        print(f"  - 商品分类数量: {len(categories_l3)} (三级分类)")
        print(f"  - 属性数量: 约 {len(Attribute.query.all())}")
        print(f"  - 商品数量: {NUM_GOODS}")
        print(f"  - 订单数量: {NUM_ORDERS}")
        print(f"  - 团队邀请数量: 50")
        print(f"  - 商品详情图片数量: 约 {len(detail_images)}")


if __name__ == '__main__':
    main()
