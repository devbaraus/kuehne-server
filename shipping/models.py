from auditlog.registry import auditlog
from django.contrib.auth.models import AbstractUser
from django.db import models
from django_softdelete.models import SoftDeleteModel


class BaseModel(SoftDeleteModel):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class User(AbstractUser):
    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["username"]
    email = models.EmailField(unique=True)


class Location(BaseModel):
    LOCATION_TYPES = [
        ("WAREHOUSE", "Warehouse"),
        ("PORT", "Port"),
        ("AIRPORT", "Airport"),
    ]
    name = models.CharField(max_length=150)
    type = models.CharField(max_length=20, choices=LOCATION_TYPES)
    city = models.CharField(max_length=100)
    country = models.CharField(max_length=2)
    latitude = models.DecimalField(
        max_digits=9, decimal_places=6, null=True, blank=True
    )
    longitude = models.DecimalField(
        max_digits=9, decimal_places=6, null=True, blank=True
    )

    def __str__(self):
        return f"{self.name} ({self.city})"

    class Meta:
        db_table = "locations"
        verbose_name = "Location"
        verbose_name_plural = "Locations"
        ordering = ["name"]


class Shipment(BaseModel):
    STATUS_CHOICES = [
        ("PENDING", "Pending"),
        ("IN_TRANSIT", "In Transit"),
        ("DELIVERED", "Delivered"),
        ("CANCELLED", "Cancelled"),
    ]
    shipped_date = models.DateField(null=True, blank=True)
    delivered_date = models.DateField(null=True, blank=True)
    estimated_date = models.DateField(null=True, blank=True)
    tracking_number = models.CharField(max_length=50, unique=True)
    order_number = models.CharField(max_length=50)
    origin = models.ForeignKey(
        Location, on_delete=models.PROTECT, related_name="outgoing"
    )
    destination = models.ForeignKey(
        Location, on_delete=models.PROTECT, related_name="incoming"
    )
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="PENDING")

    class Meta:
        db_table = "shipments"
        verbose_name = "Shipment"
        verbose_name_plural = "Shipments"
        ordering = ["-id"]


auditlog.register(Location)
auditlog.register(Shipment)
