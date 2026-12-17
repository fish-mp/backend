from django.db import migrations


FULL_TIME_FEES = {
    '38.03.01': (250500, 240000),
    '09.03.01': (270000, 243000),
    '40.03.01': (315000, 250000),
    '40.04.01': (270000, 243000),
    '5.2.3': (315000, 250000),
    '1.2.1': (285000, 246000),
}


def study_fees(full_time):
    return {
        'full_time_fee': full_time,
        'part_time_fee': full_time,
        'correspondence_fee': full_time * 4 // 5,
    }


def update_seeded_fees(apps, schema_editor, *, reverse=False):
    programme = apps.get_model('programme_documents', 'ProgrammeAdmission')
    records = programme.objects.using(schema_editor.connection.alias)
    for code, (previous, current) in FULL_TIME_FEES.items():
        before, after = (current, previous) if reverse else (previous, current)
        records.filter(programme=code, **study_fees(before)).update(**study_fees(after))


def restore_seeded_fees(apps, schema_editor):
    update_seeded_fees(apps, schema_editor, reverse=True)


class Migration(migrations.Migration):
    dependencies = [('programme_documents', '0008_update_tuition_and_paid_places')]
    operations = [migrations.RunPython(update_seeded_fees, restore_seeded_fees)]
