from datetime import datetime as dt
import pytest

import os, sys, inspect
currentdir = os.path.dirname(os.path.abspath(inspect.getfile(inspect.currentframe())))
parentdir = os.path.dirname(os.path.dirname(currentdir))
sys.path.insert(0, parentdir)
from myhomebudget.models import CustomUser, Category, Expense

@pytest.fixture(autouse=True)
def pre_run():
    user = CustomUser(
            username='asim2',
            password='pass'
        )
    user.save()
    yield

def date(date_str):
    return dt.strptime(date_str, "%d-%m-%Y").date()

@pytest.mark.django_db
def test_category_fields():
    # Preparation phase
    name="food"
    user = CustomUser.objects.get()

    # Calculating results
    category = Category.objects.create(name=name, user=user)

    # Assertion
    assert category.name == name
    assert category.user == user


@pytest.mark.django_db
def test_expense_fields():
    # Preparation phase
    description = "for lunch"
    price = 1.5
    user = CustomUser.objects.get()
    category = Category.objects.create(name="food", user=user)
    _date = date("24-10-2025")

    # Calculating results
    expense = Expense.objects.create(description=description, price=price, category=category, date=_date)

    # Assertion
    assert expense.description == description
    assert expense.price == price
    assert expense.category == category
    assert expense.date == _date


@pytest.mark.django_db
def test_category_str():
    """ Tests the __str__ of the Category model"""
    # Preparation phase
    user = CustomUser.objects.get()
    category = Category.objects.create(name="food", user=user)

    # Calculating results
    category_str = str(category)

    # Assertion
    assert category_str == f'{category.name} (ID: {category.id})'
