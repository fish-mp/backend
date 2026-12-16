from django.db import migrations
from django.db.models import F
from django.db.models.functions import Ceil


def raise_low_correspondence_fees(apps, schema_editor):
    ProgrammeAdmission = apps.get_model('programme_documents', 'ProgrammeAdmission')
    ProgrammeAdmission.objects.using(schema_editor.connection.alias).filter(
        correspondence_fee__lt=Ceil(F('full_time_fee') * 0.5),
    ).update(correspondence_fee=Ceil(F('full_time_fee') * 0.5))


class Migration(migrations.Migration):
    dependencies = [('programme_documents', '0005_estimate_postgraduate_correspondence_fees')]
    operations = [migrations.RunPython(raise_low_correspondence_fees, migrations.RunPython.noop)]
