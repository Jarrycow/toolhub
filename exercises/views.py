"""健身动作图鉴视图：列表（搜索/筛选/分页）+ 详情。

数据只读，全部来自 data.py 的进程内缓存，不经过数据库。
"""

from django.core.paginator import EmptyPage, PageNotAnInteger, Paginator
from django.http import Http404
from django.shortcuts import render

from . import labels
from .data import get_exercise, load_exercises, neighbors

PAGE_SIZE = 24


def _media_url(ex, field):
    """拼接静态前缀：JSON 里 image/gif_url 是相对数据集根的路径。"""
    return f"exercises/{ex[field]}"


def index(request):
    """动作列表：搜索 + 部位/器械筛选 + 分页。"""
    all_data = load_exercises()
    q = (request.GET.get('q') or '').strip()
    category = request.GET.get('category') or ''
    equipment = request.GET.get('equipment') or ''

    items = all_data
    if category:
        items = [x for x in items if x['category'] == category]
    if equipment:
        items = [x for x in items if x['equipment'] == equipment]
    if q:
        ql = q.lower()
        # 名字命中优先于中文说明命中
        items = sorted(
            [x for x in items
             if ql in x['name'].lower() or ql in x['instructions'].get('zh', '')],
            key=lambda x: ql not in x['name'].lower(),
        )

    # 分页
    paginator = Paginator(items, PAGE_SIZE)
    try:
        page = paginator.get_page(request.GET.get('page'))
    except (EmptyPage, PageNotAnInteger):
        raise Http404

    # 全量的筛选选项及计数（保持稳定，不随筛选联动）
    cat_count, eq_count = {}, {}
    for x in all_data:
        cat_count[x['category']] = cat_count.get(x['category'], 0) + 1
        eq_count[x['equipment']] = eq_count.get(x['equipment'], 0) + 1

    shown = [{
        'id': x['id'],
        'name': x['name'],
        'category': x['category'],
        'category_label': labels.category_label(x['category']),
        'equipment_label': labels.equipment_label(x['equipment']),
        'target': x['target'],
        'image': _media_url(x, 'image'),
        'gif': _media_url(x, 'gif_url'),
    } for x in page]

    context = {
        'shown': shown,
        'page': page,
        'total': len(all_data),
        'matched': len(items),
        'q': q,
        'category': category,
        'equipment': equipment,
        'categories': sorted(
            [{'value': k, 'label': labels.category_label(k), 'count': n}
             for k, n in cat_count.items()], key=lambda c: -c['count']),
        'equipments': sorted(
            [{'value': k, 'label': labels.equipment_label(k), 'count': n}
             for k, n in eq_count.items()], key=lambda e: -e['count']),
    }
    return render(request, 'exercises/index.html', context)


def detail(request, ex_id):
    """动作详情：动图 + 中文步骤 + 目标肌群 + 前后导航。"""
    ex = get_exercise(ex_id)
    if ex is None:
        raise Http404
    prev_ex, next_ex = neighbors(ex_id)

    context = {
        'ex': {
            'id': ex['id'],
            'name': ex['name'],
            'category_label': labels.category_label(ex['category']),
            'equipment_label': labels.equipment_label(ex['equipment']),
            'equipment': ex['equipment'],
            'target': ex['target'],
            'muscle_group': ex['muscle_group'],
            # 次要肌群中剔除与主要协同肌群重复的项，避免 triceps 重复展示
            'secondary_muscles': [m for m in ex['secondary_muscles']
                                   if m != ex['muscle_group']],
            'steps': ex.get('instruction_steps', {}).get('zh')
                     or ex['instructions'].get('zh', '').split('\n'),
            'image': _media_url(ex, 'image'),
            'gif': _media_url(ex, 'gif_url'),
            'attribution': ex['attribution'],
        },
        'prev': {'id': prev_ex['id'], 'name': prev_ex['name']} if prev_ex else None,
        'next': {'id': next_ex['id'], 'name': next_ex['name']} if next_ex else None,
    }
    return render(request, 'exercises/detail.html', context)
