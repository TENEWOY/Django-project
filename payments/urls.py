from django.urls import path
from . import views

urlpatterns = [
    # Главная страница с каталогом товаров
    path('', views.home_page, name='home'),
    
    # Страница товара с кнопкой "Купить"
    path('item/<int:id>/', views.item_page, name='item_detail'),
    
    # API для получения Stripe Session ID
    path('buy/<int:id>/', views.buy_item, name='buy_item'),
    
    # Страница заказа
    path('order/<int:id>/', views.order_page, name='order_detail'),
    
    # API для оплаты заказа
    path('buy/order/<int:id>/', views.buy_order, name='buy_order'),
    
    # Страницы результата оплаты
    path('success/', views.success_page, name='payment_success'),
    path('cancel/', views.cancel_page, name='payment_cancel'),
]