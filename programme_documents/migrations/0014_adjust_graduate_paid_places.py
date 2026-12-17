from django.db import migrations


PAID_PLACES = {
    '38.04.01': (12, 29),
    '09.04.01': (20, 50),
    '40.04.01': (16, 116),
    '5.2.3': (116, 15),
    '1.2.1': (200, 25),
    '5.1.2': (10, 58),
}


def update_paid_places(apps, schema_editor, *, reverse=False):
    programme = apps.get_model('programme_documents', 'ProgrammeAdmission')
    records = programme.objects.using(schema_editor.connection.alias)
    for code, (previous, current) in PAID_PLACES.items():
        before, after = (current, previous) if reverse else (previous, current)
        records.filter(programme=code, paid=before).update(paid=after)


def restore_paid_places(apps, schema_editor):
    update_paid_places(apps, schema_editor, reverse=True)


class Migration(migrations.Migration):
    dependencies = [('programme_documents', '0013_estimate_information_law_paid_places')]
    operations = [migrations.RunPython(update_paid_places, restore_paid_places)]
