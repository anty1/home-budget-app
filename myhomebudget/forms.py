# app - forms.py file new

from django import forms
from .models import *

class UserForm(forms.ModelForm):
    class Meta:
        model=CustomUser
        fields = '__all__'

    def __init__(self, *args, **kwargs):
        super(UserForm, self).__init__(*args, **kwargs)
        for visible in self.visible_fields():
            visible.field.widget.attrs['class'] = 'form-control'

class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = '__all__'

        labels = {
            'name' : 'Name',
            'user' : 'User ID',
        }

        widgets  ={
            'name' : forms.TextInput(attrs={'placeholder': 'eg. food'}),
            'user' : forms.NumberInput(attrs={'class': 'form-control'}),
        }

class ExpenseForm(forms.ModelForm):
    class Meta:
        model = Expense
        fields = '__all__'

        labels = {
            'description' : 'Description',
            'category' : 'Category ID' ,
            'price' : 'Price',
            'date' : 'Date',
        }

        widgets  ={
            'description' : forms.Textarea(attrs={'placeholder': 'eg. for lunch'}),
            'category' : forms.NumberInput(attrs={'class': 'form-control'}),
            'price' : forms.NumberInput(attrs={'class': 'form-control'}),
            'date' : forms.DateInput(attrs={'placeholder': 'format: yyyy-mm-dd'}, format='%Y-%m-%d'),
        }