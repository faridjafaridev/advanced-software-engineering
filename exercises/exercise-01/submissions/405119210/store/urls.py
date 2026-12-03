from django.urls import path

from . import views

app_name = 'store'

urlpatterns = [
    path('', views.shoe_list, name='shoe_list'),
    path('shoe/<int:pk>/', views.shoe_detail, name='shoe_detail'),
    path('cart/', views.cart_detail, name='cart_detail'),
    path('cart/add/<int:pk>/', views.add_to_cart, name='add_to_cart'),
    path('cart/update/<str:key>/', views.update_cart, name='update_cart'),
    path('cart/remove/<str:key>/', views.remove_from_cart, name='remove_from_cart'),
    path('checkout/', views.checkout, name='checkout'),
    path('order/<int:pk>/', views.order_success, name='order_success'),
    path('sell/', views.sell_shoe, name='sell_shoe'),
    path('sell/edit/<int:pk>/', views.edit_shoe, name='edit_shoe'),
    path('sell/delete/<int:pk>/', views.delete_shoe, name='delete_shoe'),
    path('sales/', views.sales_list, name='sales_list'),
]
