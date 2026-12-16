from pathlib import Path

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from programme_documents.models import PROGRAMMES, ProgrammeDocument


class Command(BaseCommand):
    help = 'Import Genesis reference PDFs as unpublished documents in Django admin.'

    def add_arguments(self, parser):
        parser.add_argument('directory', type=Path, help='Directory containing the PDFs named by programme code.')

    @transaction.atomic
    def handle(self, *args, directory, **options):
        added = 0
        for group, programmes in PROGRAMMES.items():
            kind = (
                ProgrammeDocument.Kind.RESEARCH_PASSPORT
                if group == 'Аспирантура' else ProgrammeDocument.Kind.STANDARD
            )
            for code in programmes:
                if ProgrammeDocument.objects.filter(programme=code, kind=kind).exists():
                    continue
                path = directory / f'{code}.pdf'
                try:
                    with path.open('rb') as file:
                        data = file.read(10 * 1024 * 1024 + 1)
                except OSError as exc:
                    raise CommandError(f'Cannot read {path}: {exc}') from exc
                if len(data) > 10 * 1024 * 1024 or not data.startswith(b'%PDF-'):
                    raise CommandError(f'Expected a PDF of up to 10 MB: {path}')
                _, created = ProgrammeDocument.objects.get_or_create(
                    programme=code, kind=kind,
                    defaults={'filename': path.name, 'pdf': data},
                )
                added += created
        self.stdout.write(self.style.SUCCESS(f'Imported {added} programme PDF(s).'))
