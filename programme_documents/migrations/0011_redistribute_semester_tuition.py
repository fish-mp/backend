from django.db import migrations


FULL_TIME_FEES = {
    '38.04.01': (187500, 140000),
    '38.03.01': (198000, 170000),
    '09.03.01': (198500, 179000),
    '09.04.01': (193000, 153000),
    '40.04.01': (198500, 179000),
    '1.2.1': (199000, 186000),
    '5.1.2': (197000, 163000),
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
    dependencies = [('programme_documents', '0010_lower_semester_tuition_ceiling')]
    operations = [migrations.RunPython(update_seeded_fees, restore_seeded_fees)]
