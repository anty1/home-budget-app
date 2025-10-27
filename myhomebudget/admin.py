from django.contrib import admin
from myhomebudget.models import *

# Register your models here.

admin.site.register(CustomUser)

admin.site.register(Person)

admin.site.register(Category)

admin.site.register(Expense)