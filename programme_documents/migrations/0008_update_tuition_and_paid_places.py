from django.db import migrations, models


# Previous seeded fees per semester: full-time and correspondence.
PREVIOUS_FEES = {
    '38.03.01': (167000, 83500),
    '09.03.01': (180000, 90000),
    '40.03.01': (210000, 105600),
    '38.04.01': (125000, 69300),
    '09.04.01': (143000, 71500),
    '40.04.01': (180000, 100100),
    '5.2.3': (210000, 171600),
    '1.2.1': (190000, 95000),
    '5.1.2': (158000, 79000),
}


def replace_seeded_fees(apps, schema_editor, *, reverse=False):
    programme = apps.get_model('programme_documents', 'ProgrammeAdmission')
    records = programme.objects.using(schema_editor.connection.alias)
    for code, (full_time, correspondence) in PREVIOUS_FEES.items():
        new_full_time = full_time * 3 // 2
        old = dict(full_time_fee=full_time, part_time_fee=full_time, correspondence_fee=correspondence)
        new = dict(
            full_time_fee=new_full_time,
            part_time_fee=new_full_time,
            correspondence_fee=new_full_time * 4 // 5,
        )
        before, after = (new, old) if reverse else (old, new)
        records.filter(programme=code, **before).update(**after)
    previous_paid, new_paid = (None, 2) if reverse else (2, None)
    records.filter(programme='5.1.2', paid=previous_paid).update(paid=new_paid)


def restore_seeded_fees(apps, schema_editor):
    replace_seeded_fees(apps, schema_editor, reverse=True)


class Migration(migrations.Migration):
    dependencies = [('programme_documents', '0007_unpublish_reference_pdfs')]
    operations = [
        migrations.AlterModelOptions(
            name='degreeadmission',
            options={
                'ordering': ['degree'],
                'verbose_name': 'Ранняя оплата и грант по уровню обучения',
                'verbose_name_plural': 'Ранняя оплата и гранты по уровням обучения',
            },
        ),
        migrations.AlterField(
            model_name='degreeadmission', name='discount',
            field=models.PositiveIntegerField('Стоимость при ранней оплате, ₽ в год', default=0),
        ),
        migrations.AlterField(
            model_name='degreeadmission', name='discount_deadline',
            field=models.DateField('Последний день ранней оплаты', blank=True, null=True),
        ),
        migrations.AlterField(
            model_name='degreeadmission', name='discount_full_time',
            field=models.BooleanField('Ранняя оплата для очной формы', default=True),
        ),
        migrations.AlterField(
            model_name='degreeadmission', name='discount_part_time',
            field=models.BooleanField('Ранняя оплата для очно-заочной формы', default=True),
        ),
        migrations.AlterField(
            model_name='degreeadmission', name='discount_correspondence',
            field=models.BooleanField('Ранняя оплата для заочной формы', default=True),
        ),
        migrations.AlterField(
            model_name='programmeadmission', name='paid',
            field=models.PositiveIntegerField('Платные места', blank=True, null=True),
        ),
        migrations.RunPython(replace_seeded_fees, restore_seeded_fees),
    ]
