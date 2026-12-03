from django.contrib import admin

from .models import Category, Order, OrderItem, Shoe


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('id', 'name')
    search_fields = ('name',)


@admin.register(Shoe)
class ShoeAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'brand', 'category', 'price', 'stock')
    list_filter = ('category', 'brand')
    search_fields = ('name', 'brand')


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ('shoe', 'size', 'quantity', 'price')


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'customer_name', 'phone', 'total_price', 'created_at')
    search_fields = ('customer_name', 'phone')
    inlines = [OrderItemInline]
