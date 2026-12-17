from django.db import migrations


FULL_TIME_FEES = {
    '38.03.01': (240000, 198000),
    '09.03.01': (243000, 198500),
    '40.03.01': (250000, 200000),
    '09.04.01': (214500, 193000),
    '40.04.01': (243000, 198500),
    '5.2.3': (250000, 200000),
    '1.2.1': (246000, 199000),
    '5.1.2': (237000, 197000),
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
    dependencies = [('programme_documents', '0009_cap_seeded_semester_tuition')]
    operations = [migrations.RunPython(update_seeded_fees, restore_seeded_fees)]
