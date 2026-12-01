from django.urls import path
from . import views

urlpatterns = [
    path('', views.create_order),
    path('verify-payment/', views.verify_payment),
    path('my-orders/', views.my_orders),
    path('admin/', views.all_orders),
    path('<int:pk>/', views.order_detail),
    path('<int:pk>/status/', views.update_order_status),
]
