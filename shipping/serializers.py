import uuid

from django.core.validators import MinValueValidator, MaxValueValidator
from rest_framework import serializers

from shipping.models import Shipment, Location


class LocationSerializer(serializers.ModelSerializer):
    latitude = serializers.DecimalField(
        max_digits=9,
        decimal_places=6,
        required=False,
        allow_null=True,
        validators=[
            MinValueValidator(-90, message="Latitude must be between -90 and 90"),
            MaxValueValidator(90, message="Latitude must be between -90 and 90"),
        ],
    )
    longitude = serializers.DecimalField(
        max_digits=9,
        decimal_places=6,
        required=False,
        allow_null=True,
        validators=[
            MinValueValidator(-180, message="Longitude must be between -180 and 180"),
            MaxValueValidator(180, message="Longitude must be between -180 and 180"),
        ],
    )

    class Meta:
        model = Location
        fields = ["id", "name", "type", "city", "country", "latitude", "longitude"]

    def validate_name(self, value):
        if not value or not value.strip():
            raise serializers.ValidationError("Name cannot be empty")
        return value.strip()

    def validate_city(self, value):
        if not value or not value.strip():
            raise serializers.ValidationError("City cannot be empty")
        return value.strip()

    def validate_country(self, value):
        if not value or len(value) != 2:
            raise serializers.ValidationError("Country must be a 2-character ISO code")
        if not value.isalpha():
            raise serializers.ValidationError("Country code must contain only letters")
        return value.upper()

    def validate_type(self, value):
        valid_types = [choice[0] for choice in Location.LOCATION_TYPES]
        if value not in valid_types:
            raise serializers.ValidationError(
                f"Invalid location type. Must be one of: {', '.join(valid_types)}"
            )
        return value


class LocationShortSerializer(serializers.ModelSerializer):
    class Meta:
        model = Location
        fields = ["id", "name", "city", "country"]


class ShipmentSerializer(serializers.ModelSerializer):
    origin = LocationShortSerializer(read_only=True)
    destination = LocationShortSerializer(read_only=True)

    class Meta:
        model = Shipment
        fields = [
            "id",
            "shipped_date",
            "delivered_date",
            "estimated_date",
            "order_number",
            "tracking_number",
            # "carrier",
            "status",
            "origin",
            "destination",
        ]


class ShipmentMutationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Shipment
        fields = [
            "id",
            "shipped_date",
            "delivered_date",
            "estimated_date",
            "order_number",
            "tracking_number",
            # "carrier",
            "status",
            "origin",
            "destination",
        ]
        read_only_fields = ["id", "tracking_number"]

    def validate_order_number(self, value):
        if not value or not value.strip():
            raise serializers.ValidationError("Order number cannot be empty")
        return value.strip().upper()

    def validate_status(self, value):
        valid_statuses = [choice[0] for choice in Shipment.STATUS_CHOICES]
        if value not in valid_statuses:
            raise serializers.ValidationError(
                f"Invalid status. Must be one of: {', '.join(valid_statuses)}"
            )
        return value

    def validate(self, attrs):
        shipped_date = attrs.get("shipped_date")
        delivered_date = attrs.get("delivered_date")
        estimated_date = attrs.get("estimated_date")
        origin = attrs.get("origin")
        destination = attrs.get("destination")
        status = attrs.get("status")

        if origin and destination and origin.id == destination.id:
            raise serializers.ValidationError(
                {"destination": "Origin and destination cannot be the same location"}
            )

        if shipped_date and delivered_date:
            if delivered_date < shipped_date:
                raise serializers.ValidationError(
                    {"delivered_date": "Delivery date cannot be before shipped date"}
                )

        if shipped_date and estimated_date:
            if estimated_date < shipped_date:
                raise serializers.ValidationError(
                    {
                        "estimated_date": "Estimated delivery date cannot be before shipped date"
                    }
                )

        if status == "DELIVERED" and not delivered_date:
            if not (self.instance and self.instance.delivered_date):
                raise serializers.ValidationError(
                    {
                        "delivered_date": "Delivered date is required when status is DELIVERED"
                    }
                )

        if status in ["IN_TRANSIT", "DELIVERED"] and not shipped_date:
            if not (self.instance and self.instance.shipped_date):
                raise serializers.ValidationError(
                    {
                        "shipped_date": "Shipped date is required when status is IN_TRANSIT or DELIVERED"
                    }
                )

        return attrs

    def create(self, validated_data):
        validated_data["tracking_number"] = str(uuid.uuid7()).replace("-", "").upper()
        return super().create(validated_data)
