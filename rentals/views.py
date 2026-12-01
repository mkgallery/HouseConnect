from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.core.mail import send_mail
from django.db import transaction
from django.db.models import Q
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render
from .forms import HouseForm, ImageForm, PhoneLoginForm, RegisterForm, RoomForm
from .models import Booking, House, HouseImage, Room, RoomImage


def home(request):
    houses = House.objects.prefetch_related("rooms", "images").all()
    location = request.GET.get("location", "").strip()
    category = request.GET.get("category", "")
    if location:
        houses = houses.filter(Q(location__icontains=location) | Q(address__icontains=location))
    if category:
        houses = houses.filter(category=category)
    houses = [house for house in houses if house.has_available_room]
    return render(request, "rentals/home.html", {"houses": houses, "location": location, "category": category, "categories": House.Category.choices})


def register(request):
    if request.user.is_authenticated:
        return redirect("home")
    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, "Registration complete. Welcome to HouseConnect.")
        return redirect("home")
    return render(request, "rentals/auth_form.html", {"form": form, "title": "Create account", "button": "Register", "alternate": "Already registered? Sign in", "alternate_url": "login"})


def phone_login(request):
    if request.user.is_authenticated:
        return redirect("home")
    form = PhoneLoginForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        phone = form.cleaned_data["phone"].strip().replace(" ", "")
        user = authenticate(request, username=phone, password=form.cleaned_data["password"])
        if user:
            login(request, user)
            return redirect(request.GET.get("next") or "home")
        form.add_error(None, "Phone number or password is not correct.")
    return render(request, "rentals/auth_form.html", {"form": form, "title": "Sign in", "button": "Sign in", "alternate": "New here? Register", "alternate_url": "register"})


def logout_view(request):
    logout(request)
    return redirect("home")


def house_detail(request, pk):
    house = get_object_or_404(House.objects.prefetch_related("rooms__images", "images"), pk=pk)
    available_rooms = house.rooms.filter(status=Room.Status.AVAILABLE)
    map_url = None
    if house.latitude is not None and house.longitude is not None:
        map_url = f"https://www.openstreetmap.org/?mlat={house.latitude}&mlon={house.longitude}#map=17/{house.latitude}/{house.longitude}"
    return render(request, "rentals/house_detail.html", {"house": house, "available_rooms": available_rooms, "map_url": map_url})


@login_required
@transaction.atomic
def hold_room(request, pk):
    if request.method != "POST":
        return redirect("home")
    room = get_object_or_404(Room.objects.select_for_update().select_related("house__owner"), pk=pk)
    try:
        booking = Booking.create_hold(room, request.user)
    except ValidationError as error:
        messages.error(request, error.messages[0])
        return redirect("house_detail", pk=room.house_id)
    owner = room.house.owner
    send_mail(
        "New HouseConnect room request",
        f"{request.user.first_name or request.user.username} ({request.user.username}) requested room {room.room_number} at {room.house.title}. The room is held until {booking.held_until:%d %b, %H:%M}. Please contact the requester.",
        None, [owner.email] if owner.email else [], fail_silently=True,
    )
    messages.success(request, "Your request was sent to the owner. This room is held for you for 6 hours; only the owner can release it.")
    return redirect("dashboard")


@login_required
def dashboard(request):
    my_houses = request.user.houses.prefetch_related("rooms", "images").all()
    owner_bookings = Booking.objects.filter(room__house__owner=request.user).select_related("room__house", "renter")
    renter_bookings = request.user.bookings.select_related("room__house")
    request.user.notifications.filter(is_read=False).update(is_read=True)
    return render(request, "rentals/dashboard.html", {"houses": my_houses, "owner_bookings": owner_bookings, "renter_bookings": renter_bookings})


@login_required
def house_create(request):
    form = HouseForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        house = form.save(commit=False)
        house.owner = request.user
        house.save()
        messages.success(request, "House saved. Add exterior photos and rooms next.")
        return redirect("dashboard")
    return render(request, "rentals/form_page.html", {"form": form, "title": "Add a house", "help": "Enter the map coordinates from Google Maps or OpenStreetMap so renters can find it."})


def owner_house_or_forbidden(user, house_pk):
    house = get_object_or_404(House, pk=house_pk)
    if house.owner_id != user.id:
        return None
    return house


@login_required
def room_create(request, house_pk):
    house = owner_house_or_forbidden(request.user, house_pk)
    if not house:
        return HttpResponseForbidden("Only the house owner can add rooms.")
    form = RoomForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        room = form.save(commit=False)
        room.house = house
        room.save()
        messages.success(request, "Room added. You can now add up to 3 room photos.")
        return redirect("dashboard")
    return render(request, "rentals/form_page.html", {"form": form, "title": f"Add a room to {house.title}"})


@login_required
def house_image_add(request, house_pk):
    house = owner_house_or_forbidden(request.user, house_pk)
    if not house:
        return HttpResponseForbidden("Only the house owner can add photos.")
    form = ImageForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        if house.images.count() >= 3:
            form.add_error(None, "You already have 3 exterior photos.")
        else:
            HouseImage.objects.create(house=house, **form.cleaned_data)
            messages.success(request, "Exterior photo added.")
            return redirect("dashboard")
    return render(request, "rentals/form_page.html", {"form": form, "title": f"Add exterior photo — {house.title}", "multipart": True})


@login_required
def room_image_add(request, room_pk):
    room = get_object_or_404(Room.objects.select_related("house"), pk=room_pk)
    if room.house.owner_id != request.user.id:
        return HttpResponseForbidden("Only the house owner can add photos.")
    form = ImageForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        if room.images.count() >= 3:
            form.add_error(None, "You already have 3 photos for this room.")
        else:
            RoomImage.objects.create(room=room, **form.cleaned_data)
            messages.success(request, "Room photo added.")
            return redirect("dashboard")
    return render(request, "rentals/form_page.html", {"form": form, "title": f"Add room photo — {room.room_number}", "multipart": True})


@login_required
def release_booking(request, pk):
    booking = get_object_or_404(Booking.objects.select_related("room__house"), pk=pk)
    if request.method != "POST" or booking.room.house.owner_id != request.user.id:
        return HttpResponseForbidden("Only the house owner can release this hold.")
    booking.release_by_owner()
    messages.success(request, "The hold has been released and the room is visible again.")
    return redirect("dashboard")
