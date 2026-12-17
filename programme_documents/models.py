from django.core.exceptions import ValidationError
from django.db import models


# Programme codes are also the identifiers used by the Genesis catalogue.
PROGRAMMES = {
    'Бакалавриат': {
        '38.03.01': '38.03.01 — Экономика',
        '09.03.01': '09.03.01 — Технологии искусственного интеллекта',
        '40.03.01': '40.03.01 — Информационное право',
    },
    'Магистратура': {
        '38.04.01': '38.04.01 — Экономика',
        '09.04.01': '09.04.01 — Искусственный интеллект и анализ данных',
        '40.04.01': '40.04.01 — Информационное право',
    },
    'Аспирантура': {
        '5.2.3': '5.2.3 — Региональная и отраслевая экономика',
        '1.2.1': '1.2.1 — Искусственный интеллект и машинное обучение',
        '5.1.2': '5.1.2 — Информационное право (профиль публично-правовых наук)',
    },
}


class Degree(models.TextChoices):
    BACHELOR = 'bachelor', 'Бакалавриат'
    MASTERS = 'masters', 'Магистратура'
    POSTGRADUATE = 'postgraduate', 'Аспирантура'


class ProgrammeDocument(models.Model):
    class Kind(models.TextChoices):
        STANDARD = 'standard', 'Образовательный стандарт (ФГОС ВО)'
        PROGRAMME_PASSPORT = 'programme_passport', 'Паспорт образовательной программы'
        RESEARCH_PASSPORT = 'research_passport', 'Паспорт научной специальности'
        OTHER = 'other', 'Другой документ'

    programme = models.CharField('Программа', max_length=8, choices=PROGRAMMES)
    kind = models.CharField('Вид документа', max_length=20, choices=Kind)
    filename = models.CharField('Имя файла', max_length=255, editable=False)
    pdf = models.BinaryField('Содержимое PDF', editable=False)
    is_public = models.BooleanField('Показывать на карточке сайта', default=False)
    updated_at = models.DateTimeField('Обновлён', auto_now=True)

    class Meta:
        verbose_name = 'Документ программы'
        verbose_name_plural = 'Документы программ'
        ordering = ['programme', 'kind']
        constraints = [
            models.UniqueConstraint(
                fields=['programme', 'kind'], name='unique_genesis_programme_document_kind'
            ),
        ]

    def clean(self):
        super().clean()
        postgraduate = self.programme in PROGRAMMES['Аспирантура']
        if self.kind == self.Kind.RESEARCH_PASSPORT and not postgraduate:
            raise ValidationError({
                'kind': 'Паспорт научной специальности относится к аспирантуре.',
            })
        if self.kind == self.Kind.STANDARD and postgraduate:
            raise ValidationError({
                'kind': 'Для аспирантуры выберите паспорт научной специальности или другой документ.',
            })

    def __str__(self):
        return f'{self.get_programme_display()} · {self.get_kind_display()}'


class ProgrammeAdmission(models.Model):
    programme = models.CharField('Программа', max_length=8, choices=PROGRAMMES, unique=True)
    full_time_fee = models.PositiveIntegerField('Очная · рублей за семестр')
    full_time_months = models.PositiveIntegerField('Очная · срок в месяцах')
    part_time_fee = models.PositiveIntegerField('Очно-заочная · рублей за семестр', blank=True, null=True)
    part_time_months = models.PositiveIntegerField('Очно-заочная · срок в месяцах', blank=True, null=True)
    correspondence_fee = models.PositiveIntegerField('Заочная · рублей за семестр', blank=True, null=True)
    correspondence_months = models.PositiveIntegerField('Заочная · срок в месяцах', blank=True, null=True)
    budget = models.PositiveIntegerField('Бюджетные места')
    paid = models.PositiveIntegerField('Платные места', blank=True, null=True)
    exams_ru = models.TextField('Вступительные испытания · RU')
    exams_en = models.TextField('Вступительные испытания · EN', blank=True)
    minimum_ru = models.TextField('Минимальные баллы · RU', blank=True)
    minimum_en = models.TextField('Минимальные баллы · EN', blank=True)
    international_ru = models.TextField('Приём иностранных граждан · RU')
    international_en = models.TextField('Приём иностранных граждан · EN', blank=True)
    format_note_ru = models.TextField('Дополнительные условия · RU', blank=True)
    format_note_en = models.TextField('Дополнительные условия · EN', blank=True)

    class Meta:
        verbose_name = 'Условия приёма на программу'
        verbose_name_plural = 'Условия приёма по программам'
        ordering = ['programme']

    def clean(self):
        super().clean()
        errors = {}
        if self.full_time_months is not None and self.full_time_months < 1:
            errors['full_time_months'] = 'Укажите срок от одного месяца.'
        for form in ('part_time', 'correspondence'):
            fee = getattr(self, f'{form}_fee')
            months_field = f'{form}_months'
            months = getattr(self, months_field)
            if fee is not None and months is None:
                errors[months_field] = 'Укажите срок, если заполнена стоимость.'
            elif months is not None and months < 1:
                errors[months_field] = 'Укажите срок от одного месяца.'
        if errors:
            raise ValidationError(errors)

    def __str__(self):
        return self.get_programme_display()


class DegreeAdmission(models.Model):
    degree = models.CharField('Уровень обучения', max_length=12, choices=Degree, unique=True)
    discount = models.PositiveIntegerField('Стоимость при ранней оплате, ₽ в год', default=0)
    discount_deadline = models.DateField('Последний день ранней оплаты', blank=True, null=True)
    discount_deadline_ru = models.CharField('Подпись срока без даты · RU', max_length=100, blank=True)
    discount_deadline_en = models.CharField('Подпись срока без даты · EN', max_length=100, blank=True)
    discount_full_time = models.BooleanField('Ранняя оплата для очной формы', default=True)
    discount_part_time = models.BooleanField('Ранняя оплата для очно-заочной формы', default=True)
    discount_correspondence = models.BooleanField('Ранняя оплата для заочной формы', default=True)
    grant_ru = models.TextField('Текст о грантовом обучении · RU', blank=True)
    grant_en = models.TextField('Текст о грантовом обучении · EN', blank=True)

    class Meta:
        verbose_name = 'Ранняя оплата и грант по уровню обучения'
        verbose_name_plural = 'Ранняя оплата и гранты по уровням обучения'
        ordering = ['degree']

    def __str__(self):
        return self.get_degree_display()
