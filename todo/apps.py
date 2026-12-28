from django.apps import AppConfig


class TodoConfig(AppConfig):
    """待办清单。"""

    name = 'todo'
    verbose_name = '待办清单'

    # —— 子工具自描述信息：主网页与导航栏自动收集展示 ——
    # url 须与 Jarrycow/urls.py 中的挂载前缀保持一致
    tool_info = {
        'title': '待办清单',
        'description': '快速记录与管理待办事项，支持勾选完成与删除',
        'icon': '✅',
        'color': '#0f9d58',
        'url': '/todo/',
        'order': 10,
    }
