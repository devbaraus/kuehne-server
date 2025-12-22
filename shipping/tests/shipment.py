from django.urls import reverse
from django.test import TestCase
from django.contrib.auth.models import Group
from django.core.management import call_command
from rest_framework.test import APIClient
from shipping.factories import ShipmentFactory, LocationFactory
from shipping.models import Shipment, User
from datetime import date, timedelta


class ShipmentIntegrationTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("setup_roles")

    def setUp(self):
        self.client = APIClient()
        self.anon_client = APIClient()
        self.user = User.objects.create_superuser(
            email="tester@example.com",
            username="tester",
            password="password123",
        )
        self.client.force_authenticate(user=self.user)
        self.origin = LocationFactory()
        self.destination = LocationFactory()

    def _client_for_role(self, role_name):
        user = User.objects.create_user(
            email=f"{role_name}@example.com",
            username=f"{role_name}",
            password="password123",
        )
        group = Group.objects.get(name=role_name)
        user.groups.add(group)
        client = APIClient()
        client.force_authenticate(user=user)
        return client

    def test_anonymous_cannot_create_shipment(self):
        payload = {
            "order_number": "ORD12345678",
            "origin": self.origin.id,
            "destination": self.destination.id,
            "status": "PENDING",
        }

        resp = self.anon_client.post(reverse("shipment-list"), payload, format="json")
        self.assertEqual(resp.status_code, 401)
        self.assertEqual(Shipment.objects.count(), 0)

    def test_anonymous_cannot_list_shipments(self):
        ShipmentFactory.create_batch(2)

        resp = self.anon_client.get(reverse("shipment-list"))
        self.assertEqual(resp.status_code, 401)

    def test_create_valid_payload(self):
        today = date.today()
        payload = {
            "order_number": "ORD12345678",
            "origin": self.origin.id,
            "destination": self.destination.id,
            "status": "PENDING",
            "shipped_date": str(today),
            "estimated_date": str(today + timedelta(days=7)),
        }

        resp = self.client.post(reverse("shipment-list"), payload, format="json")
        self.assertEqual(resp.status_code, 201)
        self.assertEqual(Shipment.objects.count(), 1)

        shipment = Shipment.objects.first()
        self.assertEqual(shipment.order_number, "ORD12345678")
        self.assertEqual(shipment.origin.id, self.origin.id)
        self.assertEqual(shipment.destination.id, self.destination.id)

    def test_create_minimal_payload(self):
        payload = {
            "order_number": "ORD00000001",
            "origin": self.origin.id,
            "destination": self.destination.id,
        }

        resp = self.client.post(reverse("shipment-list"), payload, format="json")
        self.assertEqual(resp.status_code, 201)
        self.assertEqual(Shipment.objects.count(), 1)

        shipment = Shipment.objects.first()
        self.assertEqual(shipment.status, "PENDING")  # default status
        self.assertIsNone(shipment.shipped_date)
        self.assertIsNone(shipment.delivered_date)

    def test_create_empty_order_number(self):
        payload = {
            "order_number": "",
            "origin": self.origin.id,
            "destination": self.destination.id,
        }

        resp = self.client.post(reverse("shipment-list"), payload, format="json")
        self.assertEqual(resp.status_code, 400)
        self.assertIn("order_number", resp.json())
        self.assertEqual(Shipment.objects.count(), 0)

    def test_create_whitespace_order_number(self):
        payload = {
            "order_number": "   ",
            "origin": self.origin.id,
            "destination": self.destination.id,
        }

        resp = self.client.post(reverse("shipment-list"), payload, format="json")
        self.assertEqual(resp.status_code, 400)
        self.assertIn("order_number", resp.json())
        self.assertEqual(Shipment.objects.count(), 0)

    def test_create_invalid_status(self):
        payload = {
            "order_number": "ORD00000001",
            "origin": self.origin.id,
            "destination": self.destination.id,
            "status": "INVALID_STATUS",
        }

        resp = self.client.post(reverse("shipment-list"), payload, format="json")
        self.assertEqual(resp.status_code, 400)
        self.assertIn("status", resp.json())
        self.assertEqual(Shipment.objects.count(), 0)

    def test_create_same_origin_destination(self):
        payload = {
            "order_number": "ORD00000001",
            "origin": self.origin.id,
            "destination": self.origin.id,
        }

        resp = self.client.post(reverse("shipment-list"), payload, format="json")
        self.assertEqual(resp.status_code, 400)
        self.assertIn("destination", resp.json())
        self.assertEqual(Shipment.objects.count(), 0)

    def test_create_delivery_before_shipped(self):
        today = date.today()
        payload = {
            "order_number": "ORD00000001",
            "origin": self.origin.id,
            "destination": self.destination.id,
            "shipped_date": str(today),
            "delivered_date": str(today - timedelta(days=1)),
        }

        resp = self.client.post(reverse("shipment-list"), payload, format="json")
        self.assertEqual(resp.status_code, 400)
        self.assertIn("delivered_date", resp.json())
        self.assertEqual(Shipment.objects.count(), 0)

    def test_create_estimated_delivery_before_shipped(self):
        today = date.today()
        payload = {
            "order_number": "ORD00000001",
            "origin": self.origin.id,
            "destination": self.destination.id,
            "shipped_date": str(today),
            "estimated_date": str(today - timedelta(days=1)),
        }

        resp = self.client.post(reverse("shipment-list"), payload, format="json")
        self.assertEqual(resp.status_code, 400)
        self.assertIn("estimated_date", resp.json())
        self.assertEqual(Shipment.objects.count(), 0)

    def test_create_delivered_without_delivered_date(self):
        today = date.today()
        payload = {
            "order_number": "ORD00000001",
            "origin": self.origin.id,
            "destination": self.destination.id,
            "status": "DELIVERED",
            "shipped_date": str(today),
        }

        resp = self.client.post(reverse("shipment-list"), payload, format="json")
        self.assertEqual(resp.status_code, 400)
        self.assertIn("delivered_date", resp.json())
        self.assertEqual(Shipment.objects.count(), 0)

    def test_create_in_transit_without_shipped_date(self):
        payload = {
            "order_number": "ORD00000001",
            "origin": self.origin.id,
            "destination": self.destination.id,
            "status": "IN_TRANSIT",
        }

        resp = self.client.post(reverse("shipment-list"), payload, format="json")
        self.assertEqual(resp.status_code, 400)
        self.assertIn("shipped_date", resp.json())
        self.assertEqual(Shipment.objects.count(), 0)

    def test_create_delivered_without_shipped_date(self):
        today = date.today()
        payload = {
            "order_number": "ORD00000001",
            "origin": self.origin.id,
            "destination": self.destination.id,
            "status": "DELIVERED",
            "delivered_date": str(today),
        }

        resp = self.client.post(reverse("shipment-list"), payload, format="json")
        self.assertEqual(resp.status_code, 400)
        self.assertIn("shipped_date", resp.json())
        self.assertEqual(Shipment.objects.count(), 0)

    def test_create_with_valid_delivered_status(self):
        today = date.today()
        payload = {
            "order_number": "ORD00000001",
            "origin": self.origin.id,
            "destination": self.destination.id,
            "status": "DELIVERED",
            "shipped_date": str(today - timedelta(days=5)),
            "delivered_date": str(today),
        }

        resp = self.client.post(reverse("shipment-list"), payload, format="json")
        self.assertEqual(resp.status_code, 201)
        self.assertEqual(Shipment.objects.count(), 1)

        shipment = Shipment.objects.first()
        self.assertEqual(shipment.status, "DELIVERED")
        self.assertIsNotNone(shipment.shipped_date)
        self.assertIsNotNone(shipment.delivered_date)

    def test_order_number_uppercase(self):
        payload = {
            "order_number": "ord00000001",
            "origin": self.origin.id,
            "destination": self.destination.id,
        }

        resp = self.client.post(reverse("shipment-list"), payload, format="json")
        self.assertEqual(resp.status_code, 201)
        shipment = Shipment.objects.first()
        self.assertEqual(shipment.order_number, "ORD00000001")

    def test_list_shipments(self):
        ShipmentFactory.create_batch(3)

        resp = self.client.get(reverse("shipment-list"))
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(len(resp.json().get("results")), 3)

    def test_retrieve_shipment(self):
        shipment = ShipmentFactory()
        resp = self.client.get(reverse("shipment-detail", args=[shipment.id]))
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.json()["id"], shipment.id)

    def test_update_shipment_status(self):
        today = date.today()
        shipment = ShipmentFactory(
            status="PENDING",
            shipped_date=None,
            delivered_date=None,
        )

        payload = {
            "order_number": shipment.order_number,
            "origin": shipment.origin.id,
            "destination": shipment.destination.id,
            "status": "IN_TRANSIT",
            "shipped_date": str(today),
        }

        resp = self.client.put(
            reverse("shipment-detail", args=[shipment.id]), payload, format="json"
        )
        self.assertEqual(resp.status_code, 200)

        shipment.refresh_from_db()
        self.assertEqual(shipment.status, "IN_TRANSIT")
        self.assertEqual(shipment.shipped_date, today)

    def test_soft_delete_shipment(self):
        shipment = ShipmentFactory()

        resp = self.client.delete(reverse("shipment-detail", args=[shipment.id]))
        self.assertIn(resp.status_code, [200, 204])
        self.assertEqual(Shipment.objects.filter(id=shipment.id).count(), 0)

    def test_create_missing_origin(self):
        payload = {
            "order_number": "ORD00000001",
            "destination": self.destination.id,
        }

        resp = self.client.post(reverse("shipment-list"), payload, format="json")
        self.assertEqual(resp.status_code, 400)
        self.assertIn("origin", resp.json())
        self.assertEqual(Shipment.objects.count(), 0)

    def test_create_missing_destination(self):
        payload = {
            "order_number": "ORD00000001",
            "origin": self.origin.id,
        }

        resp = self.client.post(reverse("shipment-list"), payload, format="json")
        self.assertEqual(resp.status_code, 400)
        self.assertIn("destination", resp.json())
        self.assertEqual(Shipment.objects.count(), 0)

    def test_create_invalid_origin_id(self):
        payload = {
            "order_number": "ORD00000001",
            "origin": 99999,
            "destination": self.destination.id,
        }

        resp = self.client.post(reverse("shipment-list"), payload, format="json")
        self.assertEqual(resp.status_code, 400)
        self.assertIn("origin", resp.json())
        self.assertEqual(Shipment.objects.count(), 0)

    def test_create_invalid_destination_id(self):
        payload = {
            "order_number": "ORD00000001",
            "origin": self.origin.id,
            "destination": 99999,
        }

        resp = self.client.post(reverse("shipment-list"), payload, format="json")
        self.assertEqual(resp.status_code, 400)
        self.assertIn("destination", resp.json())
        self.assertEqual(Shipment.objects.count(), 0)

    def test_admin_can_crud_shipments(self):
        client = self._client_for_role("admin")
        payload = {
            "order_number": "ORD88888888",
            "origin": self.origin.id,
            "destination": self.destination.id,
            "status": "PENDING",
        }

        create_resp = client.post(reverse("shipment-list"), payload, format="json")
        self.assertEqual(create_resp.status_code, 201)
        shipment_id = create_resp.json()["id"]

        patch_resp = client.patch(
            reverse("shipment-detail", args=[shipment_id]),
            {**payload, "shipped_date": str(date.today()), "status": "IN_TRANSIT"},
            format="json",
        )
        self.assertEqual(patch_resp.status_code, 200)

        delete_resp = client.delete(reverse("shipment-detail", args=[shipment_id]))
        self.assertIn(delete_resp.status_code, [200, 204])

    def test_moderator_can_create_and_update_but_not_delete_shipments(self):
        client = self._client_for_role("moderator")
        payload = {
            "order_number": "ORD77777777",
            "origin": self.origin.id,
            "destination": self.destination.id,
            "status": "PENDING",
        }

        create_resp = client.post(reverse("shipment-list"), payload, format="json")
        self.assertEqual(create_resp.status_code, 201)
        shipment_id = create_resp.json()["id"]

        patch_resp = client.patch(
            reverse("shipment-detail", args=[shipment_id]),
            {**payload, "shipped_date": str(date.today()), "status": "IN_TRANSIT"},
            format="json",
        )
        self.assertEqual(patch_resp.status_code, 200)

        delete_resp = client.delete(reverse("shipment-detail", args=[shipment_id]))
        self.assertEqual(delete_resp.status_code, 403)

    def test_viewer_can_only_view_shipments(self):
        client = self._client_for_role("viewer")
        ShipmentFactory.create_batch(2)
        shipment = ShipmentFactory()

        list_resp = client.get(reverse("shipment-list"))
        self.assertEqual(list_resp.status_code, 200)

        detail_resp = client.get(reverse("shipment-detail", args=[shipment.id]))
        self.assertEqual(detail_resp.status_code, 200)

        payload = {
            "order_number": "ORD66666666",
            "origin": self.origin.id,
            "destination": self.destination.id,
        }

        create_resp = client.post(reverse("shipment-list"), payload, format="json")
        self.assertEqual(create_resp.status_code, 403)

        patch_resp = client.patch(
            reverse("shipment-detail", args=[shipment.id]),
            {**payload, "status": "CANCELLED"},
            format="json",
        )
        self.assertEqual(patch_resp.status_code, 403)

        delete_resp = client.delete(reverse("shipment-detail", args=[shipment.id]))
        self.assertEqual(delete_resp.status_code, 403)
