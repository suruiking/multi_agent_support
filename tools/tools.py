import json
from langchain_core.tools import tool

# 内存数据（替代数据库）
ORDERS = {
    "ORD001": {
        "status": "已发货",
        "product": "智能手表 Pro",
        "price": 1299,
        "shipping": "顺丰快递",
        "tracking": "SF1234567890",
        "estimated_delivery": "2024-12-20"
    },
    "ORD002": {
        "status": "处理中",
        "product": "无线耳机 Max",
        "price": 899,
        "shipping": "待发货",
        "tracking": None,
        "estimated_delivery": "2024-12-22"
    },
    "ORD003": {
        "status": "已完成",
        "product": "便携充电宝",
        "price": 199,
        "shipping": "已签收",
        "tracking": "YT9876543210",
        "estimated_delivery": "2024-12-15"
    }
}

PRODUCTS = [
    {"name": "智能手表 Pro", "price": 1299, "features": ["心率监测", "GPS定位", "防水50米", "7天续航"], "rating": 4.8},
    {"name": "无线耳机 Max", "price": 899, "features": ["主动降噪", "40小时续航", "蓝牙5.3", "通话降噪"], "rating": 4.6},
    {"name": "便携充电宝", "price": 199, "features": ["20000mAh", "快充支持", "双USB输出", "LED显示"], "rating": 4.5},
    {"name": "智能音箱", "price": 499, "features": ["语音控制", "多房间音频", "智能家居联动", "Hi-Fi音质"], "rating": 4.7},
]

FAQS = {
    "连接问题": "请尝试以下步骤：1) 重启设备 2) 检查蓝牙是否开启 3) 删除配对记录后重新配对 4) 确保设备电量充足",
    "充电问题": "建议使用原装充电器，检查充电线是否损坏。如果问题持续，可能需要更换电池或送修。",
    "软件更新": "打开设备对应的APP，进入设置-关于-检查更新，按提示操作即可完成更新。",
    "退货政策": "我们支持7天无理由退货，30天内有质量问题可换货。请保留好购买凭证和完整包装。",
}


@tool
def query_order(order_id: str) -> str:
    """查询订单信息

    Args:
        order_id: 订单号，格式如 ORD001

    Returns:
        订单详情的 JSON 字符串
    """
    order = ORDERS.get(order_id.upper())
    if order:
        return json.dumps({"order_id": order_id.upper(), **order}, ensure_ascii=False, indent=2)
    return f"未找到订单 {order_id}"


@tool
def track_shipping(tracking_number: str) -> str:
    """查询物流信息

    Args:
        tracking_number: 物流单号

    Returns:
        物流状态信息
    """
    for oid, order in ORDERS.items():
        if order.get("tracking") == tracking_number:
            return f"{order['shipping']} {tracking_number}: 订单状态 - {order['status']}"
    
    # 前缀兜底
    if tracking_number.startswith("SF"):
        return f"顺丰快递 {tracking_number}: 包裹已到达配送站，预计今日送达"
    elif tracking_number.startswith("YT"):
        return f"圆通快递 {tracking_number}: 已签收"
    return f"未找到物流信息 {tracking_number}"


@tool
def search_product(keyword: str) -> str:
    """搜索产品信息

    Args:
        keyword: 产品关键词

    Returns:
        匹配产品的信息
    """
    results = [
        {"name": p["name"], "price": f"¥{p['price']}", "features": p["features"], "rating": f"{p['rating']}分"}
        for p in PRODUCTS if keyword in p["name"]
    ]
    if results:
        return json.dumps(results, ensure_ascii=False, indent=2)
    return f"未找到包含 '{keyword}' 的产品"


@tool
def get_product_recommendations(budget: int, category: str = "全部") -> str:
    """根据预算推荐产品

    Args:
        budget: 预算金额
        category: 产品类别（可选）

    Returns:
        推荐产品列表
    """
    results = [
        {"name": p["name"], "price": f"¥{p['price']}", "rating": p["rating"]}
        for p in sorted(PRODUCTS, key=lambda x: x["rating"], reverse=True)
        if p["price"] <= budget
    ][:3]
    
    if results:
        return json.dumps(results, ensure_ascii=False, indent=2)
    return f"在预算 ¥{budget} 内暂无推荐产品"


@tool
def search_faq(problem_type: str) -> str:
    """搜索常见问题解答

    Args:
        problem_type: 问题类型关键词

    Returns:
        相关 FAQ 答案
    """
    for key, answer in FAQS.items():
        if problem_type in key or key in problem_type:
            return f"【{key}】\n{answer}"
    return "未找到相关FAQ，建议联系人工客服获取更多帮助。"