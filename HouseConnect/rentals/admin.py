from django.contrib import admin
from django.urls import reverse
from django.utils.html import format_html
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

class HouseImageInline(admin.TabularInline):
    model = HouseImage
    extra = 1
    max_num = 3

class RoomImageInline(admin.TabularInline):
    model = RoomImage
    extra = 1
    max_num = 3

@admin.register(House)
class HouseAdmin(admin.ModelAdmin):
    list_display = ("house_number", "title", "location", "owner_name", "category")
    list_filter = ("location", "category")
    inlines = [HouseImageInline]

@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = ("house", "room_number", "room_type", "monthly_price", "status")
    list_filter = ("status", "room_type")
    inlines = [RoomImageInline]

admin.site.register(Booking)
admin.site.register(Notification)


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "role")
    list_filter = ("role",)
    search_fields = ("user__username", "user__first_name")


@admin.register(HouseContractTerms)
class HouseContractTermsAdmin(admin.ModelAdmin):
    list_display = ("house", "updated_at")
    search_fields = ("house__house_number", "house__title")


@admin.register(RentalContract)
class RentalContractAdmin(admin.ModelAdmin):
    list_display = ("house_number", "room_number", "renter_name", "status", "issued_at", "signed_document")
    list_filter = ("status", "issued_at")
    search_fields = ("house_number", "renter_name", "renter_phone", "owner_name", "owner_phone")
    exclude = ("signed_pdf",)
    readonly_fields = tuple(
        field.name for field in RentalContract._meta.fields if field.name != "signed_pdf"
    ) + ("signed_document",)

    @admin.display(description="Signed PDF")
    def signed_document(self, contract):
        if not contract.signed_pdf:
            return "Not uploaded"
        url = reverse("download_signed_contract", args=[contract.pk])
        return format_html('<a href="{}">Download signed PDF</a>', url)
