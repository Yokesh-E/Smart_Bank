from django.urls import path
from . import views

app_name = 'bank'

urlpatterns = [
    # auth
    path('signup/', views.signup_view, name='signup'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # public deposit
    path('public/deposit/', views.public_deposit, name='public_deposit'),

    # core app
    path('', views.index, name='index'),
    path('create/', views.create_account, name='create_account'),
    path('account/<int:account_id>/', views.account_detail, name='account_detail'),
    path('account/<int:account_id>/deposit/', views.deposit, name='deposit'),
    path('account/<int:account_id>/create_minibank/', views.create_minibank, name='create_minibank'),
    path('minibank/<int:mini_id>/deposit/', views.deposit_minibank, name='deposit_minibank'),
    path('account/<int:account_id>/expense/', views.add_expense, name='add_expense'),

    # admin
    path('admin/minis/', views.admin_mini_list, name='admin_mini_list'),
    path('admin/minis/<int:mini_id>/release/', views.release_minibank, name='release_minibank'),
]
