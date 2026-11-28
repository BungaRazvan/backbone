from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("mytools", "0039_alter_vehiclesession_route_points"),
    ]

    operations = [
        migrations.RenameField(
            model_name="annualenergysummary",
            old_name="last_proccessed_month",
            new_name="last_processed_month",
        ),
        migrations.AlterModelTable(
            name="annualenergysummary",
            table="annual_energy_summaries",
        ),
        migrations.AlterField(
            model_name="annualenergysummary",
            name="year",
            field=models.PositiveIntegerField(unique=True),
        ),
        migrations.AddConstraint(
            model_name="annualenergysummary",
            constraint=models.CheckConstraint(
                check=models.Q(last_processed_month__gte=0)
                & models.Q(last_processed_month__lte=12),
                name="annual_summary_month_0_12",
            ),
        ),
    ]
