import pytest
from pytest_django.asserts import assertTemplateUsed, assertRedirects
from rest_framework.test import APIClient
from django.urls import reverse

import os, sys, inspect
currentdir = os.path.dirname(os.path.abspath(inspect.getfile(inspect.currentframe())))
parentdir = os.path.dirname(os.path.dirname(currentdir))
sys.path.insert(0, parentdir)
from myhomebudget.models import CustomUser, Category
from myhomebudget.forms import CategoryForm

@pytest.fixture(scope="function")
def api_client() -> APIClient:
    """
    Fixture to provide an API client
    :return: APIClient
    """
    yield APIClient()

@pytest.fixture(autouse=True)
def pre_run(api_client, request):
    if not request.node.get_closest_marker('no_login'):
        user = CustomUser(
                username='asim2',
                password='pass'
            )
        user.save()
        api_client.force_login(user)
    yield

@pytest.mark.django_db
@pytest.mark.no_login(use=True)
def test_user_not_logged_in(api_client) -> None:
    """ Tests that a non-logged in user is redirected """

    response = api_client.get(reverse("dashboards"))

    assert response.status_code == 302
    assertRedirects(response, '/myhomebudget/')


@pytest.mark.django_db
def test_category_new(api_client) -> None:
    """ Tests that correct form template is rendered and fields exist"""

    response = api_client.get(reverse("category_new"))

    assert response.status_code == 200
    assertTemplateUsed(response, 'record_form.html')
    form = response.context['form']

    assert isinstance(form, CategoryForm)
    assert len(form.fields)==2
    assert 'name' in form.fields

@pytest.mark.django_db
def test_create_category(api_client) -> None:
    """
    Test the create category API
    :param api_client:
    :return: None
    """
    form_data = {
        "name": "Food",
        "user": CustomUser.objects.get().id,
    }

    # Create category
    response = api_client.post(reverse("category_new"), data=form_data)

    # asserts
    assert response.status_code == 302
    assertRedirects(response, '/myhomebudget/dashboards')

    category = Category.objects.last()
    category.name == form_data["name"]

    # Retrieve category
    response = api_client.get(
       reverse("category_edit", kwargs={'id':category.id}))

    form = response.context['form']

    assert response.status_code == 200
    assertTemplateUsed(response, 'record_form.html')

    assert isinstance(form, CategoryForm)
    form.fields["name"] == form_data["name"]


@pytest.mark.django_db
def test_patch_category(api_client) -> None:
    """
    Test the update category API
    :param api_client:
    :return: None
    """
    form_data = {
        "name": "Food",
        "user": CustomUser.objects.get().id,
    }

    # Create a category
    response = api_client.post(reverse("category_new"), data=form_data)

    assert response.status_code == 302
    assertRedirects(response, '/myhomebudget/dashboards')

    category = Category.objects.last()
    assert category.name == form_data['name']

    # Update the category
    form_data["name"] = "Accomodation"
    response = api_client.patch(
        reverse("category_edit", kwargs={'id':category.id}), data=form_data)

    assert response.status_code == 302
    assertRedirects(response, '/myhomebudget/dashboards')
    category = Category.objects.last()
    assert category.name == form_data["name"]

    # Category doesn't exist
    non_existing_category_id = category.id+1
    response = api_client.get(
        reverse("category_edit", kwargs={'id':non_existing_category_id}), data=form_data)
    assert response.status_code == 404

@pytest.mark.django_db
def test_delete_category(api_client) -> None:
    """
    Test the delete category API
    :param api_client:
    :return: None
    """
    form_data = {
        "name": "food",
        "user": CustomUser.objects.get().id,
    }

    # Create a category
    response = api_client.post(reverse("category_new"), data=form_data)

    assert response.status_code == 302
    assertRedirects(response, '/myhomebudget/dashboards')
    category = Category.objects.last()

    # Delete the category
    response_delete = api_client.delete(
        reverse("category_delete", kwargs={'id':category.id}))
    assert response_delete.status_code == 302
    assertRedirects(response_delete, '/myhomebudget/dashboards')

    # Read the category
    response_read = api_client.get(
        reverse("category_edit", kwargs={'id':category.id}))
    assert response_read.status_code == 404

    # Category doesn't exist
    non_existing_category_id = category.id+1
    response_delete = api_client.delete(
        reverse("category_delete", kwargs={'id':non_existing_category_id}))
    assert response_delete.status_code == 404

# TODO add tests for expenses crud and login/register