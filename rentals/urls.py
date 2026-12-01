from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("register/", views.register, name="register"),
    path("login/", views.phone_login, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("house/<int:pk>/", views.house_detail, name="house_detail"),
    path("room/<int:pk>/hold/", views.hold_room, name="hold_room"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("house/new/", views.house_create, name="house_create"),
    path("house/<int:house_pk>/room/new/", views.room_create, name="room_create"),
    path("house/<int:house_pk>/photo/", views.house_image_add, name="house_image_add"),
    path("room/<int:room_pk>/photo/", views.room_image_add, name="room_image_add"),
    path("booking/<int:pk>/release/", views.release_booking, name="release_booking"),
]
