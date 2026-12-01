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
    path("house/<int:house_pk>/contract-terms/", views.house_contract_terms, name="house_contract_terms"),
    path("house/new/", views.house_create, name="house_create"),
    path("house/<int:house_pk>/room/new/", views.room_create, name="room_create"),
    path("house/<int:house_pk>/photo/", views.house_image_add, name="house_image_add"),
    path("room/<int:room_pk>/photo/", views.room_image_add, name="room_image_add"),
    path("booking/<int:pk>/accept/", views.accept_booking, name="accept_booking"),
    path("booking/<int:pk>/contract/issue/", views.issue_contract, name="issue_contract"),
    path("booking/<int:pk>/release/", views.release_booking, name="release_booking"),
    path("rental-contract/<int:pk>/download/", views.download_contract, name="download_contract"),
    path("rental-contract/<int:pk>/upload-signed/", views.upload_signed_contract, name="upload_signed_contract"),
    path("rental-contract/<int:pk>/complete/", views.complete_contract, name="complete_contract"),
    path("rental-contract/<int:pk>/signed-download/", views.download_signed_contract, name="download_signed_contract"),
]
