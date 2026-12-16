from django.db import migrations


INITIAL_LEVELS = {
    "bachelor": dict(
        discount=280000,
        discount_deadline_ru="13 августа",
        discount_deadline_en="13 August",
        discount_part_time=True,
        discount_correspondence=True,
        grant_ru="Возможно обучение за счет вуза",
        grant_en="University-funded study may be available",
    ),
    "masters": dict(
        discount=250000,
        discount_deadline_ru="13 августа",
        discount_deadline_en="13 August",
        discount_part_time=True,
        discount_correspondence=True,
        grant_ru="Возможно обучение за счет вуза",
        grant_en="University-funded study may be available",
    ),
    "postgraduate": dict(
        discount=250000,
        discount_deadline_ru="13 августа",
        discount_deadline_en="13 August",
        discount_part_time=False,
        discount_correspondence=False,
        grant_ru="Возможно обучение за счет вуза",
        grant_en="University-funded study may be available",
    ),
}

INITIAL_PROGRAMMES = {
    "38.03.01": dict(
        full_time_fee=167000,
        full_time_months=48,
        part_time_fee=167000,
        part_time_months=48,
        correspondence_fee=74800,
        correspondence_months=54,
        budget=10,
        paid=116,
        exams_ru="ЕГЭ: профильная математика и русский язык. Предмет по выбору: обществознание или информатика.",
        exams_en="Unified State Exam: advanced mathematics and Russian. Elective: social studies or computer science.",
        minimum_ru="Минимум — 45 баллов по каждому предмету.",
        minimum_en="Minimum: 45 points per subject.",
    ),
    "09.03.01": dict(
        full_time_fee=180000,
        full_time_months=48,
        part_time_fee=180000,
        part_time_months=48,
        correspondence_fee=67100,
        correspondence_months=54,
        budget=10,
        paid=200,
        exams_ru="ЕГЭ: профильная математика и русский язык. Предмет по выбору: информатика или физика.",
        exams_en="Unified State Exam: advanced mathematics and Russian. Elective: computer science or physics.",
        minimum_ru="Минимум — 45 баллов по каждому предмету.",
        minimum_en="Minimum: 45 points per subject.",
    ),
    "40.03.01": dict(
        full_time_fee=210000,
        full_time_months=48,
        part_time_fee=210000,
        part_time_months=48,
        correspondence_fee=105600,
        correspondence_months=54,
        budget=10,
        paid=462,
        exams_ru="ЕГЭ: обществознание и русский язык. Предмет по выбору: история или иностранный язык.",
        exams_en="Unified State Exam: social studies and Russian. Elective: history or a foreign language.",
        minimum_ru="Минимум — 45 баллов по каждому предмету.",
        minimum_en="Minimum: 45 points per subject.",
        format_note_ru="Заочная форма доступна на базе высшего или профильного среднего профессионального образования.",
        format_note_en="Correspondence study requires prior higher education or a relevant vocational qualification.",
    ),
    "38.04.01": dict(
        full_time_fee=125000,
        full_time_months=24,
        part_time_fee=125000,
        part_time_months=24,
        correspondence_fee=69300,
        correspondence_months=30,
        budget=8,
        paid=12,
        exams_ru="Комплексный экзамен (собеседование + тест).",
        exams_en="Comprehensive exam (interview + test).",
        minimum_ru="",
        minimum_en="",
    ),
    "09.04.01": dict(
        full_time_fee=143000,
        full_time_months=24,
        part_time_fee=143000,
        part_time_months=24,
        correspondence_fee=62700,
        correspondence_months=30,
        budget=15,
        paid=20,
        exams_ru="Комплексный экзамен (собеседование + тест).",
        exams_en="Comprehensive exam (interview + test).",
        minimum_ru="",
        minimum_en="",
    ),
    "40.04.01": dict(
        full_time_fee=180000,
        full_time_months=24,
        part_time_fee=180000,
        part_time_months=24,
        correspondence_fee=100100,
        correspondence_months=30,
        budget=5,
        paid=16,
        exams_ru="Комплексный экзамен (собеседование + тест).",
        exams_en="Comprehensive exam (interview + test).",
        minimum_ru="",
        minimum_en="",
    ),
    "5.2.3": dict(
        full_time_fee=210000,
        full_time_months=36,
        part_time_fee=None,
        part_time_months=None,
        correspondence_fee=None,
        correspondence_months=None,
        budget=3,
        paid=116,
        exams_ru="Экзамен (собеседование + портфолио).",
        exams_en="Exam (interview + portfolio).",
        minimum_ru="",
        minimum_en="",
    ),
    "1.2.1": dict(
        full_time_fee=190000,
        full_time_months=36,
        part_time_fee=None,
        part_time_months=None,
        correspondence_fee=None,
        correspondence_months=None,
        budget=3,
        paid=200,
        exams_ru="Экзамен (собеседование + портфолио).",
        exams_en="Exam (interview + portfolio).",
        minimum_ru="",
        minimum_en="",
    ),
    "5.1.2": dict(
        full_time_fee=158000,
        full_time_months=36,
        part_time_fee=None,
        part_time_months=None,
        correspondence_fee=None,
        correspondence_months=None,
        budget=3,
        paid=2,
        exams_ru="Экзамен (собеседование + портфолио).",
        exams_en="Exam (interview + portfolio).",
        minimum_ru="",
        minimum_en="",
    ),
}


def seed_admissions(apps, schema_editor):
    alias = schema_editor.connection.alias
    DegreeAdmission = apps.get_model('programme_documents', 'DegreeAdmission')
    ProgrammeAdmission = apps.get_model('programme_documents', 'ProgrammeAdmission')
    for degree, values in INITIAL_LEVELS.items():
        DegreeAdmission.objects.using(alias).get_or_create(degree=degree, defaults=values)
    for programme, values in INITIAL_PROGRAMMES.items():
        ProgrammeAdmission.objects.using(alias).get_or_create(
            programme=programme,
            defaults={
                **values,
                'international_ru': 'Паспорт, документ об образовании и заверенные переводы.',
                'international_en': 'Passport, education certificate and certified translations.',
            },
        )


class Migration(migrations.Migration):
    dependencies = [('programme_documents', '0002_degreeadmission_programmeadmission_and_more')]
    operations = [migrations.RunPython(seed_admissions, migrations.RunPython.noop)]
