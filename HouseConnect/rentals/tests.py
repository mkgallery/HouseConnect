from datetime import date, timedelta
from tempfile import TemporaryDirectory

from django.core.files.storage import FileSystemStorage
from django.core.files.uploadedfile import SimpleUploadedFile
from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .forms import HouseForm, SignedContractUploadForm
from .models import (
    Booking,
    House,
    HouseContractTerms,
    RentalContract,
    Room,
    UserProfile,
)


class AccountFlowTests(TestCase):
    def create_user(self, phone, role):
        user = User.objects.create_user(username=phone, first_name="Test User", password="secret123")
        UserProfile.objects.create(user=user, role=role)
        return user

    def create_house(self, owner, **overrides):
        values = {
            "owner": owner,
            "house_number": "HC-100",
            "owner_name": "House Owner",
            "owner_phone": "0712345678",
            "title": "Mikocheni Home",
            "location": "Mikocheni",
            "category": House.Category.SINGLE,
            "description": "A quiet house near the main road.",
            "latitude": "-6.792400",
            "longitude": "39.208300",
        }
        values.update(overrides)
        return House.objects.create(**values)

    def test_renter_registration_returns_to_selected_house(self):
        owner = self.create_user("0711111111", UserProfile.Role.OWNER)
        house = self.create_house(owner)

        response = self.client.post(reverse("register"), {
            "full_name": "New Renter",
            "phone": "0722222222",
            "password": "secret123",
            "role": UserProfile.Role.RENTER,
            "next": reverse("house_detail", args=[house.pk]),
        })

        self.assertRedirects(
            response,
            reverse("house_detail", args=[house.pk]),
            fetch_redirect_response=False,
        )
        renter = User.objects.get(username="0722222222")
        self.assertEqual(renter.profile.role, UserProfile.Role.RENTER)

    def test_owner_registration_lands_on_owner_dashboard(self):
        response = self.client.post(reverse("register"), {
            "full_name": "New Owner",
            "phone": "0733333333",
            "password": "secret123",
            "role": UserProfile.Role.OWNER,
        })

        self.assertRedirects(response, reverse("dashboard"), fetch_redirect_response=False)
        self.assertEqual(
            User.objects.get(username="0733333333").profile.role,
            UserProfile.Role.OWNER,
        )

    def test_owner_dashboard_has_listing_controls_but_no_home_search(self):
        owner = self.create_user("0744444444", UserProfile.Role.OWNER)
        self.client.force_login(owner)

        response = self.client.get(reverse("dashboard"))

        self.assertContains(response, "Register a house")
        self.assertNotContains(response, "Find a home")
        self.assertRedirects(
            self.client.get(reverse("home")),
            reverse("dashboard"),
            fetch_redirect_response=False,
        )

    def test_renter_cannot_open_owner_listing_form(self):
        renter = self.create_user("0755555555", UserProfile.Role.RENTER)
        self.client.force_login(renter)

        response = self.client.get(reverse("house_create"))

        self.assertRedirects(response, reverse("dashboard"), fetch_redirect_response=False)

    def test_owner_can_register_house_with_required_number_and_map_coordinates(self):
        owner = self.create_user("0788888888", UserProfile.Role.OWNER)
        self.client.force_login(owner)

        response = self.client.post(reverse("house_create"), {
            "house_number": "HC-300",
            "title": "New Home",
            "owner_name": "Test Owner",
            "owner_phone": "0788888888",
            "location": "Mikocheni",
            "address": "",
            "category": House.Category.SINGLE,
            "description": "A new house.",
            "road_distance": "",
            "water_bill": "0",
            "electricity_bill": "0",
            "other_contribution": "0",
            "latitude": "-6.792400",
            "longitude": "39.208300",
        })

        self.assertRedirects(response, reverse("dashboard"), fetch_redirect_response=False)
        house = House.objects.get(house_number="HC-300")
        self.assertEqual(house.owner, owner)
        self.assertEqual(str(house.latitude), "-6.792400")

    def test_owner_house_form_explains_required_google_maps_coordinates(self):
        owner = self.create_user("0799999999", UserProfile.Role.OWNER)
        self.client.force_login(owner)

        response = self.client.get(reverse("house_create"))

        self.assertContains(response, "Open Google Maps")
        self.assertContains(response, "latitude")
        self.assertContains(response, 'name="house_number"')
        self.assertContains(response, 'name="latitude"')
        self.assertContains(response, "required")

    def test_renter_dashboard_has_no_owner_listing_controls(self):
        renter = self.create_user("0700000000", UserProfile.Role.RENTER)
        self.client.force_login(renter)

        response = self.client.get(reverse("dashboard"))

        self.assertContains(response, "Find a home")
        self.assertNotContains(response, "Register a house")
        self.assertNotContains(response, "Add room")

    def test_login_returns_to_the_house_the_renter_selected(self):
        owner = self.create_user("0701111111", UserProfile.Role.OWNER)
        house = self.create_house(owner)
        renter = self.create_user("0702222222", UserProfile.Role.RENTER)

        response = self.client.post(reverse("login"), {
            "phone": renter.username,
            "password": "secret123",
            "next": reverse("house_detail", args=[house.pk]),
        })

        self.assertRedirects(
            response,
            reverse("house_detail", args=[house.pk]),
            fetch_redirect_response=False,
        )

    def test_external_next_url_is_not_used_after_registration(self):
        response = self.client.post(reverse("register"), {
            "full_name": "New Renter",
            "phone": "0766666666",
            "password": "secret123",
            "role": UserProfile.Role.RENTER,
            "next": "https://example.invalid/",
        })

        self.assertRedirects(response, reverse("home"), fetch_redirect_response=False)


