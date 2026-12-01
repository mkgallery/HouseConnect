from django import forms
from django.contrib.auth.models import User
from django.db import transaction
from .models import House, HouseContractTerms, HouseImage, Room, RoomImage, UserProfile


class RegisterForm(forms.Form):
    full_name = forms.CharField(max_length=120, label="Full name")
    phone = forms.CharField(max_length=30, label="Phone number")
    password = forms.CharField(
        min_length=6,
        widget=forms.PasswordInput,
        label="Password",
        error_messages={"min_length": "Password must have at least 6 characters."},
    )
    role = forms.ChoiceField(choices=UserProfile.Role.choices, label="Account type")

    def clean_phone(self):
        phone = self.cleaned_data["phone"].strip().replace(" ", "")
        if User.objects.filter(username=phone).exists():
            raise forms.ValidationError("This phone number is already registered. Please sign in.")
        return phone

    @transaction.atomic
    def save(self):
        user = User.objects.create_user(
            username=self.cleaned_data["phone"],
            first_name=self.cleaned_data["full_name"],
            password=self.cleaned_data["password"],
        )
        UserProfile.objects.create(user=user, role=self.cleaned_data["role"])
        return user


class PhoneLoginForm(forms.Form):
    phone = forms.CharField(max_length=30, label="Phone number")
    password = forms.CharField(widget=forms.PasswordInput, label="Password")


class HouseForm(forms.ModelForm):
    house_number = forms.CharField(
        max_length=50,
        label="House number (required)",
        help_text="Enter the official or physical house number. Each registered house must have a unique number.",
    )
    latitude = forms.DecimalField(
        max_digits=9,
        decimal_places=6,
        min_value=-90,
        max_value=90,
        label="Google Maps latitude (required)",
        help_text="Copy the first coordinate shown for the exact house location in Google Maps.",
    )
    longitude = forms.DecimalField(
        max_digits=9,
        decimal_places=6,
        min_value=-180,
        max_value=180,
        label="Google Maps longitude (required)",
        help_text="Copy the second coordinate shown for the exact house location in Google Maps.",
    )

    class Meta:
        model = House
        fields = ["house_number", "title", "owner_name", "owner_phone", "location", "address", "category", "description", "road_distance", "water_bill", "electricity_bill", "other_contribution", "latitude", "longitude"]
        labels = {
            "title": "House title",
            "owner_name": "Owner name",
            "owner_phone": "Owner phone",
            "location": "Location",
            "address": "Address",
            "category": "Category",
            "description": "Description",
            "road_distance": "Distance from road",
            "water_bill": "Water bill",
            "electricity_bill": "Electricity bill",
            "other_contribution": "Other contribution",
        }
        widgets = {
            "description": forms.Textarea(attrs={"rows": 4}),
            "latitude": forms.NumberInput(attrs={"step": "0.000001"}),
            "longitude": forms.NumberInput(attrs={"step": "0.000001"}),
        }


class RoomForm(forms.ModelForm):
    class Meta:
        model = Room
        fields = ["room_number", "room_type", "monthly_price", "details"]
        labels = {
            "room_number": "Room number",
            "room_type": "Room type",
            "monthly_price": "Monthly price",
            "details": "Details",
        }
        widgets = {"details": forms.Textarea(attrs={"rows": 3})}


class HouseContractTermsForm(forms.ModelForm):
    class Meta:
        model = HouseContractTerms
        fields = ["house_rules", "renter_dos", "renter_donts", "owner_dos", "owner_donts"]
        labels = {
            "house_rules": "House rules and terms",
            "renter_dos": "Renter responsibilities — do",
            "renter_donts": "Renter restrictions — don't",
            "owner_dos": "Owner responsibilities — do",
            "owner_donts": "Owner restrictions — don't",
        }
        widgets = {
            "house_rules": forms.Textarea(attrs={"rows": 5}),
            "renter_dos": forms.Textarea(attrs={"rows": 4}),
            "renter_donts": forms.Textarea(attrs={"rows": 4}),
            "owner_dos": forms.Textarea(attrs={"rows": 4}),
            "owner_donts": forms.Textarea(attrs={"rows": 4}),
        }


class IssueRentalContractForm(forms.Form):
    monthly_rent = forms.DecimalField(
        max_digits=10,
        decimal_places=2,
        min_value=0,
        label="Negotiated monthly rent (TSh)",
    )
    deposit_amount = forms.DecimalField(
        max_digits=10,
        decimal_places=2,
        min_value=0,
        label="Deposit amount (TSh)",
    )
    move_in_date = forms.DateField(
        widget=forms.DateInput(attrs={"type": "date"}),
        label="Move-in date",
    )
    lease_duration = forms.CharField(
        max_length=100,
        label="Lease duration",
        help_text="For example: 12 months or month-to-month.",
    )
    payment_due_day = forms.IntegerField(
        min_value=1,
        max_value=31,
        label="Monthly payment due day",
        help_text="Enter a day of the month from 1 to 31.",
    )


class SignedContractUploadForm(forms.Form):
    signed_pdf = forms.FileField(label="Signed contract PDF")

    def clean_signed_pdf(self):
        uploaded_file = self.cleaned_data["signed_pdf"]
        if not uploaded_file.name.lower().endswith(".pdf"):
            raise forms.ValidationError("Upload a PDF file.")
        if uploaded_file.size > 10 * 1024 * 1024:
            raise forms.ValidationError("The PDF file must be 10 MB or smaller.")
        if uploaded_file.read(5) != b"%PDF-":
            raise forms.ValidationError("The uploaded file is not a valid PDF.")
        uploaded_file.seek(0)
        return uploaded_file


class ImageForm(forms.Form):
    image = forms.ImageField(label="Image")
    caption = forms.CharField(max_length=100, required=False, label="Caption")
