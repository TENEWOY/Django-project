from django.db import models

class Item(models.Model):
    name = models.CharField(max_length=255, verbose_name="Название")
    description = models.TextField(verbose_name="Описание")
    price = models.IntegerField(help_text="Цена в копейках", verbose_name="Цена")

    def __str__(self):
        return self.name
    
    class Meta:
        verbose_name = "Товар"
        verbose_name_plural = "Товары"
    
class Order(models.Model):
    items = models.ManyToManyField(Item, related_name="orders", verbose_name="Товары")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")

    def total_amount(self):
        return sum(item.price for item in self.items.all())

    def __str__(self):
        return f"Заказ №{self.id}"
    
    class Meta:
        verbose_name = "Заказ"
        verbose_name_plural = "Заказы"
