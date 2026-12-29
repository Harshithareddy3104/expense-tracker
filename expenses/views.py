from decimal import Decimal
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.db.models import Sum, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from .forms import ExpenseForm, IncomeForm, BudgetForm, GoalForm, FinanceSettingsForm
from .models import Expense, Income, Budget, Goal, FinanceSettings

def signup(request):
    if request.user.is_authenticated: return redirect("expense_list")
    form=UserCreationForm(request.POST or None)
    if request.method=="POST" and form.is_valid():
        user=form.save(); FinanceSettings.objects.create(user=user); login(request,user); return redirect("expense_list")
    return render(request,"registration/signup.html",{"form":form})

def _currency(user):
    settings,_=FinanceSettings.objects.get_or_create(user=user)
    return {"INR":"₹","USD":"$","EUR":"€","GBP":"£"}.get(settings.currency,"₹")

@login_required
def expense_list(request):
    user,today=request.user,timezone.localdate()
    category,query=request.GET.get("category",""),request.GET.get("q","").strip()
    all_expenses=Expense.objects.filter(user=user); expenses=all_expenses
    if category: expenses=expenses.filter(category=category)
    if query: expenses=expenses.filter(Q(title__icontains=query)|Q(note__icontains=query))
    all_income=Income.objects.filter(user=user)
    month_expenses=all_expenses.filter(date__year=today.year,date__month=today.month)
    month_income=all_income.filter(date__year=today.year,date__month=today.month)
    spent=all_expenses.aggregate(v=Sum("amount"))["v"] or Decimal("0")
    earned=all_income.aggregate(v=Sum("amount"))["v"] or Decimal("0")
    month_spent=month_expenses.aggregate(v=Sum("amount"))["v"] or Decimal("0")
    month_earned=month_income.aggregate(v=Sum("amount"))["v"] or Decimal("0")
    combined=earned+spent
    income_share=round(float(earned/combined*100),1) if combined else 0
    palette=["#5865e8","#18a77a","#f0a34a","#e46b83","#8b72d6","#55a8c5"]; pieces=[]; offset=0; categories=[]
    for i,row in enumerate(all_expenses.values("category").annotate(total=Sum("amount")).order_by("-total")):
        pct=float(row["total"]/spent*100) if spent else 0
        pieces.append(f"{palette[i%len(palette)]} {offset:.2f}% {offset+pct:.2f}%"); offset+=pct
        categories.append({"name":row["category"],"total":row["total"],"percentage":round(pct),"color":palette[i%len(palette)]})
    budgets=Budget.objects.filter(user=user,month__year=today.year,month__month=today.month)
    ctx={"expenses":expenses[:10],"total_amount":expenses.aggregate(v=Sum("amount"))["v"] or Decimal("0"),
    "overall_total":spent,"monthly_total":month_spent,"income_total":earned,"monthly_income":month_earned,
    "balance":earned-spent,"monthly_balance":month_earned-month_spent,"income_share":income_share,
    "expense_count":all_expenses.count(),"shown_count":expenses.count(),"categories":Expense.CATEGORY_CHOICES,
    "selected_category":category,"search_query":query,"category_totals":categories,
    "pie_style":"conic-gradient("+", ".join(pieces)+")" if pieces else "conic-gradient(#e9edf3 0 100%)",
    "budget_total":budgets.aggregate(v=Sum("amount"))["v"] or Decimal("0"),"goal_count":Goal.objects.filter(user=user).count(),
    "currency_symbol":_currency(user),"current_month":today.strftime("%B")}
    return render(request,"expenses/expense_list.html",ctx)

@login_required
def expense_create(request):
    form=ExpenseForm(request.POST or None)
    if request.method=="POST" and form.is_valid():
        obj=form.save(commit=False); obj.user=request.user; obj.save(); messages.success(request,"Expense saved."); return redirect("expense_list")
    return render(request,"expenses/expense_form.html",{"form":form,"action":"Add"})

@login_required
def expense_update(request,pk):
    obj=get_object_or_404(Expense,pk=pk,user=request.user); form=ExpenseForm(request.POST or None,instance=obj)
    if request.method=="POST" and form.is_valid(): form.save(); messages.success(request,"Expense updated."); return redirect("expense_list")
    return render(request,"expenses/expense_form.html",{"form":form,"action":"Edit"})

@login_required
def expense_delete(request,pk):
    obj=get_object_or_404(Expense,pk=pk,user=request.user)
    if request.method=="POST": obj.delete(); messages.success(request,"Expense deleted."); return redirect("expense_list")
    return render(request,"expenses/expense_confirm_delete.html",{"expense":obj})

