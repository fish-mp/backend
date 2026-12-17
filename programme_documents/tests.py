from datetime import timedelta

from django.contrib.auth import get_user_model
from django.forms.models import model_to_dict
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from programme_documents.models import DegreeAdmission, ProgrammeAdmission, ProgrammeDocument


class GenesisAdmissionsTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.admin = get_user_model().objects.create_superuser(
            email='genesis-test@example.test', password=None,
        )

    def test_seed_contains_nine_programmes_with_updated_tuition(self):
        data = self.client.get(reverse('genesis_admissions')).json()
        self.assertEqual(len(data['programmes']), 9)
        self.assertEqual(len(data['levels']), 3)
        economics = data['programmes']['38.03.01']
        self.assertEqual(economics['forms']['correspondence'], {
            'months': 54, 'semesterTuition': 150000,
        })
        self.assertEqual(economics['minimum']['ru'], 'Минимум — 45 баллов по каждому предмету.')
        expected_full_time_fees = {
            '09.03.01': 191500, '09.04.01': 180500, '1.2.1': 194000,
            '38.03.01': 187500, '38.04.01': 175000, '40.03.01': 200000,
            '40.04.01': 191500, '5.1.2': 184500, '5.2.3': 200000,
        }
        for code, programme in data['programmes'].items():
            fees = programme['forms']
            self.assertEqual(fees['full_time']['semesterTuition'], expected_full_time_fees[code])
            self.assertLessEqual(fees['full_time']['semesterTuition'], 200000)
            self.assertEqual(fees['part_time'], fees['full_time'])
            self.assertEqual(fees['correspondence']['semesterTuition'], expected_full_time_fees[code] * 4 // 5)
            self.assertGreaterEqual(fees['correspondence']['semesterTuition'], 140000)
        self.assertEqual(data['programmes']['5.1.2']['forms']['correspondence']['months'], 48)
        for code, places in {
            '38.04.01': 29, '09.04.01': 50, '40.04.01': 116,
            '5.2.3': 15, '1.2.1': 25, '5.1.2': 58,
        }.items():
            self.assertEqual(data['programmes'][code]['paid'], places)
        self.assertEqual(data['levels']['masters']['discount'], 250000)

    def test_admin_changes_only_the_selected_programme(self):
        self.client.force_login(self.admin)
        programme = ProgrammeAdmission.objects.get(programme='38.03.01')
        url = reverse('admin:programme_documents_programmeadmission_change', args=[programme.pk])
        form = {key: value for key, value in model_to_dict(programme).items() if value is not None}
        form.update(correspondence_fee=201000, budget=12, exams_ru='Новые условия приёма')
        self.assertEqual(self.client.post(url, form).status_code, 302)

        data = self.client.get(reverse('genesis_admissions')).json()['programmes']
        self.assertEqual(data['38.03.01']['forms']['correspondence']['semesterTuition'], 201000)
        self.assertEqual(data['38.03.01']['budget'], 12)
        self.assertEqual(data['38.03.01']['exams']['ru'], 'Новые условия приёма')
        self.assertEqual(data['09.03.01']['forms']['correspondence']['semesterTuition'], 153200)

    def test_expired_discount_hides_amount_but_keeps_grant(self):
        DegreeAdmission.objects.filter(degree='bachelor').update(
            discount_deadline=timezone.localdate() - timedelta(days=1),
            grant_ru='Грант по итогам конкурса',
        )
        data = self.client.get(reverse('genesis_admissions')).json()['levels']['bachelor']
        self.assertEqual(data['discount'], 0)
        self.assertEqual(data['grant']['ru'], 'Грант по итогам конкурса')

    def test_only_enabled_pdf_can_be_downloaded_from_site(self):
        pdf = b'%PDF-1.4\n'
        document = ProgrammeDocument.objects.create(
            programme='38.03.01', kind=ProgrammeDocument.Kind.STANDARD,
            filename='standard.pdf', pdf=pdf,
        )
        url = reverse('genesis_document', args=[document.pk])
        self.assertEqual(self.client.get(url).status_code, 404)
        data = self.client.get(reverse('genesis_admissions')).json()['documents']
        self.assertNotIn('38.03.01', data)

        document.is_public = True
        document.save(update_fields=['is_public'])
        data = self.client.get(reverse('genesis_admissions')).json()['documents']
        self.assertEqual(data['38.03.01'], [{'kind': 'standard', 'path': url}])
        response = self.client.get(url)
        self.assertEqual(response['Content-Type'], 'application/pdf')
        self.assertEqual(b''.join(response.streaming_content), pdf)
