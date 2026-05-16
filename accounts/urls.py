# accounts/urls.py
from django.urls import path
from . import views

app_name = 'accounts'

urlpatterns = [
    path('login/', views.request_code_view, name='login'),
    path('verify/', views.verify_code_view, name='verify_code'),
    path('register/name/', views.register_name_view, name='register_name'),
    path('logout/', views.UserLogoutView.as_view(), name='logout'),
]