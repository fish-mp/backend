from io import BytesIO
from pathlib import Path

from django import forms
from django.contrib import admin
from django.core.exceptions import PermissionDenied
from django.http import FileResponse, Http404
from django.urls import path, reverse
from django.utils.html import format_html
from unfold.admin import ModelAdmin

from .models import DegreeAdmission, ProgrammeAdmission, ProgrammeDocument


class ProgrammeDocumentForm(forms.ModelForm):
    upload = forms.FileField(
        label='Файл PDF',
        required=False,
        max_length=255,
        widget=forms.ClearableFileInput(attrs={'accept': 'application/pdf,.pdf'}),
        help_text='До 10 МБ. Чтобы оставить текущий файл, не выбирайте новый.',
    )

    class Meta:
        model = ProgrammeDocument
        fields = ('programme', 'kind', 'is_public', 'upload')

    def clean_upload(self):
        upload = self.cleaned_data['upload']
        if not upload:
            if not self.instance.filename:
                raise forms.ValidationError('Выберите PDF-файл.')
            return None
        if upload.size > 10 * 1024 * 1024:
            raise forms.ValidationError('Размер PDF не должен превышать 10 МБ.')
        if Path(upload.name).suffix.lower() != '.pdf' or upload.read(5) != b'%PDF-':
            raise forms.ValidationError('Выберите файл в формате PDF.')
        upload.seek(0)
        return upload

    def save(self, commit=True):
        instance = super().save(commit=False)
        if upload := self.cleaned_data['upload']:
            instance.filename = upload.name
            instance.pdf = upload.read()
        if commit:
            instance.save()
        return instance


@admin.register(ProgrammeDocument)
class ProgrammeDocumentAdmin(ModelAdmin):
    form = ProgrammeDocumentForm
    fields = ('programme', 'kind', 'upload', 'is_public', 'download_link', 'updated_at')
    readonly_fields = ('download_link', 'updated_at')
    list_display = ('programme', 'kind', 'filename', 'is_public', 'updated_at')
    list_filter = ('kind', 'is_public')

    def get_queryset(self, request):
        return super().get_queryset(request).defer('pdf')

    def get_urls(self):
        return [
            path(
                '<int:object_id>/pdf/',
                self.admin_site.admin_view(self.download),
                name='programme_documents_programmedocument_pdf',
            ),
        ] + super().get_urls()

    @admin.display(description='Текущий файл')
    def download_link(self, obj):
        if not obj or not obj.pk:
            return '—'
        url = reverse('admin:programme_documents_programmedocument_pdf', args=[obj.pk])
        return format_html('<a href="{}">Скачать {}</a>', url, obj.filename)

    def download(self, request, object_id):
        document = self.get_object(request, object_id)
        if document is None:
            raise Http404
        if not self.has_view_or_change_permission(request, document):
            raise PermissionDenied
        return FileResponse(
            BytesIO(document.pdf),
            as_attachment=True,
            filename=document.filename,
            content_type='application/pdf',
        )


@admin.register(ProgrammeAdmission)
class ProgrammeAdmissionAdmin(ModelAdmin):
    list_display = ('programme', 'full_time_fee', 'part_time_fee', 'correspondence_fee', 'budget', 'paid')
    search_fields = ('programme',)
    fieldsets = (
        (None, {'fields': ('programme',)}),
        ('Формы, сроки и стоимость за семестр', {'fields': (
            ('full_time_months', 'full_time_fee'),
            ('part_time_months', 'part_time_fee'),
            ('correspondence_months', 'correspondence_fee'),
        )}),
        ('Места и требования', {'fields': (
            ('budget', 'paid'), 'exams_ru', 'exams_en', 'minimum_ru', 'minimum_en',
            'international_ru', 'international_en', 'format_note_ru', 'format_note_en',
        )}),
    )


@admin.register(DegreeAdmission)
class DegreeAdmissionAdmin(ModelAdmin):
    list_display = ('degree', 'discount', 'discount_deadline')
    fieldsets = (
        (None, {'fields': ('degree',)}),
        ('Стоимость при ранней оплате', {'fields': (
            'discount', 'discount_deadline', 'discount_deadline_ru', 'discount_deadline_en',
            'discount_full_time', 'discount_part_time', 'discount_correspondence',
        )}),
        ('Грантовое обучение', {'fields': ('grant_ru', 'grant_en')}),
    )
