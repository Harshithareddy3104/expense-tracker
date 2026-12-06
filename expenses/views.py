from decimal import Decimal
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.db.models import Sum
from django.shortcuts import get_object_or_404, redirect, render
from .forms import ExpenseForm
from .models import Expense


def signup(request):
    if request.user.is_authenticated:
        return redirect("expense_list")
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("expense_list")
    else:
        form = UserCreationForm()
    return render(request, "registration/signup.html", {"form": form})


@login_required
def expense_list(request):
    selected_category = request.GET.get("category", "")
    expenses = Expense.objects.filter(user=request.user)

    if selected_category:
        expenses = expenses.filter(category=selected_category)

    total_amount = expenses.aggregate(total=Sum("amount"))["total"] or Decimal("0.00")

    context = {
        "expenses": expenses,
        "total_amount": total_amount,
        "categories": Expense.CATEGORY_CHOICES,
        "selected_category": selected_category,
    }
    return render(request, "expenses/expense_list.html", context)


@login_required
def expense_create(request):
    if request.method == "POST":
        form = ExpenseForm(request.POST)
        if form.is_valid():
            expense = form.save(commit=False)
            expense.user = request.user
            expense.save()
            return redirect("expense_list")
    else:
        form = ExpenseForm()
    return render(request, "expenses/expense_form.html", {"form": form, "action": "Add"})


@login_required
def expense_update(request, pk):
    expense = get_object_or_404(Expense, pk=pk, user=request.user)
    if request.method == "POST":
        form = ExpenseForm(request.POST, instance=expense)
        if form.is_valid():
            form.save()
            return redirect("expense_list")
    else:
        form = ExpenseForm(instance=expense)
    return render(request, "expenses/expense_form.html", {"form": form, "action": "Edit"})


@login_required
def expense_delete(request, pk):
    expense = get_object_or_404(Expense, pk=pk, user=request.user)
    if request.method == "POST":
        expense.delete()
        return redirect("expense_list")
    return render(request, "expenses/expense_confirm_delete.html", {"expense": expense})