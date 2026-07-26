from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import exception_handler

from inventory.services.order_service import (
    InsufficientStockError,
    OrderAlreadyCancelledError,
    OrderAlreadyCompletedError,
)
from inventory.services.purchase_order_service import PurchaseOrderAlreadyReceivedError

CONFLICT_ERRORS = (
    PurchaseOrderAlreadyReceivedError,
    OrderAlreadyCompletedError,
    OrderAlreadyCancelledError,
)


def service_exception_handler(exc, context):
    response = exception_handler(exc, context)
    if response is not None:
        return response

    if isinstance(exc, InsufficientStockError):
        return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)

    if isinstance(exc, CONFLICT_ERRORS):
        return Response({"detail": str(exc)}, status=status.HTTP_409_CONFLICT)

    return None
