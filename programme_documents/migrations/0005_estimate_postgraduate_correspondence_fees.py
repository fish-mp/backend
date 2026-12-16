from decimal import Decimal, ROUND_HALF_UP

from django.db import migrations


# Comparable annual rates, in roubles. IFL quotes whole-programme fees over 3 and 4 years.
REFERENCES = {
    '5.2.3': (435_000 // 3, 430_000 // 4),  # IFL, 2026/27.
    '1.2.1': (170_120, 33_070),  # KGASU, 09.06.01, fourth year 2024/25.
    '5.1.2': (349_950, 154_326),  # University of the Prosecutor's Office, 2026 intake.
}


def seed_correspondence_fees(apps, schema_editor):
    ProgrammeAdmission = apps.get_model('programme_documents', 'ProgrammeAdmission')
    programmes = ProgrammeAdmission.objects.using(schema_editor.connection.alias)
    rows = programmes.filter(programme__in=REFERENCES, correspondence_fee__isnull=True)
    for row in rows:
        full_time, correspondence = REFERENCES[row.programme]
        estimate = Decimal(row.full_time_fee) * correspondence / full_time
        rounded = estimate.quantize(Decimal('1E3'), rounding=ROUND_HALF_UP)
        programmes.filter(pk=row.pk, correspondence_fee__isnull=True).update(
            correspondence_fee=int(rounded * Decimal('1.10')),
        )


class Migration(migrations.Migration):
    dependencies = [('programme_documents', '0004_restore_postgraduate_forms')]
    operations = [migrations.RunPython(seed_correspondence_fees, migrations.RunPython.noop)]
