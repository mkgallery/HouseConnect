from functools import wraps

from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.core.mail import send_mail
from django.db import transaction
from django.db.models import Q
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.text import slugify
from django.utils.http import url_has_allowed_host_and_scheme
from .contract_pdf import build_rental_contract_pdf
from .forms import (
    HouseContractTermsForm,
    HouseForm,
    ImageForm,
    IssueRentalContractForm,
    PhoneLoginForm,
    RegisterForm,
    RoomForm,
    SignedContractUploadForm,
)
from .models import (
    Booking,
    House,
    HouseContractTerms,
    HouseImage,
    Notification,
    RentalContract,
    Room,
    RoomImage,
    UserProfile,
)


def user_role(user):
    profile = getattr(user, "profile", None)
    if profile:
        return profile.role
    return UserProfile.Role.OWNER if user.houses.exists() else UserProfile.Role.RENTER


def safe_next_url(request):
    candidate = request.POST.get("next") or request.GET.get("next")
    if candidate and url_has_allowed_host_and_scheme(
        candidate,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        return candidate
    return None


def owner_required(view):
    @login_required
    @wraps(view)
    def wrapped(request, *args, **kwargs):
        if user_role(request.user) != UserProfile.Role.OWNER:
            messages.error(request, "A house owner account is required to manage listings.")
            return redirect("dashboard")
        return view(request, *args, **kwargs)

    return wrapped


def home(request):
    if request.user.is_authenticated and user_role(request.user) == UserProfile.Role.OWNER:
        return redirect("dashboard")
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
    next_url = safe_next_url(request)
    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, "Registration complete. Welcome to HouseConnect.")
        if user_role(user) == UserProfile.Role.OWNER:
            return redirect("dashboard")
        return redirect(next_url or "home")
    return render(request, "rentals/auth_form.html", {
        "form": form,
        "title": "Create account",
        "title_sw": "Fungua akaunti",
        "button": "Register",
        "alternate": "Already registered? Sign in",
        "alternate_sw": "Tayari umesajiliwa? Ingia",
        "alternate_url": "login",
        "next_url": next_url,
    })


def phone_login(request):
    if request.user.is_authenticated:
        return redirect("home")
    next_url = safe_next_url(request)
    form = PhoneLoginForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        phone = form.cleaned_data["phone"].strip().replace(" ", "")
        user = authenticate(request, username=phone, password=form.cleaned_data["password"])
        if user:
            login(request, user)
            if user_role(user) == UserProfile.Role.OWNER:
                return redirect("dashboard")
            return redirect(next_url or "home")
        form.add_error(None, "Phone number or password is not correct.")
    return render(request, "rentals/auth_form.html", {
        "form": form,
        "title": "Sign in",
        "title_sw": "Ingia",
        "button": "Sign in",
        "alternate": "New here? Register",
        "alternate_sw": "Mgeni? Jisajili",
        "alternate_url": "register",
        "next_url": next_url,
    })


def logout_view(request):
    logout(request)
    return redirect("home")


def house_detail(request, pk):
    house = get_object_or_404(House.objects.prefetch_related("rooms__images", "images"), pk=pk)
    if (
        request.user.is_authenticated
        and user_role(request.user) == UserProfile.Role.OWNER
        and house.owner_id != request.user.id
    ):
        messages.error(request, "House owners can only view their own listings.")
        return redirect("dashboard")
    available_rooms = house.rooms.filter(status=Room.Status.AVAILABLE)
    map_url = None
    if house.latitude is not None and house.longitude is not None:
        map_url = f"https://www.google.com/maps/search/?api=1&query={house.latitude},{house.longitude}"
    return render(request, "rentals/house_detail.html", {
        "house": house,
        "available_rooms": available_rooms,
        "map_url": map_url,
        "account_role": user_role(request.user) if request.user.is_authenticated else None,
    })


@login_required
@transaction.atomic
def hold_room(request, pk):
    if request.method != "POST":
        return redirect("home")
    if user_role(request.user) != UserProfile.Role.RENTER:
        messages.error(request, "Only renter accounts can request a room.")
        return redirect("dashboard")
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
    role = user_role(request.user)
    if role == UserProfile.Role.OWNER:
        my_houses = request.user.houses.select_related("contract_terms").prefetch_related("rooms", "images").all()
        owner_bookings = Booking.objects.filter(room__house__owner=request.user).select_related(
            "room__house__contract_terms",
            "renter",
            "rental_contract",
        )
        renter_bookings = Booking.objects.none()
    else:
        my_houses = House.objects.none()
        owner_bookings = Booking.objects.none()
        renter_bookings = request.user.bookings.select_related("room__house", "rental_contract")
    request.user.notifications.filter(is_read=False).update(is_read=True)
    return render(request, "rentals/dashboard.html", {
        "houses": my_houses,
        "owner_bookings": owner_bookings,
        "renter_bookings": renter_bookings,
        "account_role": role,
    })


