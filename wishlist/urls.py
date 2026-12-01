from django.urls import path
from . import views

urlpatterns = [
    path('', views.wishlist_list),
    path('toggle/', views.wishlist_toggle),
    path('ids/', views.wishlist_ids),
]
