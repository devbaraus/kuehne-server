from django.urls import reverse
from django.test import TestCase
from django.contrib.auth.models import Group
from django.core.management import call_command
from rest_framework.test import APIClient
from shipping.factories import LocationFactory
from shipping.models import Location, User


class LocationIntegrationTests(TestCase):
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

    def test_anonymous_cannot_create_location(self):
        location_data = LocationFactory.build()
        payload = {
            "name": location_data.name,
            "type": location_data.type,
            "city": location_data.city,
            "country": location_data.country,
            "latitude": str(location_data.latitude),
            "longitude": str(location_data.longitude),
        }

        resp = self.anon_client.post(reverse("location-list"), payload, format="json")
        self.assertEqual(resp.status_code, 401)
        self.assertEqual(Location.objects.count(), 0)

    def test_anonymous_cannot_list_locations(self):
        LocationFactory.create_batch(2)

        resp = self.anon_client.get(reverse("location-list"))
        self.assertEqual(resp.status_code, 401)

    def test_create_valid_payload(self):
        location_data = LocationFactory.build()
        payload = {
            "name": location_data.name,
            "type": location_data.type,
            "city": location_data.city,
            "country": location_data.country,
            "latitude": str(location_data.latitude),
            "longitude": str(location_data.longitude),
        }

        resp = self.client.post(reverse("location-list"), payload, format="json")
        self.assertEqual(resp.status_code, 201)
        self.assertEqual(Location.objects.count(), 1)

        loc = Location.objects.first()
        self.assertEqual(loc.name, payload["name"])
        self.assertEqual(loc.city, payload["city"])
        self.assertEqual(str(loc), f"{location_data.name} ({location_data.city})")

    def test_create_without_coordinates(self):
        location_data = LocationFactory.build()
        payload = {
            "name": location_data.name,
            "type": location_data.type,
            "city": location_data.city,
            "country": location_data.country,
        }

        resp = self.client.post(reverse("location-list"), payload, format="json")
        self.assertEqual(resp.status_code, 201)
        self.assertEqual(Location.objects.count(), 1)

        loc = Location.objects.first()
        self.assertEqual(loc.name, payload["name"])
        self.assertIsNone(loc.latitude)
        self.assertIsNone(loc.longitude)

    def test_create_invalid_latitude(self):
        location_data = LocationFactory.build()
        payload = {
            "name": location_data.name,
            "type": location_data.type,
            "city": location_data.city,
            "country": location_data.country,
            "latitude": False,
            "longitude": str(location_data.longitude),
        }

        resp = self.client.post(reverse("location-list"), payload, format="json")
        self.assertEqual(resp.status_code, 400)
        self.assertIn("latitude", resp.json())
        self.assertEqual(Location.objects.count(), 0)

    def test_create_latitude_out_of_range_high(self):
        location_data = LocationFactory.build()
        payload = {
            "name": location_data.name,
            "type": location_data.type,
            "city": location_data.city,
            "country": location_data.country,
            "latitude": "91",
            "longitude": str(location_data.longitude),
        }

        resp = self.client.post(reverse("location-list"), payload, format="json")
        self.assertEqual(resp.status_code, 400)
        self.assertIn("latitude", resp.json())
        self.assertEqual(Location.objects.count(), 0)

    def test_create_latitude_out_of_range_low(self):
        location_data = LocationFactory.build()
        payload = {
            "name": location_data.name,
            "type": location_data.type,
            "city": location_data.city,
            "country": location_data.country,
            "latitude": "-91",
            "longitude": str(location_data.longitude),
        }

        resp = self.client.post(reverse("location-list"), payload, format="json")
        self.assertEqual(resp.status_code, 400)
        self.assertIn("latitude", resp.json())
        self.assertEqual(Location.objects.count(), 0)

    def test_create_longitude_out_of_range_high(self):
        location_data = LocationFactory.build()
        payload = {
            "name": location_data.name,
            "type": location_data.type,
            "city": location_data.city,
            "country": location_data.country,
            "latitude": str(location_data.latitude),
            "longitude": "181",
        }

        resp = self.client.post(reverse("location-list"), payload, format="json")
        self.assertEqual(resp.status_code, 400)
        self.assertIn("longitude", resp.json())
        self.assertEqual(Location.objects.count(), 0)

    def test_create_longitude_out_of_range_low(self):
        location_data = LocationFactory.build()
        payload = {
            "name": location_data.name,
            "type": location_data.type,
            "city": location_data.city,
            "country": location_data.country,
            "latitude": str(location_data.latitude),
            "longitude": "-181",
        }

        resp = self.client.post(reverse("location-list"), payload, format="json")
        self.assertEqual(resp.status_code, 400)
        self.assertIn("longitude", resp.json())
        self.assertEqual(Location.objects.count(), 0)

    def test_create_empty_name(self):
        location_data = LocationFactory.build()
        payload = {
            "name": "",
            "type": location_data.type,
            "city": location_data.city,
            "country": location_data.country,
        }

        resp = self.client.post(reverse("location-list"), payload, format="json")
        self.assertEqual(resp.status_code, 400)
        self.assertIn("name", resp.json())
        self.assertEqual(Location.objects.count(), 0)

    def test_create_whitespace_name(self):
        location_data = LocationFactory.build()
        payload = {
            "name": "   ",
            "type": location_data.type,
            "city": location_data.city,
            "country": location_data.country,
        }

        resp = self.client.post(reverse("location-list"), payload, format="json")
        self.assertEqual(resp.status_code, 400)
        self.assertIn("name", resp.json())
        self.assertEqual(Location.objects.count(), 0)

    def test_create_empty_city(self):
        location_data = LocationFactory.build()
        payload = {
            "name": location_data.name,
            "type": location_data.type,
            "city": "",
            "country": location_data.country,
        }

        resp = self.client.post(reverse("location-list"), payload, format="json")
        self.assertEqual(resp.status_code, 400)
        self.assertIn("city", resp.json())
        self.assertEqual(Location.objects.count(), 0)

    def test_create_whitespace_city(self):
        location_data = LocationFactory.build()
        payload = {
            "name": location_data.name,
            "type": location_data.type,
            "city": "   ",
            "country": location_data.country,
        }

        resp = self.client.post(reverse("location-list"), payload, format="json")
        self.assertEqual(resp.status_code, 400)
        self.assertIn("city", resp.json())
        self.assertEqual(Location.objects.count(), 0)

    def test_create_invalid_country_code_length(self):
        location_data = LocationFactory.build()
        payload = {
            "name": location_data.name,
            "type": location_data.type,
            "city": location_data.city,
            "country": "USA",
        }

        resp = self.client.post(reverse("location-list"), payload, format="json")
        self.assertEqual(resp.status_code, 400)
        self.assertIn("country", resp.json())
        self.assertEqual(Location.objects.count(), 0)

    def test_create_invalid_country_code_with_numbers(self):
        location_data = LocationFactory.build()
        payload = {
            "name": location_data.name,
            "type": location_data.type,
            "city": location_data.city,
            "country": "U1",
        }

        resp = self.client.post(reverse("location-list"), payload, format="json")
        self.assertEqual(resp.status_code, 400)
        self.assertIn("country", resp.json())
        self.assertEqual(Location.objects.count(), 0)

    def test_create_valid_country_code_lowercase(self):
        location_data = LocationFactory.build()
        payload = {
            "name": location_data.name,
            "type": location_data.type,
            "city": location_data.city,
            "country": "us",
        }

        resp = self.client.post(reverse("location-list"), payload, format="json")
        self.assertEqual(resp.status_code, 201)
        loc = Location.objects.first()
        self.assertEqual(loc.country, "US")

    def test_create_invalid_type(self):
        location_data = LocationFactory.build()
        payload = {
            "name": location_data.name,
            "type": "INVALID_TYPE",
            "city": location_data.city,
            "country": location_data.country,
        }

        resp = self.client.post(reverse("location-list"), payload, format="json")
        self.assertEqual(resp.status_code, 400)
        self.assertIn("type", resp.json())
        self.assertEqual(Location.objects.count(), 0)

    def test_list_locations(self):
        LocationFactory.create_batch(3)

        resp = self.client.get(reverse("location-list"))
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(len(resp.json().get('results')), 3)

    def test_retrieve_location(self):
        loc = LocationFactory()
        resp = self.client.get(reverse("location-detail", args=[loc.id]))
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.json()["id"], loc.id)

    def test_soft_delete_location(self):
        loc = LocationFactory()

        resp = self.client.delete(reverse("location-detail", args=[loc.id]))
        self.assertIn(resp.status_code, [200, 204])
        self.assertEqual(Location.objects.filter(id=loc.id).count(), 0)

    def test_admin_can_crud_locations(self):
        client = self._client_for_role("admin")
        payload = {
            "name": "Admin Port",
            "type": "PORT",
            "city": "Hamburg",
            "country": "DE",
        }

        create_resp = client.post(reverse("location-list"), payload, format="json")
        self.assertEqual(create_resp.status_code, 201)
        loc_id = create_resp.json().get("id")

        patch_resp = client.patch(
            reverse("location-detail", args=[loc_id]),
            {**payload, "city": "Berlin"},
            format="json",
        )
        self.assertEqual(patch_resp.status_code, 200)

        delete_resp = client.delete(reverse("location-detail", args=[loc_id]))
        self.assertIn(delete_resp.status_code, [200, 204])

    def test_moderator_can_create_and_update_but_not_delete_locations(self):
        client = self._client_for_role("moderator")
        payload = {
            "name": "Moderator Warehouse",
            "type": "WAREHOUSE",
            "city": "Lyon",
            "country": "FR",
        }

        create_resp = client.post(reverse("location-list"), payload, format="json")
        self.assertEqual(create_resp.status_code, 201)
        loc_id = create_resp.json()["id"]

        patch_resp = client.patch(
            reverse("location-detail", args=[loc_id]),
            {**payload, "city": "Paris"},
            format="json",
        )
        self.assertEqual(patch_resp.status_code, 200)

        delete_resp = client.delete(reverse("location-detail", args=[loc_id]))
        self.assertEqual(delete_resp.status_code, 403)

    def test_viewer_can_only_view_locations(self):
        client = self._client_for_role("viewer")
        LocationFactory.create_batch(2)
        loc = LocationFactory()

        list_resp = client.get(reverse("location-list"))
        self.assertEqual(list_resp.status_code, 200)

        detail_resp = client.get(reverse("location-detail", args=[loc.id]))
        self.assertEqual(detail_resp.status_code, 200)

        payload = {
            "name": "Viewer Place",
            "type": "PORT",
            "city": "Nice",
            "country": "FR",
        }

        create_resp = client.post(reverse("location-list"), payload, format="json")
        self.assertEqual(create_resp.status_code, 403)

        patch_resp = client.patch(
            reverse("location-detail", args=[loc.id]),
            {**payload, "city": "Marseille"},
            format="json",
        )
        self.assertEqual(patch_resp.status_code, 403)

        delete_resp = client.delete(reverse("location-detail", args=[loc.id]))
        self.assertEqual(delete_resp.status_code, 403)
