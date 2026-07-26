from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from inventory.models import (
    Category,
    Customer,
    InventoryHistory,
    Order,
    Product,
    PurchaseOrder,
    Supplier,
)
from inventory.serializers import (
    CategorySerializer,
    CustomerSerializer,
    InventoryHistorySerializer,
    OrderSerializer,
    ProductSerializer,
    PurchaseOrderSerializer,
    SupplierSerializer,
)
from inventory.services.order_service import OrderService
from inventory.services.purchase_order_service import PurchaseOrderService


class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer


class SupplierViewSet(viewsets.ModelViewSet):
    queryset = Supplier.objects.all()
    serializer_class = SupplierSerializer


class CustomerViewSet(viewsets.ModelViewSet):
    queryset = Customer.objects.all()
    serializer_class = CustomerSerializer


class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.select_related("category", "supplier").all()
    serializer_class = ProductSerializer


class PurchaseOrderViewSet(viewsets.ModelViewSet):
    queryset = PurchaseOrder.objects.prefetch_related("items").all()
    serializer_class = PurchaseOrderSerializer

    @action(detail=True, methods=["post"])
    def receive(self, request, pk=None):
        purchase_order = self.get_object()
        PurchaseOrderService.receive(purchase_order)
        return Response(self.get_serializer(purchase_order).data)


class OrderViewSet(viewsets.ModelViewSet):
    queryset = Order.objects.prefetch_related("items").all()
    serializer_class = OrderSerializer

    @action(detail=True, methods=["post"])
    def complete(self, request, pk=None):
        order = self.get_object()
        OrderService.complete_order(order)
        return Response(self.get_serializer(order).data)

    @action(detail=True, methods=["post"])
    def cancel(self, request, pk=None):
        order = self.get_object()
        OrderService.cancel_order(order)
        return Response(self.get_serializer(order).data)


class InventoryHistoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = InventoryHistory.objects.select_related("product").all()
    serializer_class = InventoryHistorySerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        product_id = self.request.query_params.get("product")
        if product_id is not None:
            queryset = queryset.filter(product_id=product_id)
        return queryset
