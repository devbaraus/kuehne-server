from rest_framework import routers

from shipping.views import ShipmentViewSet, LocationViewSet

router = routers.SimpleRouter()

router.register(r'shipments', ShipmentViewSet, basename='shipment')
router.register(r'locations', LocationViewSet, basename='location')

urlpatterns = router.urls