class HouseRegistrationTests(TestCase):
    def test_house_number_and_google_maps_coordinates_are_required(self):
        form = HouseForm(data={
            "title": "Test House",
            "owner_name": "House Owner",
            "owner_phone": "0712345678",
            "location": "Mikocheni",
            "address": "",
            "category": House.Category.SINGLE,
            "description": "A test home.",
            "road_distance": "",
            "water_bill": "0",
            "electricity_bill": "0",
            "other_contribution": "0",
        })

        self.assertFalse(form.is_valid())
        self.assertIn("house_number", form.errors)
        self.assertIn("latitude", form.errors)
        self.assertIn("longitude", form.errors)

    def test_google_maps_coordinates_must_be_within_valid_ranges(self):
        form = HouseForm(data={
            "house_number": "HC-400",
            "title": "Test House",
            "owner_name": "House Owner",
            "owner_phone": "0712345678",
            "location": "Mikocheni",
            "address": "",
            "category": House.Category.SINGLE,
            "description": "A test home.",
            "road_distance": "",
            "water_bill": "0",
            "electricity_bill": "0",
            "other_contribution": "0",
            "latitude": "91",
            "longitude": "181",
        })

        self.assertFalse(form.is_valid())
        self.assertIn("latitude", form.errors)
        self.assertIn("longitude", form.errors)

    def test_house_detail_links_to_exact_google_maps_location(self):
        owner = User.objects.create_user(username="0777777777", password="secret123")
        UserProfile.objects.create(user=owner, role=UserProfile.Role.OWNER)
        house = House.objects.create(
            owner=owner,
            house_number="HC-200",
            owner_name="House Owner",
            owner_phone="0712345678",
            title="Mikocheni Home",
            location="Mikocheni",
            category=House.Category.SINGLE,
            description="A quiet house near the main road.",
            latitude="-6.792400",
            longitude="39.208300",
        )

        response = self.client.get(reverse("house_detail", args=[house.pk]))

        self.assertContains(
            response,
            "https://www.google.com/maps/search/?api=1&amp;query=-6.792400,39.208300",
        )


