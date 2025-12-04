from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('students/', views.student_list, name='student_list'),
    path('check-in-out/', views.check_in_out, name='check_in_out'),
    path('reports/', views.reports, name='reports'),
]