@owner_required
def house_create(request):
    form = HouseForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        house = form.save(commit=False)
        house.owner = request.user
        house.save()
        messages.success(request, "House registered. Add exterior photos and rooms next.")
        return redirect("dashboard")
    return render(request, "rentals/form_page.html", {
        "form": form,
        "title": "Register a house",
        "title_sw": "Sajili nyumba",
        "map_instructions": True,
    })


def owner_house_or_forbidden(user, house_pk):
    house = get_object_or_404(House, pk=house_pk)
    if house.owner_id != user.id:
        return None
    return house


@owner_required
def room_create(request, house_pk):
    house = owner_house_or_forbidden(request.user, house_pk)
    if not house:
        messages.error(request, "You can only manage rooms for your own houses.")
        return redirect("dashboard")
    form = RoomForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        room = form.save(commit=False)
        room.house = house
        room.save()
        messages.success(request, "Room added. You can now add up to 3 room photos.")
        return redirect("dashboard")
    return render(request, "rentals/form_page.html", {
        "form": form,
        "title": f"Add a room to {house.title}",
        "title_sw": f"Ongeza chumba kwenye {house.title}",
    })


@owner_required
def house_image_add(request, house_pk):
    house = owner_house_or_forbidden(request.user, house_pk)
    if not house:
        messages.error(request, "You can only add photos to your own houses.")
        return redirect("dashboard")
    form = ImageForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        if house.images.count() >= 3:
            form.add_error(None, "You already have 3 exterior photos.")
        else:
            HouseImage.objects.create(house=house, **form.cleaned_data)
            messages.success(request, "Exterior photo added.")
            return redirect("dashboard")
    return render(request, "rentals/form_page.html", {
        "form": form,
        "title": f"Add exterior photo — {house.title}",
        "title_sw": f"Ongeza picha ya nje — {house.title}",
        "multipart": True,
    })


@owner_required
def room_image_add(request, room_pk):
    room = get_object_or_404(Room.objects.select_related("house"), pk=room_pk)
    if room.house.owner_id != request.user.id:
        messages.error(request, "You can only add photos to your own houses.")
        return redirect("dashboard")
    form = ImageForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        if room.images.count() >= 3:
            form.add_error(None, "You already have 3 photos for this room.")
        else:
            RoomImage.objects.create(room=room, **form.cleaned_data)
            messages.success(request, "Room photo added.")
            return redirect("dashboard")
    return render(request, "rentals/form_page.html", {
        "form": form,
        "title": f"Add room photo — {room.room_number}",
        "title_sw": f"Ongeza picha ya chumba — {room.room_number}",
        "multipart": True,
    })


@owner_required
def release_booking(request, pk):
    booking = get_object_or_404(Booking.objects.select_related("room__house"), pk=pk)
    if request.method != "POST" or booking.room.house.owner_id != request.user.id:
        messages.error(request, "Only the owner of this house can release this room.")
        return redirect("dashboard")
    try:
        booking.release_by_owner()
    except ValidationError as error:
        messages.error(request, error.messages[0])
        return redirect("dashboard")
    messages.success(request, "The hold has been released and the room is visible again.")
    return redirect("dashboard")


@owner_required
@transaction.atomic
def accept_booking(request, pk):
    if request.method != "POST":
        return redirect("dashboard")
    booking = get_object_or_404(
        Booking.objects.select_for_update().select_related("room__house", "renter"),
        pk=pk,
    )
    if booking.room.house.owner_id != request.user.id:
        messages.error(request, "You can only accept requests for your own houses.")
        return redirect("dashboard")
    if booking.status != Booking.Status.HELD:
        messages.error(request, "This room request is no longer waiting for approval.")
        return redirect("dashboard")

    booking.status = Booking.Status.CONFIRMED
    booking.save(update_fields=["status", "updated_at"])
    booking.room.status = Room.Status.OCCUPIED
    booking.room.save(update_fields=["status"])
    Notification.objects.create(
        recipient=booking.renter,
        booking=booking,
        message=f"The owner accepted your request for {booking.room.house.title}, room {booking.room.room_number}.",
    )
    messages.success(request, "Request accepted. Issue the contract after you finish negotiating the terms.")
    return redirect("dashboard")


