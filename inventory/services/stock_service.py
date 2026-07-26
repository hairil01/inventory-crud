from django.db import transaction

from inventory.models import InventoryHistory, Product


class InsufficientStockError(Exception):
    pass


class StockService:
    @staticmethod
    @transaction.atomic
    def stock_in(product: Product, quantity: int, reference: str = "") -> InventoryHistory:
        product.quantity += quantity
        product.save(update_fields=["quantity"])
        return InventoryHistory.objects.create(
            product=product,
            quantity=quantity,
            movement_type=InventoryHistory.MovementType.STOCK_IN,
            reference=reference,
        )

    @staticmethod
    @transaction.atomic
    def stock_out(product: Product, quantity: int, reference: str = "") -> InventoryHistory:
        if quantity > product.quantity:
            raise InsufficientStockError(
                f"Cannot deduct {quantity} units from {product} — only {product.quantity} in stock."
            )
        product.quantity -= quantity
        product.save(update_fields=["quantity"])
        return InventoryHistory.objects.create(
            product=product,
            quantity=-quantity,
            movement_type=InventoryHistory.MovementType.STOCK_OUT,
            reference=reference,
        )
