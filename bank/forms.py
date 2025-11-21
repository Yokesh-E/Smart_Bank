from django import forms
from .models import Account, MiniBank, Expense

class AccountForm(forms.ModelForm):
    class Meta:
        model = Account
        fields = ['owner_name']

class DepositForm(forms.Form):
    amount = forms.DecimalField(max_digits=12, decimal_places=2, min_value=0.01)

class MiniBankForm(forms.ModelForm):
    class Meta:
        model = MiniBank
        fields = ['name']

class MiniDepositForm(forms.Form):
    amount = forms.DecimalField(max_digits=12, decimal_places=2, min_value=0.01)

class ExpenseForm(forms.ModelForm):
    class Meta:
        model = Expense
        fields = ['description', 'amount', 'category']
