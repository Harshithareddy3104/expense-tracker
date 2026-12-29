from decimal import Decimal
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.db.models import Sum, Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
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
    search_query = request.GET.get("q", "").strip()
    all_expenses = Expense.objects.filter(user=request.user)
    expenses = all_expenses

    if selected_category:
        expenses = expenses.filter(category=selected_category)
    if search_query:
        expenses = expenses.filter(
            Q(title__icontains=search_query) | Q(note__icontains=search_query)
        )

    total_amount = expenses.aggregate(total=Sum("amount"))["total"] or Decimal("0.00")
    overall_total = all_expenses.aggregate(total=Sum("amount"))["total"] or Decimal("0.00")
    today = timezone.localdate()
    monthly_total = all_expenses.filter(
        date__year=today.year, date__month=today.month
    ).aggregate(total=Sum("amount"))["total"] or Decimal("0.00")

    category_rows = all_expenses.values("category").annotate(
        total=Sum("amount")
    ).order_by("-total")
    category_totals = []
    for row in category_rows:
        percentage = round((row["total"] / overall_total) * 100) if overall_total else 0
        category_totals.append({
            "name": row["category"],
            "total": row["total"],
            "percentage": percentage,
        })

    context = {
        "expenses": expenses,
        "total_amount": total_amount,
        "overall_total": overall_total,
        "monthly_total": monthly_total,
        "current_month": today.strftime("%B"),
        "expense_count": all_expenses.count(),
        "shown_count": expenses.count(),
        "categories": Expense.CATEGORY_CHOICES,
        "selected_category": selected_category,
        "search_query": search_query,
        "category_totals": category_totals,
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
