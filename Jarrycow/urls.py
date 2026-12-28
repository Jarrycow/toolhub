"""Jarrycow 工具集路由。

新增子工具时在此挂载一行路由，前缀与该工具 apps.py 中
tool_info['url'] 保持一致即可，主网页会自动展示。
"""

from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path('admin/', admin.site.urls),

    # 主网页（工具集合入口，默认路由 /）
    path('', include('main.urls')),

    # —— 子工具列表（每行一个，前缀即工具访问路径）——
    path('todo/', include('todo.urls')),  # 待办清单
    path('exercises/', include('exercises.urls')),  # 健身动作图鉴
]
