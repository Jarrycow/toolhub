from django.urls import path

from . import views

app_name = 'todo'

urlpatterns = [
    # 待办清单主页；前缀 /todo/ 由 Jarrycow/urls.py 挂载
    path('', views.index, name='index'),
    path('toggle/<int:pk>/', views.toggle, name='toggle'),
    path('delete/<int:pk>/', views.delete, name='delete'),
]
