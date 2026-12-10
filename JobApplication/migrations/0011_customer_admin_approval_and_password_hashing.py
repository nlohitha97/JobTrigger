from django.contrib.auth.hashers import identify_hasher, make_password
from django.db import migrations, models


def hash_existing_passwords(apps, schema_editor):
    Customer = apps.get_model('JobApplication', 'Customer')
    database = schema_editor.connection.alias
    for customer in Customer.objects.using(database).all().iterator():
        try:
            identify_hasher(customer.password)
        except ValueError:
            customer.password = make_password(customer.password)
            customer.save(update_fields=['password'], using=database)


class Migration(migrations.Migration):

    dependencies = [
        ('JobApplication', '0010_appliedjob_cover_letter_appliedjob_email_and_more'),
    ]

    operations = [
        migrations.AlterField(
            model_name='customer',
            name='password',
            field=models.CharField(max_length=128),
        ),
        migrations.AddField(
            model_name='customer',
            name='is_admin',
            field=models.BooleanField(default=False),
        ),
        migrations.AddField(
            model_name='customer',
            name='is_approved',
            field=models.BooleanField(default=True),
        ),
        migrations.RunPython(
            hash_existing_passwords,
            migrations.RunPython.noop,
        ),
        migrations.AlterField(
            model_name='customer',
            name='is_approved',
            field=models.BooleanField(default=False),
        ),
    ]
