from django import forms
from django.contrib.auth.models import User
from .models import House, HouseImage, Room, RoomImage


class RegisterForm(forms.Form):
    full_name = forms.CharField(max_length=120, label="Full name")
    phone = forms.CharField(max_length=30, label="Phone number")
    password = forms.CharField(min_length=6, widget=forms.PasswordInput, label="Password")

    def clean_phone(self):
        phone = self.cleaned_data["phone"].strip().replace(" ", "")
        if User.objects.filter(username=phone).exists():
            raise forms.ValidationError("This phone number is already registered. Please sign in.")
        return phone

    def save(self):
        return User.objects.create_user(username=self.cleaned_data["phone"], first_name=self.cleaned_data["full_name"], password=self.cleaned_data["password"])


class PhoneLoginForm(forms.Form):
    phone = forms.CharField(max_length=30, label="Phone number")
    password = forms.CharField(widget=forms.PasswordInput, label="Password")


class HouseForm(forms.ModelForm):
    class Meta:
        model = House
        fields = ["house_number", "title", "owner_name", "owner_phone", "location", "address", "category", "description", "road_distance", "water_bill", "electricity_bill", "other_contribution", "latitude", "longitude"]
        widgets = {"description": forms.Textarea(attrs={"rows": 4})}


class RoomForm(forms.ModelForm):
    class Meta:
        model = Room
        fields = ["room_number", "room_type", "monthly_price", "details"]
        widgets = {"details": forms.Textarea(attrs={"rows": 3})}


class ImageForm(forms.Form):
    image = forms.ImageField(label="Image")
    caption = forms.CharField(max_length=100, required=False)
