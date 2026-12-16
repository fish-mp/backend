from hashlib import sha256

from django.db import migrations


REFERENCES = {
    '09.03.01': ('standard', '628f59f9bfb96fdb9422af70da1ee36b024ee573ea0b9eb855530f2121082176'),
    '09.04.01': ('standard', '3ecca6e0f41fac198f1abe96937f7035d764f3c734c56c3fba8d685e47cf3bea'),
    '1.2.1': ('research_passport', '0c0c04ba0df1afaf31c4ac0069cd5a4b1e8c2db5b2bef0be22ef3ea6eb2f68e3'),
    '38.03.01': ('standard', '38f8f1e66702bc4e9d13f7f02d3e00fd67fa452db14add5643e6e78ff8892899'),
    '38.04.01': ('standard', 'b38a38d4e1e245d011de330abcfe5ba7b097a4d60e15d7feb5def252187fcc62'),
    '40.03.01': ('standard', '1025396ff5fe6852a48067cc45f6542eb773b0ef0cb62f3babc77e3690d24646'),
    '40.04.01': ('standard', '60c411442d90ebb924955b6999e9bf658758031951331ae3f87966b5b1905f79'),
    '5.1.2': ('research_passport', 'f546e8e15aa3ece8687dedfab3c39e4d3d18409dcd1071f6017f4debfcf1f43c'),
    '5.2.3': ('research_passport', '23dc406c2c79057804e570f7fe1cc4c6a9dc99a9c86611ece7c46831e67ae52b'),
}


def unpublish_reference_pdfs(apps, schema_editor):
    ProgrammeDocument = apps.get_model('programme_documents', 'ProgrammeDocument')
    documents = ProgrammeDocument.objects.using(schema_editor.connection.alias)
    for code, (kind, digest) in REFERENCES.items():
        matches = documents.filter(programme=code, kind=kind, filename=f'{code}.pdf', is_public=True)
        document = matches.first()
        if document and sha256(document.pdf).hexdigest() == digest:
            matches.filter(pk=document.pk, pdf=document.pdf).update(is_public=False)


class Migration(migrations.Migration):
    dependencies = [('programme_documents', '0006_raise_low_correspondence_fees')]
    operations = [migrations.RunPython(unpublish_reference_pdfs, migrations.RunPython.noop)]
