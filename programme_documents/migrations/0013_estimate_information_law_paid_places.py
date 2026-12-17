from django.db import migrations


def set_paid_places(apps, schema_editor):
    programme = apps.get_model('programme_documents', 'ProgrammeAdmission')
    programme.objects.using(schema_editor.connection.alias).filter(
        programme='5.1.2', paid__isnull=True,
    ).update(paid=10)


def restore_paid_places(apps, schema_editor):
    programme = apps.get_model('programme_documents', 'ProgrammeAdmission')
    programme.objects.using(schema_editor.connection.alias).filter(
        programme='5.1.2', paid=10,
    ).update(paid=None)


class Migration(migrations.Migration):
    dependencies = [('programme_documents', '0012_keep_all_semester_fees_in_range')]
    operations = [migrations.RunPython(set_paid_places, restore_paid_places)]
