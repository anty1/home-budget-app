from django.urls import path
from myhomebudget.views import *

urlpatterns = [
    path('',home,name='home'),
    path('signup',signup,name='signup'),
    path('login',user_login,name='login'),
    path('logout',user_logout,name='logout'),
    path('dashboards',ExpenseViewSet.as_view({'get':'list'}),name='dashboards'),
    path('category',category_new,name='category_new'),
    path('category/<int:id>', category_edit, name='category_edit'),
    path('category-rm/<int:id>', category_delete,name='category_delete'),
    path('expense',expense_new,name='expense_new'),
    path('expense/<int:id>', expense_edit, name='expense_edit'),
    path('expense-rm/<int:id>', expense_delete,name='expense_delete'),
]