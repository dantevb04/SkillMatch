from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("api", "0005_application_hidden_from_candidate_and_more"),
    ]

    operations = [
        migrations.AlterUniqueTogether(
            name="application",
            unique_together=set(),
        ),
        migrations.AddConstraint(
            model_name="application",
            constraint=models.UniqueConstraint(
                fields=("job", "candidate"),
                condition=~models.Q(status="withdrawn"),
                name="one_active_application_per_candidate_job",
            ),
        ),
    ]