class ContractWorkflowTests(TestCase):
    def setUp(self):
        self.storage_dir = TemporaryDirectory()
        self.signed_pdf_field = RentalContract._meta.get_field("signed_pdf")
        self.original_storage = self.signed_pdf_field.storage
        self.signed_pdf_field.storage = FileSystemStorage(location=self.storage_dir.name)

        self.owner = User.objects.create_user(username="0711111111", first_name="Owner Name", password="secret123")
        UserProfile.objects.create(user=self.owner, role=UserProfile.Role.OWNER)
        self.renter = User.objects.create_user(username="0722222222", first_name="Renter Name", password="secret123")
        UserProfile.objects.create(user=self.renter, role=UserProfile.Role.RENTER)
        self.house = House.objects.create(
            owner=self.owner,
            house_number="HC-CONTRACT-1",
            owner_name="Owner Name",
            owner_phone="0712345678",
            title="Contract Test House",
            location="Mikocheni",
            address="Plot 10",
            category=House.Category.SINGLE,
            description="A house for contract workflow tests.",
            latitude="-6.792400",
            longitude="39.208300",
        )
        self.room = Room.objects.create(
            house=self.house,
            room_number="A1",
            room_type=House.Category.SINGLE,
            monthly_price="250000.00",
        )
        self.booking = Booking.create_hold(self.room, self.renter)
        HouseContractTerms.objects.create(
            house=self.house,
            house_rules="Keep shared spaces clean.",
            renter_dos="Pay rent on the agreed day.",
            renter_donts="Do not damage the property.",
            owner_dos="Maintain the water supply.",
            owner_donts="Do not enter without notice.",
        )

    def tearDown(self):
        self.signed_pdf_field.storage = self.original_storage
        self.storage_dir.cleanup()

    def test_owner_approves_issues_and_completes_signed_contract(self):
        self.client.force_login(self.owner)
        accept_response = self.client.post(reverse("accept_booking", args=[self.booking.pk]))
        self.assertRedirects(accept_response, reverse("dashboard"), fetch_redirect_response=False)
        self.booking.refresh_from_db()
        self.room.refresh_from_db()
        self.assertEqual(self.booking.status, Booking.Status.CONFIRMED)
        self.assertEqual(self.room.status, Room.Status.OCCUPIED)

        issue_response = self.client.post(reverse("issue_contract", args=[self.booking.pk]), {
            "monthly_rent": "250000.00",
            "deposit_amount": "100000.00",
            "move_in_date": (date.today() + timedelta(days=7)).isoformat(),
            "lease_duration": "12 months",
            "payment_due_day": "5",
        })
        self.assertRedirects(issue_response, reverse("dashboard"), fetch_redirect_response=False)
        contract = RentalContract.objects.get(booking=self.booking)
        self.assertEqual(contract.renter_name, "Renter Name")
        self.assertEqual(contract.renter_phone, "0722222222")
        self.assertEqual(contract.house_number, "HC-CONTRACT-1")
        self.assertEqual(contract.room_number, "A1")
        self.assertContains(self.client.get(reverse("dashboard")), "Download contract PDF")

        unrelated_user = User.objects.create_user(username="0733333333", password="secret123")
        UserProfile.objects.create(user=unrelated_user, role=UserProfile.Role.RENTER)
        self.client.force_login(unrelated_user)
        denied_response = self.client.get(reverse("download_contract", args=[contract.pk]))
        self.assertRedirects(denied_response, reverse("dashboard"), fetch_redirect_response=False)

        self.client.force_login(self.renter)
        renter_dashboard = self.client.get(reverse("dashboard"))
        self.assertContains(renter_dashboard, "Download and print contract PDF")
        self.assertContains(renter_dashboard, "Upload signed contract PDF")
        pdf_response = self.client.get(reverse("download_contract", args=[contract.pk]))
        self.assertEqual(pdf_response.status_code, 200)
        self.assertEqual(pdf_response["Content-Type"], "application/pdf")
        self.assertTrue(b"".join(pdf_response.streaming_content).startswith(b"%PDF-"))

        signed_pdf = SimpleUploadedFile(
            "signed-contract.pdf",
            b"%PDF-1.4\nsigned renter copy",
            content_type="application/pdf",
        )
        upload_response = self.client.post(
            reverse("upload_signed_contract", args=[contract.pk]),
            {"signed_pdf": signed_pdf},
        )
        self.assertRedirects(upload_response, reverse("dashboard"), fetch_redirect_response=False)
        contract.refresh_from_db()
        self.assertEqual(contract.status, RentalContract.Status.SIGNED)
        self.assertTrue(contract.signed_pdf)

        self.client.force_login(self.owner)
        owner_dashboard = self.client.get(reverse("dashboard"))
        self.assertContains(owner_dashboard, "Download renter")
        self.assertContains(owner_dashboard, "Confirm signed contract")
        signed_download = self.client.get(reverse("download_signed_contract", args=[contract.pk]))
        self.assertEqual(signed_download.status_code, 200)
        self.assertTrue(b"".join(signed_download.streaming_content).startswith(b"%PDF-"))
        complete_response = self.client.post(reverse("complete_contract", args=[contract.pk]))
        self.assertRedirects(complete_response, reverse("dashboard"), fetch_redirect_response=False)
        contract.refresh_from_db()
        self.assertEqual(contract.status, RentalContract.Status.COMPLETE)

    def test_signed_contract_upload_rejects_non_pdf_and_invalid_pdf(self):
        non_pdf = SimpleUploadedFile("signed.txt", b"not a pdf")
        form = SignedContractUploadForm(files={"signed_pdf": non_pdf})
        self.assertFalse(form.is_valid())

        invalid_pdf = SimpleUploadedFile("signed.pdf", b"not a pdf")
        form = SignedContractUploadForm(files={"signed_pdf": invalid_pdf})
        self.assertFalse(form.is_valid())
