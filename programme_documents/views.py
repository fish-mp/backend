from io import BytesIO

from django.http import FileResponse, JsonResponse
from django.shortcuts import get_object_or_404
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_safe

from .models import DegreeAdmission, ProgrammeAdmission, ProgrammeDocument


FORMS = ('full_time', 'part_time', 'correspondence')


def localized(ru, en):
    return {'ru': ru, 'en': en or ru}


@require_safe
def admissions(request):
    programmes = {}
    for programme in ProgrammeAdmission.objects.all():
        forms = {}
        for form in FORMS:
            fee = getattr(programme, f'{form}_fee')
            months = getattr(programme, f'{form}_months')
            if months is not None:
                forms[form] = {'months': months, 'semesterTuition': fee}
        programmes[programme.programme] = {
            'forms': forms,
            'budget': programme.budget,
            'paid': programme.paid,
            'exams': localized(programme.exams_ru, programme.exams_en),
            'minimum': localized(programme.minimum_ru, programme.minimum_en),
            'international': localized(programme.international_ru, programme.international_en),
            'formatNote': localized(programme.format_note_ru, programme.format_note_en),
        }

    levels = {}
    today = timezone.localdate()
    for level in DegreeAdmission.objects.all():
        deadline = level.discount_deadline
        levels[level.degree] = {
            'discount': level.discount if deadline is None or deadline >= today else 0,
            'deadline': deadline.isoformat() if deadline else None,
            'deadlineLabel': localized(level.discount_deadline_ru, level.discount_deadline_en),
            'discountForms': [form for form in FORMS if getattr(level, f'discount_{form}')],
            'grant': localized(level.grant_ru, level.grant_en),
        }

    documents = {}
    records = ProgrammeDocument.objects.filter(is_public=True).values('id', 'programme', 'kind')
    for document in records:
        documents.setdefault(document['programme'], []).append({
            'kind': document['kind'],
            'path': reverse('genesis_document', args=[document['id']]),
        })

    return JsonResponse({'programmes': programmes, 'levels': levels, 'documents': documents})


@require_safe
def public_document(request, document_id):
    document = get_object_or_404(ProgrammeDocument, pk=document_id, is_public=True)
    response = FileResponse(
        BytesIO(document.pdf), as_attachment=True, filename=document.filename,
        content_type='application/pdf',
    )
    response['X-Content-Type-Options'] = 'nosniff'
    return response
