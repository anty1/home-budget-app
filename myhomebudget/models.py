from django.db import models
#from django.core.validators import RegexValidator
from django.contrib.auth.models import AbstractUser

# validators
#email_regex = RegexValidator(regex=r'([A-Za-z0-9]+[.-_])*[A-Za-z0-9]+@[A-Za-z0-9-]+(\.[A-Z|a-z]{2,})+', message="Please enter valid Email address.")
#string_regex =  RegexValidator(regex=r'^[a-zA-Z]+(?:\s[a-zA-Z]+)*$', message="Some special characters like (~!#^`'$|{}<>*) are not allowed.")
#mobile_validate = RegexValidator(regex=r'^(\+\d{1,3})?\d{10}$',message='Enter a valid 10-digit mobile number +91 9999999999')


class CustomUser(AbstractUser):
    username = models.CharField(max_length=30, unique=True, blank=True, null=True)
    # in case of using email as username
    #email = models.EmailField(unique=True, db_index=True, validators=[email_regex])

    def __str__(self):
        return self.email

from django.db import models

# Create your models here.
class Person(models.Model):
    user=models.ForeignKey(CustomUser, on_delete=models.CASCADE,null=True)
    name=models.CharField(max_length=30)
    amount=models.FloatField(null=True)
    # additional fields:
    #email=models.EmailField(unique=True)
    #joining_date=models.DateTimeField(auto_now=True)
    #status=models.BooleanField(default=True)

    def __str__(self):
        return self.name

class Category(models.Model):
    name=models.CharField(max_length=100)
    user=models.ForeignKey(CustomUser, on_delete=models.CASCADE, null=True)

    def __str__(self):
        return f"{self.name} (ID: {self.id})"

class Expense(models.Model):
    description=models.TextField(max_length=500)
    price=models.FloatField()
    category=models.ForeignKey(Category, on_delete=models.CASCADE, null=True)
    date=models.DateField()

    def __str__(self):
        category = Category.objects.get(id=category)
        return f"{category.name} expense: {self.amount}"