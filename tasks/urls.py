from django.urls import path
from . import views

urlpatterns = [
    path('tasks/', views.task_list, name='task_list'),
    path('create/', views.add_view,name='task_create'),
    path('update/<int:pk>/', views.edit_view,name='task_update'),
    path('delete/<int:pk>/', views.delete_view,name='task_delete'),
]