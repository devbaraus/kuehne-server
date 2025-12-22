# Python
import factory
from factory.django import DjangoModelFactory
from shipping.models import Location, Shipment
from datetime import date, timedelta


class LocationFactory(DjangoModelFactory):
    class Meta:
        model = Location

    name = factory.Faker("company")
    type = factory.Iterator(["WAREHOUSE", "PORT", "AIRPORT"])
    city = factory.Faker("city")
    country = factory.Faker("country_code", representation="alpha-2")
    latitude = factory.Faker("pydecimal", left_digits=2, right_digits=6, positive=True)
    longitude = factory.Faker("pydecimal", left_digits=2, right_digits=6, positive=True)


class ShipmentFactory(DjangoModelFactory):
    class Meta:
        model = Shipment

    tracking_number = factory.Sequence(lambda n: f"TRK{n:08d}")
    order_number = factory.Sequence(lambda n: f"ORD{n:08d}")
    origin = factory.SubFactory(LocationFactory)
    destination = factory.SubFactory(LocationFactory)
    status = factory.Iterator(["PENDING", "IN_TRANSIT", "DELIVERED", "CANCELLED"])
    shipped_date = factory.LazyFunction(lambda: date.today())
    estimated_date = factory.LazyFunction(lambda: date.today() + timedelta(days=7))
    delivered_date = None
