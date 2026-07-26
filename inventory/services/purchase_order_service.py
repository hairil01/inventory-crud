from django.db import transaction

from inventory.models import PurchaseOrder
from inventory.services.stock_service import StockService


class PurchaseOrderAlreadyReceivedError(Exception):
    pass


class PurchaseOrderService:
    @staticmethod
    @transaction.atomic
    def receive(purchase_order: PurchaseOrder) -> PurchaseOrder:
        if purchase_order.status == PurchaseOrder.Status.RECEIVED:
            raise PurchaseOrderAlreadyReceivedError(
                f"{purchase_order} has already been received."
            )

        reference = f"PO #{purchase_order.pk}"
        for item in purchase_order.items.select_related("product"):
            StockService.stock_in(item.product, item.quantity, reference=reference)

        purchase_order.status = PurchaseOrder.Status.RECEIVED
        purchase_order.save(update_fields=["status"])
        return purchase_order
