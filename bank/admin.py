from django.contrib import admin
from .models import Account, MiniBank, Saving, Expense

@admin.register(Account)
class AccountAdmin(admin.ModelAdmin):
    list_display = ('id', 'owner_name', 'user', 'main_balance', 'created_at')

@admin.register(MiniBank)
class MiniBankAdmin(admin.ModelAdmin):
    list_display = ('id', 'account', 'name', 'mini_number', 'locked_amount', 'is_released', 'created_at')
    actions = ['release_selected']

    def release_selected(self, request, queryset):
        for mini in queryset:
            if mini.locked_amount > 0 and not mini.is_released:
                acc = mini.account
                acc.main_balance += mini.locked_amount
                acc.save()
                mini.locked_amount = 0
                mini.is_released = True
                mini.save()
        self.message_user(request, "Selected mini banks released to main accounts.")
    release_selected.short_description = "Release selected mini banks to main account"

@admin.register(Saving)
class SavingAdmin(admin.ModelAdmin):
    list_display = ('id', 'mini', 'amount', 'created_at')

@admin.register(Expense)
class ExpenseAdmin(admin.ModelAdmin):
    list_display = ('id', 'account', 'description', 'amount', 'category', 'created_at')
