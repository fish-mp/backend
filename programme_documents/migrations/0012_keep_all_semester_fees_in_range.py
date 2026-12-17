from django.db import migrations


FULL_TIME_FEES = {
    '38.04.01': (140000, 175000),
    '38.03.01': (170000, 187500),
    '09.03.01': (179000, 191500),
    '09.04.01': (153000, 180500),
    '40.04.01': (179000, 191500),
    '1.2.1': (186000, 194000),
    '5.1.2': (163000, 184500),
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
    dependencies = [('programme_documents', '0011_redistribute_semester_tuition')]
    operations = [migrations.RunPython(update_seeded_fees, restore_seeded_fees)]
