from django.contrib import admin
from .models import Booking, House, HouseImage, Notification, Room, RoomImage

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
