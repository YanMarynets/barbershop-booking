from django.db import migrations


def assign_permissions(apps, schema_editor):
    Group = apps.get_model("auth", "Group")
    Permission = apps.get_model("auth", "Permission")
    ContentType = apps.get_model("contenttypes", "ContentType")

    clients = Group.objects.get(name="clients")
    barbers = Group.objects.get(name="barbers")

    content_type, _ = ContentType.objects.get_or_create(
        app_label="bookings",
        model="booking",
    )

    add_permission, _ = Permission.objects.get_or_create(
        codename="add_booking",
        content_type=content_type,
        defaults={"name": "Can add booking"},
    )
    view_permission, _ = Permission.objects.get_or_create(
        codename="view_booking",
        content_type=content_type,
        defaults={"name": "Can view booking"},
    )
    change_permission, _ = Permission.objects.get_or_create(
        codename="change_booking",
        content_type=content_type,
        defaults={"name": "Can change booking"},
    )

    clients.permissions.add(add_permission)
    barbers.permissions.add(
        view_permission,
        change_permission
    )


class Migration(migrations.Migration):

    dependencies = [
        ("users", "0002_create_user_groups"),
        ("bookings", "0002_initial"),
        ("contenttypes", "0002_remove_content_type_name"),
    ]

    operations = [
        migrations.RunPython(assign_permissions, migrations.RunPython.noop),
    ]
