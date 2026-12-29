from django.urls import path
from . import views
urlpatterns = [
 path("",views.expense_list,name="expense_list"),
 path("signup/",views.signup,name="signup"),
 path("add/",views.expense_create,name="expense_create"),
 path("<int:pk>/edit/",views.expense_update,name="expense_update"),
 path("<int:pk>/delete/",views.expense_delete,name="expense_delete"),
 path("income/",views.income_list,name="income_list"),
 path("income/add/",views.income_create,name="income_create"),
 path("income/<int:pk>/edit/",views.income_update,name="income_update"),
 path("income/<int:pk>/delete/",views.income_delete,name="income_delete"),
 path("budgets/",views.budget_list,name="budget_list"),
 path("goals/",views.goal_list,name="goal_list"),
 path("goals/<int:pk>/edit/",views.goal_update,name="goal_update"),
 path("goals/<int:pk>/delete/",views.goal_delete,name="goal_delete"),
 path("settings/",views.settings_view,name="settings"),
]
