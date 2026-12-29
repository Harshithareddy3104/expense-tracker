from django import forms
from .models import Expense, Income, Budget, Goal, FinanceSettings


class StyledModelForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs["class"] = "field-control"


class ExpenseForm(StyledModelForm):
    class Meta:
        model = Expense
        fields = ["title", "amount", "category", "date", "note"]
        widgets = {"date": forms.DateInput(attrs={"type":"date"})}


class IncomeForm(StyledModelForm):
    class Meta:
        model = Income
        fields = ["title", "amount", "category", "date", "note"]
        widgets = {"date": forms.DateInput(attrs={"type":"date"})}


class BudgetForm(StyledModelForm):
    class Meta:
        model = Budget
        fields = ["category", "amount", "month"]
        widgets = {"month": forms.DateInput(attrs={"type":"date"})}


class GoalForm(StyledModelForm):
    class Meta:
        model = Goal
        fields = ["name", "target_amount", "saved_amount", "deadline"]
        widgets = {"deadline": forms.DateInput(attrs={"type":"date"})}


class FinanceSettingsForm(StyledModelForm):
    class Meta:
        model = FinanceSettings
        fields = ["currency", "monthly_summary"]
