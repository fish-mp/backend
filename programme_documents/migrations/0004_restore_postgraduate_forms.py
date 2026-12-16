from django.db import migrations
from django.db.models import F


def restore_forms(apps, schema_editor):
    programmes = apps.get_model('programme_documents', 'ProgrammeAdmission')
    levels = apps.get_model('programme_documents', 'DegreeAdmission')
    alias = schema_editor.connection.alias
    postgraduate = programmes.objects.using(alias).filter(programme__in=('5.2.3', '1.2.1', '5.1.2'))
    postgraduate.filter(part_time_months__isnull=True, part_time_fee__isnull=True).update(
        part_time_months=F('full_time_months'), part_time_fee=F('full_time_fee'),
    )
    postgraduate.filter(correspondence_months__isnull=True).update(correspondence_months=48)
    levels.objects.using(alias).filter(degree='postgraduate').update(
        discount_part_time=True, discount_correspondence=True,
    )


class Migration(migrations.Migration):
    dependencies = [('programme_documents', '0003_seed_current_admissions')]
    operations = [migrations.RunPython(restore_forms, migrations.RunPython.noop)]
