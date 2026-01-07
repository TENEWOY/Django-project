from django.contrib import admin
from .models import Item, Order

# Админка для товаров
@admin.register(Item)
class ItemAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "price_in_rubles")
    list_filter = ("price",)
    search_fields = ("name", "description")
    
    def price_in_rubles(self, obj):
        # Показываем цену
        return f"{obj.price / 100:.0f} ₽"
    price_in_rubles.short_description = "Цена"

# Админка для заказов
@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "created_at", "get_total_price", "items_count")
    filter_horizontal = ("items",) 
    
    def get_total_price(self, obj):
        return f"{obj.total_amount() / 100:.0f} ₽"
    get_total_price.short_description = "Общая сумма"
    
    def items_count(self, obj):
        return obj.items.count()
    items_count.short_description = "Кол-во товаров"