@owner_required
def house_contract_terms(request, house_pk):
    house = owner_house_or_forbidden(request.user, house_pk)
    if not house:
        messages.error(request, "You can only set contract terms for your own houses.")
        return redirect("dashboard")
    instance = HouseContractTerms.objects.filter(house=house).first()
    form = HouseContractTermsForm(request.POST or None, instance=instance)
    if request.method == "POST" and form.is_valid():
        terms = form.save(commit=False)
        terms.house = house
        terms.save()
        messages.success(request, "Contract terms saved for this house.")
        return redirect("dashboard")
    return render(request, "rentals/form_page.html", {
        "form": form,
        "title": f"Contract terms for {house.title}",
        "title_sw": f"Masharti ya mkataba wa {house.title}",
        "help": "Write the rules and responsibilities agreed for this house. These owner-written terms are copied into each new contract.",
        "help_sw": "Andika kanuni na wajibu mliokubaliana kwa nyumba hii. Masharti haya yatawekwa kwenye kila mkataba mpya.",
        "submit_label": "Save contract terms",
        "submit_label_sw": "Hifadhi masharti ya mkataba",
    })


@owner_required
@transaction.atomic
def issue_contract(request, pk):
    booking = get_object_or_404(
        Booking.objects.select_for_update().select_related(
            "room__house__contract_terms",
            "room__house",
            "renter",
        ),
        pk=pk,
    )
    if booking.room.house.owner_id != request.user.id:
        messages.error(request, "You can only issue contracts for your own houses.")
        return redirect("dashboard")
    if booking.status != Booking.Status.CONFIRMED:
        messages.error(request, "Accept the room request before issuing a contract.")
        return redirect("dashboard")
    if RentalContract.objects.filter(booking=booking).exists():
        messages.error(request, "A contract has already been issued for this room request.")
        return redirect("dashboard")
    terms = HouseContractTerms.objects.filter(house=booking.room.house).first()
    if not terms:
        messages.error(request, "Create this house's contract terms before issuing a contract.")
        return redirect("house_contract_terms", house_pk=booking.room.house_id)

    form = IssueRentalContractForm(
        request.POST or None,
        initial={
            "monthly_rent": booking.room.monthly_price,
            "deposit_amount": 0,
        },
    )
    if request.method == "POST" and form.is_valid():
        house = booking.room.house
        contract = RentalContract.objects.create(
            booking=booking,
            renter_name=(booking.renter.first_name or booking.renter.username)[:120],
            renter_phone=booking.renter.username[:30],
            owner_name=house.owner_name,
            owner_phone=house.owner_phone,
            house_number=house.house_number,
            house_title=house.title,
            house_area=house.location,
            house_address=house.address,
            room_number=booking.room.room_number,
            room_type=booking.room.get_room_type_display(),
            monthly_rent=form.cleaned_data["monthly_rent"],
            deposit_amount=form.cleaned_data["deposit_amount"],
            move_in_date=form.cleaned_data["move_in_date"],
            lease_duration=form.cleaned_data["lease_duration"],
            payment_due_day=form.cleaned_data["payment_due_day"],
            house_rules=terms.house_rules,
            renter_dos=terms.renter_dos,
            renter_donts=terms.renter_donts,
            owner_dos=terms.owner_dos,
            owner_donts=terms.owner_donts,
        )
        Notification.objects.create(
            recipient=booking.renter,
            booking=booking,
            message=f"The rental contract for {house.title}, room {booking.room.room_number}, is ready to download and sign.",
        )
        messages.success(request, "Contract issued. The renter can now download it from their account.")
        return redirect("dashboard")

    return render(request, "rentals/form_page.html", {
        "form": form,
        "title": f"Issue contract for room {booking.room.room_number}",
        "title_sw": f"Toa mkataba wa chumba {booking.room.room_number}",
        "help": "Confirm the negotiated rent, deposit, move-in date, lease duration, and monthly due day before issuing.",
        "help_sw": "Thibitisha kodi, amana, tarehe ya kuhamia, muda wa upangaji na siku ya malipo kabla ya kutoa mkataba.",
        "submit_label": "Issue contract",
        "submit_label_sw": "Toa mkataba",
    })


