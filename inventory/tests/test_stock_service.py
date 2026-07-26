from django.test import TestCase

from inventory.models import Category, InventoryHistory, Product, Supplier
from inventory.services.stock_service import InsufficientStockError, StockService


class StockServiceTests(TestCase):
    def setUp(self):
        category = Category.objects.create(name="Keyboard")
        supplier = Supplier.objects.create(name="Logitech Malaysia")
        self.product = Product.objects.create(
            name="Logitech K120",
            sku="K120",
            price="20.00",
            quantity=20,
            category=category,
            supplier=supplier,
        )

    def test_stock_in_increases_quantity(self):
        StockService.stock_in(self.product, 100, reference="PO #1")

        self.product.refresh_from_db()
        self.assertEqual(self.product.quantity, 120)

    def test_stock_in_creates_history_record(self):
        history = StockService.stock_in(self.product, 100, reference="PO #1")

        self.assertEqual(InventoryHistory.objects.count(), 1)
        self.assertEqual(history.product, self.product)
        self.assertEqual(history.quantity, 100)
        self.assertEqual(history.movement_type, InventoryHistory.MovementType.STOCK_IN)
        self.assertEqual(history.reference, "PO #1")

    def test_stock_out_decreases_quantity(self):
        StockService.stock_out(self.product, 5, reference="Order #1")

        self.product.refresh_from_db()
        self.assertEqual(self.product.quantity, 15)

    def test_stock_out_creates_history_record(self):
        history = StockService.stock_out(self.product, 5, reference="Order #1")

        self.assertEqual(InventoryHistory.objects.count(), 1)
        self.assertEqual(history.quantity, -5)
        self.assertEqual(history.movement_type, InventoryHistory.MovementType.STOCK_OUT)

    def test_stock_out_fails_cleanly_if_insufficient_stock(self):
        with self.assertRaises(InsufficientStockError):
            StockService.stock_out(self.product, 999, reference="Order #2")

        self.product.refresh_from_db()
        self.assertEqual(self.product.quantity, 20)
        self.assertEqual(InventoryHistory.objects.count(), 0)
