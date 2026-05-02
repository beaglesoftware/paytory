from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponseForbidden
from django.contrib.auth.decorators import login_required
from django.db.models import Sum, Count
from .models import User, Token, Expense, Income, Score
from .forms import ExpenseForm, IncomeForm
from datetime import datetime
import uuid


from .serializers import UserSerializer, SignUpSerializer
from rest_framework import permissions, viewsets, generics
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework.views import APIView

class UserViewSet(viewsets.ModelViewSet):
    """
    API endpoint that allows users to be viewed or edited.
    """

    queryset = User.objects.all().order_by("-date_joined")
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]

class SubmitExpense(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, *args, **kwargs):
        try:
            this_user = request.user

            if 'date' not in request.data:
                date = datetime.now()
            else:
                date = request.data['date']

            expense = Expense.objects.create(
                user=this_user,
                amount=float(request.data['amount']),
                text=request.data['text'],
                date=date
            )
        except User.DoesNotExist:
            return Response({'status': '403 Forbidden'}, status=403)

        return Response({'status': 'ok'})
    
class SignUpView(generics.CreateAPIView):
    """
    Handles the creation of a new user via a JSON POST request.
    """

    queryset = User.objects.all()  # Set the queryset we are creating from
    serializer_class = SignUpSerializer

    permission_classes = [permissions.AllowAny]

class SubmitIncome(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, *args, **kwargs):
        try:
            this_user = request.user
            if 'date' not in request.data:
                date = datetime.now()
            else:
                date = request.data['date']

            income = Income.objects.create(
                user=this_user,
                amount=request.data['amount'],
                text=request.data['text'],
                date=date
            )
            return Response({'status': 'ok'})
        except User.DoesNotExist:
            return Response({'status': '403 Forbidden'}, status=403)

class GeneralStat(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, *args, **kwargs):
        #TODO: should get a valid duration (from - to), if not, use 1 month
        this_user = request.user
        income = Income.objects.filter(user = this_user).aggregate(Count('amount'), Sum('amount'))
        expense = Expense.objects.filter(user = this_user).aggregate(Count('amount'), Sum('amount'))
        context = {}
        context['expense'] = expense
        context['income'] = income
        return Response(context)


@api_view(http_method_names=['GET'])
def home(request):
    # Initialize empty lists
    expenses = []
    incomes = []

    if request.user.is_authenticated:
        expenses = Expense.objects.filter(user=request.user)
        incomes = Income.objects.filter(user=request.user)
        user_score, _ = Score.objects.get_or_create(user=request.user)
        score = user_score.score

    # Handle form submissions
    if request.method == 'POST':
        if 'submit_expense' in request.POST:
            expense_form = ExpenseForm(request.data)
            if expense_form.is_valid():
                expense = expense_form.save(commit=False)
                expense.user = request.user  # Set the user
                expense.save()
        elif 'submit_income' in request.POST:
            income_form = IncomeForm(request.data)
            if income_form.is_valid():
                income = income_form.save(commit=False)
                income.user = request.user  # Set the user
                income.save()

    expense_form = ExpenseForm()
    income_form = IncomeForm()

    context = {
        'expenses': expenses,
        'incomes': incomes,
        'expense_form': expense_form,
        'income_form': income_form,
    }
    return render(request, 'home.html', context)

class DeleteExpense(APIView):
    permission_classes = [permissions.IsAuthenticated]
    def get(self, request, id, *args, **kwargs):
        expense = get_object_or_404(Expense, id=id, user=request.user)

        expense.delete()
        return redirect('home')

    def delete(self, request, id, *args, **kwargs):
        expense = get_object_or_404(Expense, id=id, user=request.user)

        expense.delete()
        return Response({
            'status': 'ok',
        })

class DeleteIncome(APIView):
    permission_classes = [permissions.IsAuthenticated]
    def get(self, request, id, *args, **kwargs):
        income = get_object_or_404(Income, id=id, user=request.user)

        income.delete()
        return redirect('home')

@login_required
@api_view(http_method_names=['POST', 'GET'])
def confirm_developer(request):
    if request.method == "POST":
        request.session['is_developer'] = True
        return redirect('devoptions')
    return render(request, 'devoptions_enable.html')

@login_required
@api_view(http_method_names=['GET'])
def dev_options(request):
    is_developer = request.session.get('is_developer', False)
    return render(request, 'devoptions.html', {'is_developer': is_developer})

@login_required
@api_view(http_method_names=['POST', 'GET'])
def disable_developer(request):
    if request.method == "POST":
        request.session['is_developer'] = False
        return redirect('home')
    return redirect('home')


@login_required
@api_view(http_method_names=['GET'])
def generate_token(request):
    if not request.session.get('is_developer'):
        return HttpResponseForbidden("You are not authorized to generate tokens.")
    new_token = uuid.uuid4().hex
    Token.objects.create(user=request.user, token=new_token)
    return render(request, 'show_token.html', {'token': new_token})

@login_required
@api_view(http_method_names=['GET'])
def manage_tokens(request):
    if not request.session.get('is_developer'):
        return HttpResponseForbidden("You are not authorized to manage tokens.")
    tokens = Token.objects.filter(user=request.user)
    return render(request, 'manage_tokens.html', {'tokens': tokens})

@login_required
@api_view(http_method_names=['POST'])
def revoke_token(request, token_id):
    if not request.session.get('is_developer'):
        return HttpResponseForbidden("You are not authorized to revoke tokens.")
    token = get_object_or_404(Token, id=token_id, user=request.user)
    token.delete()
    return redirect('manage_tokens')
