# Home Budget App

Application is used for
This project builds Django Rest API with basic frontend for monitoring home budget and storing everyday expenses. It uses SQLite DB (default) and Pytest for unit testing.


### Prerequisites

Before we dive into building our CRUD project, make sure you have the following prerequisites in place:

1. Python (3.9.12) and Django (4.2.25): Ensure you have Python installed on your system. You can install Django using pip:
```python
pip install django
```
Please install the dependencies via the `requirements.txt` file using
```commandline
pip install -r requirements.txt
```
2. Database: Decide on the database you want to use. By default, Django uses SQLite, but you can configure it to use other databases like PostgreSQL, MySQL, or Oracle.

3. Text Editor or IDE: Choose a code editor or integrated development environment (IDE) of your preference. Popular choices include Visual Studio Code, PyCharm, or Sublime Text.

### Setting Up Your Django Project

# Running the application
From the root of the repo run
```commandline
python manage.py runserver
```
In browser set following URL
```commandline
http://127.0.0.1:8000/myhomebudget/
```

# Running Unit Tests
To run the Unit Tests, from the root of the repo run
```commandline
pytest tests/unit/<test_module>.py -v -s
```
Unit tests use pytest framework and are grouped to model tests, api (view) tests for testing CRUD functionalities and filtering tests (also api related).

# Features

## User authentication

Users are accessing app resources by registering and performing login which requires basic string for a username. There are not any specific validations performed. Each user manipulates its own budget and expenses. Budget state is displayed on top of dashboards subpage.

## Categories and expenses CRUD endpoints

Categories and expenses CRUD (create, update, delete) operations are supported through application forms, or with following endpont URLs:
Category CRUD endponts
```commandline
http://127.0.0.1:8000/myhomebudget/category
```
```commandline
http://127.0.0.1:8000/myhomebudget/category/:id
```
```commandline
http://127.0.0.1:8000/myhomebudget/category-rm/:id
```
Expenses CRUD endponts
```commandline
http://127.0.0.1:8000/myhomebudget/expense
```
```commandline
http://127.0.0.1:8000/myhomebudget/expense/:id
```
```commandline
http://127.0.0.1:8000/myhomebudget/expense-rm/:id
```
## Dashoards

Main page with all entities listed is displayed on dashboards subpage, with following endpoint URL
```commandline
http://127.0.0.1:8000/myhomebudget/dashboards
```
Each record contains links to update and delete actions.

## Filtering

Dashboards filtering is supported through backend, by setting URL parameters to dashboards endpoint.
- Filtering by category ID:
```commandline
http://127.0.0.1:8000/myhomebudget/dashboards/?category=6
```
- Filtering by category date:
```commandline
http://127.0.0.1:8000/myhomebudget/dashboards/?date=2025-10-25
```
- Filtering by category price interval:
```commandline
http://127.0.0.1:8000/myhomebudget/dashboards/?price__gte=5&price__lte=6
```
- Filtering by category name (substr matching):
```commandline
http://127.0.0.1:8000/myhomebudget/dashboards/?search=acc
```

## Aggregation

Expenses aggregation tables are attached below expenses table. Aggregations are based on date attribute and support monthly, quarterly and yearly grouping.

Aggregations are made on previously applied filters.
