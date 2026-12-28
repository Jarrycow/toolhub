"""数据集加载层。

数据源：dataset/exercises-dataset/data/exercises.json（1,324 条，约 16MB）。
工具为只读浏览，不写库；进程内缓存一次，0.1s 级加载，后续请求零开销。
数据集更新（重新下载覆盖）后需重启服务生效。
"""

import json
from functools import lru_cache

from django.conf import settings


@lru_cache(maxsize=1)
def load_exercises():
    """全量加载动作列表，按 id 稳定排序。"""
    path = settings.EXERCISES_DATASET_DIR / 'data' / 'exercises.json'
    with open(path, encoding='utf-8') as f:
        data = json.load(f)
    return sorted(data, key=lambda x: x['id'])


@lru_cache(maxsize=None)
def get_exercise(ex_id):
    """按 id 取单条记录，不存在返回 None。"""
    for ex in load_exercises():
        if ex['id'] == ex_id:
            return ex
    return None


def neighbors(ex_id):
    """给定 id 的前一条/后一条（按 id 排序），用于详情页上/下一个导航。"""
    items = load_exercises()
    for i, ex in enumerate(items):
        if ex['id'] == ex_id:
            return (items[i - 1] if i > 0 else None,
                    items[i + 1] if i < len(items) - 1 else None)
    return None, None
