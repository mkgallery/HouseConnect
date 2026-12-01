from django.conf import settings
from django.db import migrations


def create_profiles_for_existing_users(apps, schema_editor):
    UserProfile = apps.get_model("rentals", "UserProfile")
    House = apps.get_model("rentals", "House")
    user_app, user_model = settings.AUTH_USER_MODEL.split(".")
    User = apps.get_model(user_app, user_model)
    database = schema_editor.connection.alias

    profiled_user_ids = set(
        UserProfile.objects.using(database).values_list("user_id", flat=True)
    )
    owner_ids = set(
        House.objects.using(database).values_list("owner_id", flat=True).distinct()
    )
    user_ids = User.objects.using(database).values_list("pk", flat=True).iterator()
    profiles = []
    for user_id in user_ids:
        if user_id in profiled_user_ids:
            continue
        profiles.append(UserProfile(
            user_id=user_id,
            role="owner" if user_id in owner_ids else "renter",
        ))
        if len(profiles) == 1000:
            UserProfile.objects.using(database).bulk_create(profiles)
            profiles.clear()
    if profiles:
        UserProfile.objects.using(database).bulk_create(profiles)


class Migration(migrations.Migration):

    dependencies = [
        ("rentals", "0002_userprofile"),
    ]

    operations = [
        migrations.RunPython(create_profiles_for_existing_users, migrations.RunPython.noop),
    ]