@login_required
def income_list(request):
    records=Income.objects.filter(user=request.user); total=records.aggregate(v=Sum("amount"))["v"] or Decimal("0")
    return render(request,"expenses/income.html",{"records":records,"total":total,"currency_symbol":_currency(request.user)})

@login_required
def income_create(request):
    form=IncomeForm(request.POST or None)
    if request.method=="POST" and form.is_valid():
        obj=form.save(commit=False); obj.user=request.user; obj.save(); messages.success(request,"Income recorded."); return redirect("income_list")
    return render(request,"expenses/expense_form.html",{"form":form,"action":"Add income","cancel_url":"income_list"})

@login_required
def income_update(request,pk):
    obj=get_object_or_404(Income,pk=pk,user=request.user); form=IncomeForm(request.POST or None,instance=obj)
    if request.method=="POST" and form.is_valid(): form.save(); messages.success(request,"Income updated."); return redirect("income_list")
    return render(request,"expenses/expense_form.html",{"form":form,"action":"Edit income","cancel_url":"income_list"})

@login_required
def income_delete(request,pk):
    obj=get_object_or_404(Income,pk=pk,user=request.user)
    if request.method=="POST": obj.delete(); messages.success(request,"Income deleted."); return redirect("income_list")
    return render(request,"expenses/record_confirm_delete.html",{"record":obj,"kind":"income","cancel_url":"income_list"})

@login_required
def budget_list(request):
    today=timezone.localdate(); budgets=Budget.objects.filter(user=request.user,month__year=today.year,month__month=today.month); rows=[]
    for b in budgets:
        spent=Expense.objects.filter(user=request.user,category=b.category,date__year=today.year,date__month=today.month).aggregate(v=Sum("amount"))["v"] or Decimal("0")
        rows.append({"budget":b,"spent":spent,"remaining":max(Decimal("0"),b.amount-spent),"overage":max(Decimal("0"),spent-b.amount),"percentage":min(100,round(float(spent/b.amount*100))) if b.amount else 0,"over":spent>b.amount})
    form=BudgetForm(request.POST or None)
    if request.method=="POST" and form.is_valid():
        obj=form.save(commit=False); obj.user=request.user; obj.month=obj.month.replace(day=1)
        Budget.objects.update_or_create(user=request.user,category=obj.category,month=obj.month,defaults={"amount":obj.amount})
        messages.success(request,"Budget saved."); return redirect("budget_list")
    return render(request,"expenses/budgets.html",{"rows":rows,"form":form,"currency_symbol":_currency(request.user),"month":today.strftime("%B %Y")})

@login_required
def goal_list(request):
    form=GoalForm(request.POST or None); goals=Goal.objects.filter(user=request.user)
    if request.method=="POST" and form.is_valid():
        obj=form.save(commit=False); obj.user=request.user; obj.save(); messages.success(request,"Savings goal created."); return redirect("goal_list")
    rows=[]
    for goal in goals:
        pct=min(100,round(float(goal.saved_amount/goal.target_amount*100))) if goal.target_amount else 0
        rows.append({"goal":goal,"percentage":pct,"remaining":max(Decimal("0"),goal.target_amount-goal.saved_amount)})
    return render(request,"expenses/goals.html",{"rows":rows,"form":form,"currency_symbol":_currency(request.user)})

@login_required
def goal_update(request,pk):
    goal=get_object_or_404(Goal,pk=pk,user=request.user); form=GoalForm(request.POST or None,instance=goal)
    if request.method=="POST" and form.is_valid(): form.save(); messages.success(request,"Savings goal updated."); return redirect("goal_list")
    return render(request,"expenses/expense_form.html",{"form":form,"action":"Update savings goal","cancel_url":"goal_list"})

@login_required
def goal_delete(request,pk):
    goal=get_object_or_404(Goal,pk=pk,user=request.user)
    if request.method=="POST": goal.delete(); messages.success(request,"Savings goal deleted."); return redirect("goal_list")
    return render(request,"expenses/record_confirm_delete.html",{"record":goal,"kind":"goal","cancel_url":"goal_list"})

@login_required
def settings_view(request):
    obj,_=FinanceSettings.objects.get_or_create(user=request.user); form=FinanceSettingsForm(request.POST or None,instance=obj)
    if request.method=="POST" and form.is_valid(): form.save(); messages.success(request,"Preferences updated."); return redirect("settings")
    return render(request,"expenses/settings.html",{"form":form})
