from django.apps import AppConfig


class ExercisesConfig(AppConfig):
    """健身动作图鉴：数据来自 dataset/exercises-dataset（只读，不建模型）。"""

    name = 'exercises'
    verbose_name = '健身动作图鉴'

    # —— 子工具自描述信息：主网页与导航栏自动收集展示 ——
    # url 须与 Jarrycow/urls.py 中的挂载前缀保持一致
    tool_info = {
        'title': '健身动作图鉴',
        'description': '1324 个健身动作：动图演示、部位/器械筛选、中文分步说明',
        'icon': '💪',
        'color': '#ef6c00',
        'url': '/exercises/',
        'order': 20,
    }
