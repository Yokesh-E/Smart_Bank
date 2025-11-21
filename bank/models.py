from django.db import models
from django.conf import settings
from django.utils import timezone

class Account(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='accounts')
    owner_name = models.CharField(max_length=150)
    main_balance = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        unique_together = ('user', 'owner_name')

    def __str__(self):
        return f"{self.owner_name} (ID: {self.id})"

    def total_mini_locked(self):
        return self.mini_banks.aggregate(models.Sum('locked_amount'))['locked_amount__sum'] or 0

    def total_expenses(self):
        return self.expenses.aggregate(models.Sum('amount'))['amount__sum'] or 0

    def spendable_balance(self):
        return float(self.main_balance) - float(self.total_mini_locked() or 0) - float(self.total_expenses() or 0)

class MiniBank(models.Model):
    account = models.ForeignKey(Account, on_delete=models.CASCADE, related_name='mini_banks')
    name = models.CharField(max_length=150)
    mini_number = models.CharField(max_length=12, unique=True)
    locked_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    is_released = models.BooleanField(default=False)
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"{self.name} ({self.mini_number})"

class Saving(models.Model):
    mini = models.ForeignKey(MiniBank, on_delete=models.CASCADE, related_name='savings')
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    created_at = models.DateTimeField(default=timezone.now)

class Expense(models.Model):
    account = models.ForeignKey(Account, on_delete=models.CASCADE, related_name='expenses')
    description = models.CharField(max_length=255)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    category = models.CharField(max_length=100, blank=True, null=True)
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"{self.description} - {self.amount}"
