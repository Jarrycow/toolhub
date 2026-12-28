from django.urls import path

from . import views

app_name = 'main'

urlpatterns = [
    # 主网页（默认路由）
    path('', views.index, name='index'),
]
