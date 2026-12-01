from datetime import timedelta
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.core.validators import MaxValueValidator, MinValueValidator
from django.utils import timezone
from .storage import PrivateContractStorage


class UserProfile(models.Model):
    class Role(models.TextChoices):
        RENTER = "renter", "Renter — looking for a house"
        OWNER = "owner", "House owner — listing a house"

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile")
    role = models.CharField(max_length=10, choices=Role.choices, default=Role.RENTER)

    def __str__(self):
        return f"{self.user} ({self.get_role_display()})"


class House(models.Model):
    class Category(models.TextChoices):
        SINGLE = "single", "Single room"
        DOUBLE = "double", "Double room"
        MASTER = "master", "Master room"
        APARTMENT = "apartment", "Apartment"

    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="houses")
    house_number = models.CharField(max_length=50, unique=True)
    owner_name = models.CharField(max_length=120)
    owner_phone = models.CharField(max_length=30)
    title = models.CharField(max_length=150)
    location = models.CharField(max_length=150, db_index=True)
    address = models.CharField(max_length=255, blank=True)
    category = models.CharField(max_length=20, choices=Category.choices)
    description = models.TextField()
    road_distance = models.CharField(max_length=100, blank=True, help_text="Example: 300 m from Morogoro Road")
    water_bill = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    electricity_bill = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    other_contribution = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.house_number} — {self.title}"

    @property
    def has_available_room(self):
        return self.rooms.filter(status=Room.Status.AVAILABLE).exists()


class HouseContractTerms(models.Model):
    house = models.OneToOneField(House, on_delete=models.CASCADE, related_name="contract_terms")
    house_rules = models.TextField()
    renter_dos = models.TextField()
    renter_donts = models.TextField()
    owner_dos = models.TextField()
    owner_donts = models.TextField()
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Contract terms for {self.house}"


class HouseImage(models.Model):
    house = models.ForeignKey(House, on_delete=models.CASCADE, related_name="images")
    image = models.ImageField(upload_to="houses/")
    caption = models.CharField(max_length=100, blank=True)

    def clean(self):
        if not self.pk and self.house_id and self.house.images.count() >= 3:
            raise ValidationError("A house can have a maximum of 3 exterior images.")


class Room(models.Model):
    class Status(models.TextChoices):
        AVAILABLE = "available", "Available"
        HELD = "held", "Held"
        OCCUPIED = "occupied", "Occupied"

    house = models.ForeignKey(House, on_delete=models.CASCADE, related_name="rooms")
    room_number = models.CharField(max_length=50)
    room_type = models.CharField(max_length=20, choices=House.Category.choices)
    monthly_price = models.DecimalField(max_digits=10, decimal_places=2)
    details = models.TextField(blank=True)
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.AVAILABLE)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["house", "room_number"], name="unique_room_number_per_house")]
        ordering = ["room_number"]

    def __str__(self):
        return f"{self.house.house_number} / {self.room_number}"


class RoomImage(models.Model):
    room = models.ForeignKey(Room, on_delete=models.CASCADE, related_name="images")
    image = models.ImageField(upload_to="rooms/")
    caption = models.CharField(max_length=100, blank=True)

    def clean(self):
        if not self.pk and self.room_id and self.room.images.count() >= 3:
            raise ValidationError("A room can have at most 3 images.")


class Booking(models.Model):
    class Status(models.TextChoices):
        HELD = "held", "Held — waiting for owner"
        CONFIRMED = "confirmed", "Confirmed"
        RELEASED = "released", "Released by owner"

    room = models.ForeignKey(Room, on_delete=models.PROTECT, related_name="bookings")
    renter = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="bookings")
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.HELD)
    held_until = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    @classmethod
    def create_hold(cls, room, renter):
        if room.status != Room.Status.AVAILABLE:
            raise ValidationError("This room is no longer available.")
        booking = cls.objects.create(room=room, renter=renter, held_until=timezone.now() + timedelta(hours=6))
        room.status = Room.Status.HELD
        room.save(update_fields=["status"])
        Notification.objects.create(
            recipient=room.house.owner,
            message=f"{renter.first_name or renter.username} requested room {room.room_number} at {room.house.title}. Please call {renter.username}.",
            booking=booking,
        )
        return booking

    def release_by_owner(self):
        if self.status != self.Status.HELD:
            raise ValidationError("Only a pending room request can be released.")
        self.status = self.Status.RELEASED
        self.save(update_fields=["status", "updated_at"])
        self.room.status = Room.Status.AVAILABLE
        self.room.save(update_fields=["status"])


class RentalContract(models.Model):
    class Status(models.TextChoices):
        ISSUED = "issued", "Issued — waiting for renter signature"
        SIGNED = "signed", "Signed — waiting for owner review"
        COMPLETE = "complete", "Complete"

    booking = models.OneToOneField(Booking, on_delete=models.PROTECT, related_name="rental_contract")
    renter_name = models.CharField(max_length=120)
    renter_phone = models.CharField(max_length=30)
    owner_name = models.CharField(max_length=120)
    owner_phone = models.CharField(max_length=30)
    house_number = models.CharField(max_length=50)
    house_title = models.CharField(max_length=150)
    house_area = models.CharField(max_length=150)
    house_address = models.CharField(max_length=255, blank=True)
    room_number = models.CharField(max_length=50)
    room_type = models.CharField(max_length=20)
    monthly_rent = models.DecimalField(max_digits=10, decimal_places=2)
    deposit_amount = models.DecimalField(max_digits=10, decimal_places=2)
    move_in_date = models.DateField()
    lease_duration = models.CharField(max_length=100)
    payment_due_day = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(31)],
    )
    house_rules = models.TextField()
    renter_dos = models.TextField()
    renter_donts = models.TextField()
    owner_dos = models.TextField()
    owner_donts = models.TextField()
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.ISSUED)
    signed_pdf = models.FileField(
        storage=PrivateContractStorage(),
        upload_to="signed/",
        blank=True,
    )
    issued_at = models.DateTimeField(auto_now_add=True)
    signed_uploaded_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-issued_at"]

    def __str__(self):
        return f"Contract {self.pk} — {self.house_number}/{self.room_number}"


class Notification(models.Model):
    recipient = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="notifications")
    booking = models.ForeignKey(Booking, null=True, blank=True, on_delete=models.CASCADE, related_name="notifications")
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
