from rest_framework.routers import DefaultRouter

from inventory.views import (
    CategoryViewSet,
    CustomerViewSet,
    InventoryHistoryViewSet,
    OrderViewSet,
    ProductViewSet,
    PurchaseOrderViewSet,
    SupplierViewSet,
)

router = DefaultRouter()
router.register("categories", CategoryViewSet)
router.register("suppliers", SupplierViewSet)
router.register("customers", CustomerViewSet)
router.register("products", ProductViewSet)
router.register("purchase-orders", PurchaseOrderViewSet)
router.register("orders", OrderViewSet)
router.register("inventory-history", InventoryHistoryViewSet, basename="inventoryhistory")

urlpatterns = router.urls
