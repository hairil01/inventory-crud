from django.test import TestCase

from inventory.models import (
    Category,
    Customer,
    InventoryHistory,
    Order,
    Product,
    Supplier,
)
from inventory.services.order_service import (
    InsufficientStockError,
    OrderAlreadyCancelledError,
    OrderAlreadyCompletedError,
    OrderService,
)


class OrderServiceTests(TestCase):
    def setUp(self):
        category = Category.objects.create(name="Keyboard")
        supplier = Supplier.objects.create(name="Logitech Malaysia")
        self.customer = Customer.objects.create(name="John", email="john@example.com")
        self.keyboard = Product.objects.create(
            name="Logitech K120",
            sku="K120",
            price="20.00",
            quantity=10,
            category=category,
            supplier=supplier,
        )
        self.mouse = Product.objects.create(
            name="Logitech MX Master 3",
            sku="MXM3",
            price="80.00",
            quantity=5,
            category=category,
            supplier=supplier,
        )
        self.monitor = Product.objects.create(
            name="Dell Monitor",
            sku="MON1",
            price="500.00",
            quantity=2,
            category=category,
            supplier=supplier,
        )

    def test_create_order_creates_order_and_items(self):
        order = OrderService.create_order(
            self.customer, [(self.keyboard, 1), (self.mouse, 2)]
        )

        self.assertEqual(order.items.count(), 2)
        self.assertEqual(order.status, Order.Status.PENDING)

    def test_create_order_fails_if_insufficient_stock(self):
        with self.assertRaises(InsufficientStockError):
            OrderService.create_order(self.customer, [(self.mouse, 100)])

        self.assertEqual(Order.objects.count(), 0)

    def test_complete_order_deducts_stock_and_creates_history(self):
        order = OrderService.create_order(
            self.customer, [(self.keyboard, 1), (self.mouse, 2)]
        )

        OrderService.complete_order(order)

        self.keyboard.refresh_from_db()
        self.mouse.refresh_from_db()
        order.refresh_from_db()
        self.assertEqual(self.keyboard.quantity, 9)
        self.assertEqual(self.mouse.quantity, 3)
        self.assertEqual(order.status, Order.Status.COMPLETED)
        reference = f"Order #{order.pk}"
        self.assertEqual(InventoryHistory.objects.filter(reference=reference).count(), 2)

    def test_complete_order_rolls_back_if_any_item_out_of_stock(self):
        order = OrderService.create_order(
            self.customer, [(self.keyboard, 1), (self.mouse, 2)]
        )
        # Stock changes between order creation and completion, making one item unavailable.
        self.monitor.quantity = 0
        self.monitor.save(update_fields=["quantity"])
        order.items.create(product=self.monitor, quantity=3)

        with self.assertRaises(InsufficientStockError):
            OrderService.complete_order(order)

        self.keyboard.refresh_from_db()
        self.mouse.refresh_from_db()
        self.monitor.refresh_from_db()
        order.refresh_from_db()
        self.assertEqual(self.keyboard.quantity, 10)
        self.assertEqual(self.mouse.quantity, 5)
        self.assertEqual(self.monitor.quantity, 0)
        self.assertEqual(order.status, Order.Status.PENDING)
        self.assertEqual(InventoryHistory.objects.count(), 0)

    def test_complete_order_fails_if_already_completed(self):
        order = OrderService.create_order(self.customer, [(self.keyboard, 1)])
        OrderService.complete_order(order)

        with self.assertRaises(OrderAlreadyCompletedError):
            OrderService.complete_order(order)

    def test_cancel_order_sets_status_cancelled(self):
        order = OrderService.create_order(self.customer, [(self.keyboard, 1)])

        OrderService.cancel_order(order)

        order.refresh_from_db()
        self.assertEqual(order.status, Order.Status.CANCELLED)

    def test_cancel_order_fails_if_already_completed(self):
        order = OrderService.create_order(self.customer, [(self.keyboard, 1)])
        OrderService.complete_order(order)

        with self.assertRaises(OrderAlreadyCompletedError):
            OrderService.cancel_order(order)

    def test_cancel_order_fails_if_already_cancelled(self):
        order = OrderService.create_order(self.customer, [(self.keyboard, 1)])
        OrderService.cancel_order(order)

        with self.assertRaises(OrderAlreadyCancelledError):
            OrderService.cancel_order(order)
