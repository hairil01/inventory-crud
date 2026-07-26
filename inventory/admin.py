from django.contrib import admin

from .models import (
    Category,
    Customer,
    InventoryHistory,
    Product,
    PurchaseOrder,
    PurchaseOrderItem,
    Supplier,
)


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("id", "name")
    search_fields = ("name",)


@admin.register(Supplier)
class SupplierAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "phone")
    search_fields = ("name",)


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "email")
    search_fields = ("name", "email")


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "sku", "price", "quantity", "category", "supplier")
    list_filter = ("category", "supplier")
    search_fields = ("name", "sku")


class PurchaseOrderItemInline(admin.TabularInline):
    model = PurchaseOrderItem
    extra = 1


@admin.register(PurchaseOrder)
class PurchaseOrderAdmin(admin.ModelAdmin):
    list_display = ("id", "supplier", "status", "created_at")
    list_filter = ("status", "supplier")
    inlines = (PurchaseOrderItemInline,)


@admin.register(InventoryHistory)
class InventoryHistoryAdmin(admin.ModelAdmin):
    list_display = ("id", "product", "quantity", "movement_type", "reference", "created_at")
    list_filter = ("movement_type",)
    search_fields = ("product__name", "reference")
