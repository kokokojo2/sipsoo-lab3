from django.db import migrations

EXPLANATIONS = {
    1: "Знак «Дати дорогу» зобов'язує поступитися дорогою транспорту, що рухається по головній дорозі.",
    2: 'Перед знаком «Stop» необхідно повністю зупинитися перед лінією зупинки й лише потім продовжити рух.',
    5: 'Суцільна лінія розмітки не можна перетинати, оскільки вона розділяє зустрічні потоки руху.',
    9: 'На нерегульованому перехресті рівнозначних доріг перевагу має водій, що наближається справа.',
    13: 'У населеному пункті максимально дозволена швидкість легкового автомобіля становить 50 км/год.',
}


def load_explanations(apps, schema_editor):
    Explanation = apps.get_model("api", "Explanation")
    for question_id, text in EXPLANATIONS.items():
        Explanation.objects.create(question_id=question_id, text=text)


def clear_explanations(apps, schema_editor):
    apps.get_model("api", "Explanation").objects.all().delete()


class Migration(migrations.Migration):
    dependencies = [
        ("api", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(load_explanations, clear_explanations),
    ]
