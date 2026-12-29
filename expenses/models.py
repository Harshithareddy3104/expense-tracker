from django.contrib.auth.models import User
from django.db import models
from django.utils import timezone


class Expense(models.Model):
    CATEGORY_CHOICES = [("Food","Food"),("Transport","Transport"),("Bills","Bills"),("Shopping","Shopping"),("Health","Health"),("Other","Other")]
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="expenses")
    title = models.CharField(max_length=200)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES, default="Other")
    date = models.DateField(default=timezone.localdate)
    note = models.TextField(blank=True)
    class Meta:
        ordering = ["-date", "-id"]
    def __str__(self):
        return f"{self.title} ({self.amount})"


class Income(models.Model):
    CATEGORY_CHOICES = [("Salary","Salary"),("Freelance","Freelance"),("Business","Business"),("Investment","Investment"),("Gift","Gift"),("Other","Other")]
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="income_records")
    title = models.CharField(max_length=200)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES, default="Other")
    date = models.DateField(default=timezone.localdate)
    note = models.TextField(blank=True)
    class Meta:
        ordering = ["-date", "-id"]


class Budget(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="budgets")
    category = models.CharField(max_length=50, choices=Expense.CATEGORY_CHOICES)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    month = models.DateField(help_text="Choose the first day of the budget month")
    class Meta:
        ordering = ["-month", "category"]
        constraints = [models.UniqueConstraint(fields=["user", "category", "month"], name="unique_user_category_month_budget")]


class Goal(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="savings_goals")
    name = models.CharField(max_length=120)
    target_amount = models.DecimalField(max_digits=12, decimal_places=2)
    saved_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    deadline = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        ordering = ["deadline", "-created_at"]


class FinanceSettings(models.Model):
    CURRENCIES = [("INR","₹ INR"),("USD","$ USD"),("EUR","€ EUR"),("GBP","£ GBP")]
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="finance_settings")
    currency = models.CharField(max_length=3, choices=CURRENCIES, default="INR")
    monthly_summary = models.BooleanField(default=True)
    def __str__(self):
        return f"Settings for {self.user.username}"
