from django.urls import path
from . import views

urlpatterns = [
    path('analyze/', views.analyze_tasks, name='analyze_tasks'),
    path('suggest/', views.suggest_tasks, name='suggest_tasks'),
    path('<int:pk>/', views.TaskDetail.as_view(), name='task_detail'), # New URL pattern for deleting tasks
]
