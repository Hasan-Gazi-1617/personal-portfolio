from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    dependencies = [("portfolio", "0022_ieltsassignment_target_student")]

    operations = [
        migrations.CreateModel(
            name="ManagedCourse",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("title", models.CharField(max_length=180)),
                ("slug", models.SlugField(max_length=200, unique=True)),
                ("category", models.CharField(db_index=True, max_length=100)),
                ("short_description", models.CharField(max_length=280)),
                ("description", models.TextField(blank=True)),
                ("instructor", models.CharField(blank=True, default="Hasan", max_length=120)),
                ("difficulty", models.CharField(choices=[("beginner", "Beginner"), ("intermediate", "Intermediate"), ("advanced", "Advanced")], default="beginner", max_length=20)),
                ("duration", models.CharField(blank=True, max_length=80)),
                ("language", models.CharField(default="English", max_length=40)),
                ("thumbnail_url", models.URLField(blank=True)),
                ("status", models.CharField(choices=[("draft", "Draft"), ("published", "Published")], db_index=True, default="draft", max_length=12)),
                ("featured", models.BooleanField(default=False)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
            ],
            options={"ordering": ("-featured", "-updated_at")},
        ),
        migrations.CreateModel(
            name="ManagedCourseModule",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("title", models.CharField(max_length=180)),
                ("description", models.CharField(blank=True, max_length=280)),
                ("order", models.PositiveIntegerField(default=0)),
                ("course", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="modules", to="portfolio.managedcourse")),
            ],
            options={"ordering": ("order", "id")},
        ),
        migrations.CreateModel(
            name="ManagedCourseLesson",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("title", models.CharField(max_length=180)),
                ("summary", models.CharField(blank=True, max_length=280)),
                ("content_type", models.CharField(choices=[("article", "Article"), ("video", "Video"), ("resource", "Resource"), ("code", "Code")], default="article", max_length=12)),
                ("content", models.TextField(blank=True)),
                ("video_url", models.URLField(blank=True)),
                ("resource_url", models.URLField(blank=True)),
                ("resource_label", models.CharField(blank=True, max_length=120)),
                ("order", models.PositiveIntegerField(default=0)),
                ("module", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="lessons", to="portfolio.managedcoursemodule")),
            ],
            options={"ordering": ("order", "id")},
        ),
    ]
