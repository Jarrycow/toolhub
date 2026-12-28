from django.urls import path

from . import views

app_name = 'exercises'

urlpatterns = [
    # 动作列表；前缀 /exercises/ 由 Jarrycow/urls.py 挂载
    path('', views.index, name='index'),
    # 动作详情，如 /exercises/0001/
    path('<str:ex_id>/', views.detail, name='detail'),
]