@login_required
def download_contract(request, pk):
    contract = get_object_or_404(
        RentalContract.objects.select_related("booking__room__house", "booking__renter"),
        pk=pk,
    )
    is_party = (
        contract.booking.renter_id == request.user.id
        or contract.booking.room.house.owner_id == request.user.id
    )
    if not is_party and not request.user.is_staff:
        messages.error(request, "You do not have permission to download this contract.")
        return redirect("dashboard")
    filename = (
        f"contract-{slugify(contract.house_number) or contract.pk}-"
        f"{slugify(contract.room_number) or 'room'}.pdf"
    )
    response = FileResponse(
        build_rental_contract_pdf(contract),
        as_attachment=True,
        filename=filename,
        content_type="application/pdf",
    )
    response["X-Content-Type-Options"] = "nosniff"
    return response


@login_required
def upload_signed_contract(request, pk):
    contract = get_object_or_404(
        RentalContract.objects.select_related("booking__room__house", "booking__renter"),
        pk=pk,
    )
    if user_role(request.user) != UserProfile.Role.RENTER or contract.booking.renter_id != request.user.id:
        messages.error(request, "Only the renter named in this contract can upload the signed PDF.")
        return redirect("dashboard")
    if contract.status != RentalContract.Status.ISSUED:
        messages.error(request, "This contract is not waiting for a signed PDF.")
        return redirect("dashboard")
    form = SignedContractUploadForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        contract.signed_pdf = form.cleaned_data["signed_pdf"]
        contract.status = RentalContract.Status.SIGNED
        contract.signed_uploaded_at = timezone.now()
        contract.save(update_fields=["signed_pdf", "status", "signed_uploaded_at"])
        Notification.objects.create(
            recipient=contract.booking.room.house.owner,
            booking=contract.booking,
            message=f"{contract.renter_name} uploaded the signed contract for {contract.house_title}, room {contract.room_number}.",
        )
        messages.success(request, "Signed contract uploaded. The owner will review it.")
        return redirect("dashboard")
    return render(request, "rentals/form_page.html", {
        "form": form,
        "title": "Upload signed contract",
        "title_sw": "Pakia mkataba uliosainiwa",
        "help": "Upload the signed PDF file. PDF files only; maximum file size is 10 MB.",
        "help_sw": "Pakia faili la PDF lililosainiwa. PDF pekee; ukubwa usizidi MB 10.",
        "submit_label": "Upload signed PDF",
        "submit_label_sw": "Pakia PDF iliyosainiwa",
        "multipart": True,
    })


@owner_required
@transaction.atomic
def complete_contract(request, pk):
    if request.method != "POST":
        return redirect("dashboard")
    contract = get_object_or_404(
        RentalContract.objects.select_for_update().select_related("booking__room__house"),
        pk=pk,
    )
    if contract.booking.room.house.owner_id != request.user.id:
        messages.error(request, "You can only review contracts for your own houses.")
        return redirect("dashboard")
    if contract.status != RentalContract.Status.SIGNED or not contract.signed_pdf:
        messages.error(request, "The renter must upload the signed PDF before you can complete this contract.")
        return redirect("dashboard")
    contract.status = RentalContract.Status.COMPLETE
    contract.completed_at = timezone.now()
    contract.save(update_fields=["status", "completed_at"])
    Notification.objects.create(
        recipient=contract.booking.renter,
        booking=contract.booking,
        message=f"The owner reviewed and completed the contract for {contract.house_title}, room {contract.room_number}.",
    )
    messages.success(request, "Contract marked complete.")
    return redirect("dashboard")


@login_required
def download_signed_contract(request, pk):
    contract = get_object_or_404(
        RentalContract.objects.select_related("booking__room__house", "booking__renter"),
        pk=pk,
    )
    is_party = (
        contract.booking.renter_id == request.user.id
        or contract.booking.room.house.owner_id == request.user.id
    )
    if not is_party and not request.user.is_staff:
        messages.error(request, "You do not have permission to download this signed contract.")
        return redirect("dashboard")
    if not contract.signed_pdf:
        raise Http404("Signed contract PDF not found.")
    filename = f"signed-contract-{contract.pk}.pdf"
    response = FileResponse(
        contract.signed_pdf.open("rb"),
        as_attachment=True,
        filename=filename,
        content_type="application/pdf",
    )
    response["X-Content-Type-Options"] = "nosniff"
    return response
