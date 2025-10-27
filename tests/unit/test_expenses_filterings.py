import pytest
from datetime import datetime as dt
from pytest_django.asserts import assertTemplateUsed, assertRedirects
from rest_framework.test import APIClient
from django.urls import reverse

import os, sys, inspect
currentdir = os.path.dirname(os.path.abspath(inspect.getfile(inspect.currentframe())))
parentdir = os.path.dirname(os.path.dirname(currentdir))
sys.path.insert(0, parentdir)
from myhomebudget.models import CustomUser, Category, Expense, Person

def date(date_str):
    return dt.strptime(date_str, "%d-%m-%Y").date()

@pytest.fixture(scope="function")
def api_client() -> APIClient:
    """
    Fixture to provide an API client
    :return: APIClient
    """
    yield APIClient()

@pytest.fixture(autouse=True)
def pre_run(api_client, request):
    if not request.node.get_closest_marker('nologin'):
        user = CustomUser(
                username='asim2',
                password='pass'
            )
        user.save()
        api_client.force_login(user)
        person = Person(name="Ante",amount=50,user=user)
        person.save()
    yield

@pytest.mark.django_db
def test_expenses_filterings(api_client) -> None:
    ids = []

    # Create categories
    form_data = {
        "name": "Food",
        "user": CustomUser.objects.get().id,
    }
    response = api_client.post(reverse("category_new"), data=form_data)
    assert response.status_code == 302
    ids.append(Category.objects.last().id)
    form_data = {
        "name": "Accomodation",
        "user": CustomUser.objects.get().id,
    }
    response = api_client.post(reverse("category_new"), data=form_data)
    assert response.status_code == 302
    ids.append(Category.objects.last().id)

    # add expenses
    form_data = {
        "description": "for lunch",
        "price": 8.4,
        "date": date("26-10-2025"),
        "category": ids[0],
    }
    response = api_client.post(reverse("expense_new"), data=form_data)
    assert response.status_code == 302
    form_data = {
        "description": "holiday",
        "price": 30.1,
        "date": date("27-10-2025"),
        "category": ids[1],
    }
    response = api_client.post(reverse("expense_new"), data=form_data)
    assert response.status_code == 302

    # no filters - http://127.0.0.1:8000/myhomebudget/dashboards
    response = api_client.get(reverse("dashboards"))
    assert response.status_code == 200
    assertTemplateUsed(response, 'dashboards.html')
    assert len(response.context['expense_lst']) == 2

    #http://127.0.0.1:8000/myhomebudget/dashboards?category=<id>
    response = api_client.get(f"{reverse('dashboards')}?category={ids[0]}")
    assert response.status_code == 200
    assertTemplateUsed(response, 'dashboards.html')
    assert len(response.context['expense_lst']) == 1

    # TODO test other filterings
    #http://127.0.0.1:8000/myhomebudget/dashboards/?date=2025-10-25
    #http://127.0.0.1:8000/myhomebudget/dashboards/?price__gte=5&price__lte=6
    #http://127.0.0.1:8000/myhomebudget/dashboards/?search=acc