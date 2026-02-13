from django.urls import path
from . import views

urlpatterns = [
    path('', views.home_view, name='home'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('exam/', views.exam_view, name='exam'),
    path('exam-finished/', views.exam_finished_view, name='exam_finished'),

    # ✅ THIS LINE MUST EXIST
    path('generate-certificate/', views.generate_certificate, name='generate_certificate'),

    path('admin-page/', views.admin_view, name='admin_page'),
]


