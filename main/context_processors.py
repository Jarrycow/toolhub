"""让所有模板都能拿到工具列表，用于渲染导航栏。"""

from .views import get_tools


def tools(request):
    return {'all_tools': get_tools()}
