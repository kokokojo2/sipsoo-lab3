from django.contrib.auth.hashers import make_password
from django.db import migrations

USERS = [
    ("alice", "alice-pass-1"),
    ("bob", "bob-pass-2"),
    ("carol", "carol-pass-3"),
]


def create_users(apps, schema_editor):
    User = apps.get_model("auth", "User")
    for username, password in USERS:
        User.objects.create(username=username, password=make_password(password))


def remove_users(apps, schema_editor):
    User = apps.get_model("auth", "User")
    User.objects.filter(username__in=[name for name, _ in USERS]).delete()


class Migration(migrations.Migration):
    dependencies = [
        ("auth", "0012_alter_user_first_name_max_length"),
    ]

    operations = [
        migrations.RunPython(create_users, remove_users),
    ]
