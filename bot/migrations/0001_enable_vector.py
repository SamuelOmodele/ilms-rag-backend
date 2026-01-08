from django.db import migrations
from django.db.migrations.operations.special import RunSQL

class Migration(migrations.Migration):

    dependencies = []

    operations = [
        RunSQL("CREATE EXTENSION IF NOT EXISTS vector"),
    ]
