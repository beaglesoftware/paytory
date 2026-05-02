from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('api/submit_expense/', views.SubmitExpense.as_view(), name='submit_expense'),
    path('api/submit_income/', views.SubmitIncome.as_view(), name='submit_income'),
    path('api/q/generalstat/', views.GeneralStat.as_view(), name="general_stat"),
    path('api/delete_expense/<int:id>/', views.DeleteExpense.as_view(), name='delete_expense'),
    path('api/delete_income/<int:id>/', views.DeleteIncome.as_view(), name='delete_income'),
    path('account/signup/', views.SignUpView.as_view(), name="accounts_signup")
]
