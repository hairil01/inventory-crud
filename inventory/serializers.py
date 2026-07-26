from django.db import transaction
from rest_framework import serializers

from inventory.models import (
    Category,
    Customer,
    InventoryHistory,
    Order,
    OrderItem,
    Product,
    PurchaseOrder,
    PurchaseOrderItem,
    Supplier,
)
from inventory.services.order_service import OrderService


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "name"]


class SupplierSerializer(serializers.ModelSerializer):
    class Meta:
        model = Supplier
        fields = ["id", "name", "phone"]


class CustomerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Customer
        fields = ["id", "name", "email"]


class ProductSerializer(serializers.ModelSerializer):
    category_name = serializers.SlugRelatedField(source="category", slug_field="name", read_only=True)
    supplier_name = serializers.SlugRelatedField(source="supplier", slug_field="name", read_only=True)

    class Meta:
        model = Product
        fields = [
            "id",
            "name",
            "sku",
            "price",
            "quantity",
            "category",
            "category_name",
            "supplier",
            "supplier_name",
        ]
        read_only_fields = ["quantity"]


class PurchaseOrderItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = PurchaseOrderItem
        fields = ["id", "product", "quantity"]


class PurchaseOrderSerializer(serializers.ModelSerializer):
    items = PurchaseOrderItemSerializer(many=True)

    class Meta:
        model = PurchaseOrder
        fields = ["id", "supplier", "status", "created_at", "items"]
        read_only_fields = ["status", "created_at"]

    @transaction.atomic
    def create(self, validated_data):
        items_data = validated_data.pop("items")
        purchase_order = PurchaseOrder.objects.create(**validated_data)
        PurchaseOrderItem.objects.bulk_create(
            PurchaseOrderItem(purchase_order=purchase_order, **item_data)
            for item_data in items_data
        )
        return purchase_order


class OrderItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderItem
        fields = ["id", "product", "quantity"]


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True)

    class Meta:
        model = Order
        fields = ["id", "customer", "status", "created_at", "items"]
        read_only_fields = ["status", "created_at"]

    def create(self, validated_data):
        items_data = validated_data.pop("items")
        items = [(item["product"], item["quantity"]) for item in items_data]
        return OrderService.create_order(validated_data["customer"], items)


class InventoryHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = InventoryHistory
        fields = ["id", "product", "quantity", "movement_type", "reference", "created_at"]
