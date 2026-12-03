from django.db import migrations

SUBSCRIPTIONS = [
    (1, "premium"),
    (2, "free"),
    (3, "premium"),
]


def load_subscriptions(apps, schema_editor):
    Subscription = apps.get_model("api", "Subscription")
    for user_id, plan in SUBSCRIPTIONS:
        Subscription.objects.create(user_id=user_id, plan=plan)


def clear_subscriptions(apps, schema_editor):
    apps.get_model("api", "Subscription").objects.all().delete()


class Migration(migrations.Migration):
    dependencies = [
        ("api", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(load_subscriptions, clear_subscriptions),
    ]
