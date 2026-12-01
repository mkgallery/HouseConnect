from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


def create_profiles_for_existing_owners(apps, schema_editor):
    House = apps.get_model("rentals", "House")
    UserProfile = apps.get_model("rentals", "UserProfile")
    database = schema_editor.connection.alias

    owner_ids = House.objects.using(database).values_list("owner_id", flat=True).distinct()
    for owner_id in owner_ids:
        UserProfile.objects.using(database).get_or_create(
            user_id=owner_id,
            defaults={"role": "owner"},
        )


class Migration(migrations.Migration):

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ("rentals", "0001_initial"),
    ]

    operations = [
        migrations.CreateModel(
            name="UserProfile",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                (
                    "role",
                    models.CharField(
                        choices=[
                            ("renter", "Renter — looking for a house"),
                            ("owner", "House owner — listing a house"),
                        ],
                        default="renter",
                        max_length=10,
                    ),
                ),
                (
                    "user",
                    models.OneToOneField(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="profile",
                        to=settings.AUTH_USER_MODEL,
                    ),
                ),
            ],
        ),
        migrations.RunPython(create_profiles_for_existing_owners, migrations.RunPython.noop),
    ]
