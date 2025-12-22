from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated, DjangoModelPermissions

from shipping.models import Shipment, Location
from shipping.serializers import (
    ShipmentSerializer,
    LocationSerializer,
    ShipmentMutationSerializer,
)


class LocationViewSet(viewsets.ModelViewSet):
    model = Location
    serializer_class = LocationSerializer
    queryset = Location.objects.all()
    permission_classes = [IsAuthenticated, DjangoModelPermissions]
    filterset_fields = ["type"]
    search_fields = ["name", "city", "country"]


class ShipmentViewSet(viewsets.ModelViewSet):
    model = Shipment
    serializer_classes = {
        "default": ShipmentSerializer,
        "create": ShipmentMutationSerializer,
        "update": ShipmentMutationSerializer,
        "partial_update": ShipmentMutationSerializer,
    }
    queryset = Shipment.objects.all()
    permission_classes = [IsAuthenticated, DjangoModelPermissions]
    filterset_fields = ["status"]
    search_fields = [
        "origin__name",
        "origin__city",
        "origin__country",
        "destination__name",
        "destination__city",
        "destination__country",
        "tracking_number",
        "order_number",
    ]

    def get_serializer_class(self):
        return self.serializer_classes.get(
            self.action, self.serializer_classes["default"]
        )
