from django.db import transaction

from inventory.models import Customer, Order, OrderItem, Product
from inventory.services.stock_service import InsufficientStockError, StockService

__all__ = [
    "InsufficientStockError",
    "OrderAlreadyCancelledError",
    "OrderAlreadyCompletedError",
    "OrderService",
]


class OrderAlreadyCompletedError(Exception):
    pass


class OrderAlreadyCancelledError(Exception):
    pass


class OrderService:
    @staticmethod
    @transaction.atomic
    def create_order(customer: Customer, items: list[tuple[Product, int]]) -> Order:
        for product, quantity in items:
            if quantity > product.quantity:
                raise InsufficientStockError(
                    f"Cannot order {quantity} units of {product} — only {product.quantity} in stock."
                )

        order = Order.objects.create(customer=customer)
        OrderItem.objects.bulk_create(
            OrderItem(order=order, product=product, quantity=quantity)
            for product, quantity in items
        )
        return order

    @staticmethod
    @transaction.atomic
    def complete_order(order: Order) -> Order:
        if order.status == Order.Status.COMPLETED:
            raise OrderAlreadyCompletedError(f"{order} has already been completed.")
        if order.status == Order.Status.CANCELLED:
            raise OrderAlreadyCancelledError(f"{order} has been cancelled.")

        reference = f"Order #{order.pk}"
        for item in order.items.select_related("product"):
            StockService.stock_out(item.product, item.quantity, reference=reference)

        order.status = Order.Status.COMPLETED
        order.save(update_fields=["status"])
        return order

    @staticmethod
    @transaction.atomic
    def cancel_order(order: Order) -> Order:
        if order.status == Order.Status.COMPLETED:
            raise OrderAlreadyCompletedError(f"{order} has already been completed.")
        if order.status == Order.Status.CANCELLED:
            raise OrderAlreadyCancelledError(f"{order} has already been cancelled.")

        order.status = Order.Status.CANCELLED
        order.save(update_fields=["status"])
        return order
