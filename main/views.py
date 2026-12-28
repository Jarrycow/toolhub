"""主网页视图：自动收集并展示所有子工具。

新增子工具的流程：
    1. `python manage.py startapp <名字>`
    2. 在 app 的 apps.py 配置类上定义 `tool_info`（见 todo/apps.py）
    3. settings.py 的 INSTALLED_APPS 注册一行
    4. Jarrycow/urls.py 挂载该工具路由，前缀与 tool_info['url'] 一致
主网页与导航栏会自动出现该工具，无需改动 main 的任何代码。
"""

from django.apps import apps
from django.shortcuts import render


def get_tools():
    """遍历所有已注册 app，收集带 tool_info 的子工具。"""
    tools = []
    for config in apps.get_app_configs():
        info = getattr(config, 'tool_info', None)
        if info:
            tools.append(dict(info))
    # order 越小越靠前，未配置则排最后
    tools.sort(key=lambda t: t.get('order', 99))
    return tools


def index(request):
    """主网页：工具集合入口。"""
    return render(request, 'main/index.html', {'tools': get_tools()})
