from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from . import views

urlpatterns = [
    path('register/', views.register),
    path('login/', views.login),
    path('me/', views.me),
    path('token/refresh/', TokenRefreshView.as_view()),
    path('users/', views.list_users),
    path('users/<int:pk>/role/', views.update_role),
]
