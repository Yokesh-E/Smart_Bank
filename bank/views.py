import random
from decimal import Decimal
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db import transaction
from django.http import Http404
from django.contrib.auth import login, logout
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required

from .models import Account, MiniBank, Saving, Expense
from .forms import AccountForm, DepositForm, MiniBankForm, MiniDepositForm, ExpenseForm

# Auth views
def signup_view(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('bank:index')
    else:
        form = UserCreationForm()
    return render(request, 'bank/signup.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('bank:index')
    else:
        form = AuthenticationForm()
    return render(request, 'bank/login.html', {'form': form})

@login_required
def logout_view(request):
    logout(request)
    return redirect('bank:login')

# Helpers
def get_user_account_or_404(user, account_id):
    acc = get_object_or_404(Account, id=account_id)
    if acc.user != user:
        raise Http404
    return acc

# Home
@login_required
def index(request):
    accounts = Account.objects.filter(user=request.user)
    return render(request, 'bank/index.html', {'accounts': accounts})

# Create account
@login_required
def create_account(request):
    if request.method == 'POST':
        form = AccountForm(request.POST)
        if form.is_valid():
            acc = form.save(commit=False)
            acc.user = request.user
            acc.save()
            messages.success(request, 'Account created.')
            return redirect('bank:index')
    else:
        form = AccountForm()
    return render(request, 'bank/create_account.html', {'form': form})

# Account detail
@login_required
def account_detail(request, account_id):
    account = get_user_account_or_404(request.user, account_id)
    mini_banks = account.mini_banks.all()
    expenses = account.expenses.all()
    context = {
        'account': account,
        'mini_banks': mini_banks,
        'expenses': expenses,
        'spendable': account.spendable_balance(),
    }
    return render(request, 'bank/account_detail.html', context)

# Deposit to main account
@login_required
@transaction.atomic
def deposit(request, account_id):
    account = get_user_account_or_404(request.user, account_id)
    if request.method == 'POST':
        form = DepositForm(request.POST)
        if form.is_valid():
            amount = form.cleaned_data['amount']
            account.main_balance += amount
            account.save()
            messages.success(request, f'Deposited {amount} to {account.owner_name}.')
            return redirect('bank:account_detail', account_id=account.id)
    else:
        form = DepositForm()
    return render(request, 'bank/deposit.html', {'form': form, 'account': account})

# Create mini bank
@login_required
def create_minibank(request, account_id):
    account = get_user_account_or_404(request.user, account_id)
    if request.method == 'POST':
        form = MiniBankForm(request.POST)
        if form.is_valid():
            mini = form.save(commit=False)
            mini.account = account
            mini.mini_number = str(random.randint(100000, 999999))
            mini.save()
            messages.success(request, 'Mini bank created.')
            return redirect('bank:account_detail', account_id=account.id)
    else:
        form = MiniBankForm()
    return render(request, 'bank/create_minibank.html', {'form': form, 'account': account})

# Deposit to minibank (owner-only)
@login_required
@transaction.atomic
def deposit_minibank(request, mini_id):
    mini = get_object_or_404(MiniBank, id=mini_id)

    # Only the owner can deposit to the mini bank
    if mini.account.user != request.user:
        raise Http404

    account = mini.account

    if request.method == 'POST':
        form = MiniDepositForm(request.POST)
        if form.is_valid():
            amount = Decimal(form.cleaned_data['amount'])

            # Check if main balance has enough money
            if amount > account.main_balance:
                messages.error(request, "Not enough balance in your main account.")
                return redirect('bank:account_detail', account_id=account.id)

            # Deduct from main balance
            account.main_balance -= amount
            account.save()

            # Add to mini bank locked amount
            mini.locked_amount += amount
            mini.save()

            # Track saving
            Saving.objects.create(mini=mini, amount=amount)

            messages.success(request, f"₹{amount} deposited into MiniBank '{mini.name}'.")
            return redirect('bank:account_detail', account_id=account.id)

    else:
        form = MiniDepositForm()

    return render(request, 'bank/deposit_minibank.html', {'form': form, 'mini': mini})

# Public deposit by mini_number (no login required)
@transaction.atomic
def public_deposit(request):
    if request.method == 'POST':
        mini_number = request.POST.get('mini_number')
        amount = request.POST.get('amount')
        try:
            mini = MiniBank.objects.get(mini_number=mini_number)
        except MiniBank.DoesNotExist:
            messages.error(request, "Mini bank not found.")
            return redirect('bank:public_deposit')
        mini.locked_amount += Decimal(amount)
        mini.save()
        Saving.objects.create(mini=mini, amount=amount)
        messages.success(request, "Deposited successfully.")
        return redirect('bank:public_deposit')
    return render(request, 'bank/public_deposit.html')

# Add expense
@login_required
@transaction.atomic
def add_expense(request, account_id):
    account = get_user_account_or_404(request.user, account_id)
    if request.method == 'POST':
        form = ExpenseForm(request.POST)
        if form.is_valid():
            expense = form.save(commit=False)
            expense.account = account
            expense.save()
            messages.success(request, 'Expense recorded.')
            return redirect('bank:account_detail', account_id=account.id)
    else:
        form = ExpenseForm()
    return render(request, 'bank/add_expense.html', {'form': form, 'account': account})

# Admin list of mini banks (staff only)
@staff_member_required
def admin_mini_list(request):
    minis = MiniBank.objects.all().order_by('-created_at')
    return render(request, 'bank/admin_mini_list.html', {'minis': minis})

# Admin release mini
@staff_member_required
@transaction.atomic
def release_minibank(request, mini_id):
    mini = get_object_or_404(MiniBank, id=mini_id)
    if mini.locked_amount > 0 and not mini.is_released:
        acc = mini.account
        acc.main_balance += mini.locked_amount
        acc.save()
        mini.locked_amount = 0
        mini.is_released = True
        mini.save()
        messages.success(request, 'Mini bank released to main account.')
    return redirect('bank:admin_mini_list')

