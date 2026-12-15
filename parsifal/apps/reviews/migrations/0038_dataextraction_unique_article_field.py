from django.db import migrations, models


def fail_on_duplicates(apps, schema_editor):
    DataExtraction = apps.get_model("reviews", "DataExtraction")
    duplicates = (
        DataExtraction.objects.values("article_id", "field_id")
        .order_by()
        .annotate(total=models.Count("id"))
        .filter(total__gt=1)
    )
    count = duplicates.count()
    if count:
        raise RuntimeError(
            "{0} (article, field) pairs have more than one DataExtraction row. "
            "Remove the duplicates manually before applying this migration.".format(count)
        )


class Migration(migrations.Migration):

    dependencies = [
        ("reviews", "0037_auto_20210910_0311"),
    ]

    operations = [
        migrations.RunPython(fail_on_duplicates, migrations.RunPython.noop),
        migrations.AddConstraint(
            model_name="dataextraction",
            constraint=models.UniqueConstraint(
                fields=("article", "field"), name="unique_data_extraction_per_article_field"
            ),
        ),
    ]
