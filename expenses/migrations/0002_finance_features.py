import django.db.models.deletion
import django.utils.timezone
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("expenses", "0001_initial"), migrations.swappable_dependency(settings.AUTH_USER_MODEL)]
    operations = [
        migrations.CreateModel(name="Income", fields=[
            ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
            ("title", models.CharField(max_length=200)), ("amount", models.DecimalField(decimal_places=2, max_digits=10)),
            ("category", models.CharField(choices=[("Salary","Salary"),("Freelance","Freelance"),("Business","Business"),("Investment","Investment"),("Gift","Gift"),("Other","Other")], default="Other", max_length=50)),
            ("date", models.DateField(default=django.utils.timezone.localdate)), ("note", models.TextField(blank=True)),
            ("user", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="income_records", to=settings.AUTH_USER_MODEL)),
        ], options={"ordering":["-date","-id"]}),
        migrations.CreateModel(name="Budget", fields=[
            ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
            ("category", models.CharField(choices=[("Food","Food"),("Transport","Transport"),("Bills","Bills"),("Shopping","Shopping"),("Health","Health"),("Other","Other")], max_length=50)),
            ("amount", models.DecimalField(decimal_places=2, max_digits=10)), ("month", models.DateField(help_text="Choose the first day of the budget month")),
            ("user", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="budgets", to=settings.AUTH_USER_MODEL)),
        ], options={"ordering":["-month","category"]}),
        migrations.AddConstraint(model_name="budget", constraint=models.UniqueConstraint(fields=("user","category","month"), name="unique_user_category_month_budget")),
        migrations.CreateModel(name="Goal", fields=[
            ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
            ("name", models.CharField(max_length=120)), ("target_amount", models.DecimalField(decimal_places=2, max_digits=12)),
            ("saved_amount", models.DecimalField(decimal_places=2, default=0, max_digits=12)), ("deadline", models.DateField(blank=True, null=True)),
            ("created_at", models.DateTimeField(auto_now_add=True)),
            ("user", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="savings_goals", to=settings.AUTH_USER_MODEL)),
        ], options={"ordering":["deadline","-created_at"]}),
        migrations.CreateModel(name="FinanceSettings", fields=[
            ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
            ("currency", models.CharField(choices=[("INR","₹ INR"),("USD","$ USD"),("EUR","€ EUR"),("GBP","£ GBP")], default="INR", max_length=3)),
            ("monthly_summary", models.BooleanField(default=True)),
            ("user", models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name="finance_settings", to=settings.AUTH_USER_MODEL)),
        ]),
    ]
