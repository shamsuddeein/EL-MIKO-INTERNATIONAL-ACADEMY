from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("core", "0002_schoolprofile_sheet_fields"),
    ]

    operations = [
        migrations.AddField(
            model_name="schoolprofile",
            name="logo",
            field=models.FileField(blank=True, upload_to="school_logo/"),
        ),
    ]
