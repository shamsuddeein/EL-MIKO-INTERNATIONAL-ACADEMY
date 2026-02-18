from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("core", "0001_initial"),
    ]

    operations = [
        migrations.AddField(
            model_name="schoolprofile",
            name="logo_url",
            field=models.URLField(blank=True),
        ),
        migrations.AddField(
            model_name="schoolprofile",
            name="bank_name",
            field=models.CharField(blank=True, max_length=120),
        ),
        migrations.AddField(
            model_name="schoolprofile",
            name="account_no",
            field=models.CharField(blank=True, max_length=60),
        ),
        migrations.AddField(
            model_name="schoolprofile",
            name="account_name",
            field=models.CharField(blank=True, max_length=150),
        ),
        migrations.AddField(
            model_name="schoolprofile",
            name="school_fees",
            field=models.CharField(blank=True, max_length=120),
        ),
    ]
