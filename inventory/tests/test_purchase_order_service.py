from django.test import TestCase

from inventory.models import (
    Category,
    InventoryHistory,
    Product,
    PurchaseOrder,
    PurchaseOrderItem,
    Supplier,
)
from inventory.services.purchase_order_service import (
    PurchaseOrderAlreadyReceivedError,
    PurchaseOrderService,
)


class PurchaseOrderServiceTests(TestCase):
    def setUp(self):
        category = Category.objects.create(name="Keyboard")
        self.supplier = Supplier.objects.create(name="Logitech Malaysia")
        self.keyboard = Product.objects.create(
            name="Logitech K120",
            sku="K120",
            price="20.00",
            quantity=20,
            category=category,
            supplier=self.supplier,
        )
        self.mouse = Product.objects.create(
            name="Logitech MX Master 3",
            sku="MXM3",
            price="80.00",
            quantity=5,
            category=category,
            supplier=self.supplier,
        )
        self.po = PurchaseOrder.objects.create(supplier=self.supplier)
        PurchaseOrderItem.objects.create(purchase_order=self.po, product=self.keyboard, quantity=100)
        PurchaseOrderItem.objects.create(purchase_order=self.po, product=self.mouse, quantity=50)

    def test_receive_increases_quantity_for_all_items(self):
        PurchaseOrderService.receive(self.po)

        self.keyboard.refresh_from_db()
        self.mouse.refresh_from_db()
        self.assertEqual(self.keyboard.quantity, 120)
        self.assertEqual(self.mouse.quantity, 55)

    def test_receive_creates_history_record_per_item(self):
        PurchaseOrderService.receive(self.po)

        self.assertEqual(InventoryHistory.objects.count(), 2)
        reference = f"PO #{self.po.pk}"
        self.assertTrue(InventoryHistory.objects.filter(reference=reference).exists())

    def test_receive_updates_status_to_received(self):
        PurchaseOrderService.receive(self.po)

        self.po.refresh_from_db()
        self.assertEqual(self.po.status, PurchaseOrder.Status.RECEIVED)

    def test_receive_fails_if_already_received(self):
        PurchaseOrderService.receive(self.po)

        with self.assertRaises(PurchaseOrderAlreadyReceivedError):
            PurchaseOrderService.receive(self.po)
