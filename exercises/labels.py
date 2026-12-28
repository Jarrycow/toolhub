"""英文枚举值的中文标签映射（分类 / 器械 / 正文部位）。

数据源为英文枚举（data/exercises.json），映射供筛选下拉与展示使用；
future: 如数据集新增枚举值，未收录的键将回退显示英文原文。
"""

CATEGORY_LABELS = {
    'back': '背部',
    'cardio': '有氧',
    'chest': '胸部',
    'lower arms': '前臂',
    'lower legs': '小腿',
    'neck': '颈部',
    'shoulders': '肩部',
    'upper arms': '上臂',
    'upper legs': '大腿',
    'waist': '腰腹',
}

EQUIPMENT_LABELS = {
    'assisted': '辅助器械',
    'band': '弹力带',
    'barbell': '杠铃',
    'body weight': '自重',
    'bosu ball': '波速球',
    'cable': '绳索/龙门架',
    'dumbbell': '哑铃',
    'elliptical machine': '椭圆机',
    'ez barbell': 'EZ 杠铃',
    'hammer': '悍马器械',
    'kettlebell': '壶铃',
    'leverage machine': '杠杆器械',
    'medicine ball': '药球',
    'olympic barbell': '奥林匹克杠铃',
    'resistance band': '阻力带',
    'roller': '滚轴',
    'rope': '粗绳',
    'skierg machine': '滑雪机',
    'sled machine': '雪橇机',
    'smith machine': '史密斯机',
    'stability ball': '稳定球',
    'stationary bike': '固定单车',
    'stepmill machine': '爬楼机',
    'tire': '轮胎',
    'trap bar': '六角杠铃',
    'upper body ergometer': '上肢功率车',
    'weighted': '负重',
    'wheel roller': '健腹轮',
}


def category_label(value):
    """分类英文值 → 中文，未收录回退原值。"""
    return CATEGORY_LABELS.get(value, value)


def equipment_label(value):
    """器械英文值 → 中文，未收录回退原值。"""
    return EQUIPMENT_LABELS.get(value, value)
