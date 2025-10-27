from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib import messages
from rest_framework.response import Response
from rest_framework.decorators import api_view
from .models import *
from .forms import *
from .serializers import *
from django.contrib.auth import get_user_model
from rest_framework import filters, viewsets
from rest_framework.renderers import TemplateHTMLRenderer
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models.functions import Coalesce, TruncMonth, TruncQuarter, TruncYear
from django.db.models import Sum,F
from drf_yasg.utils import swagger_auto_schema
from django.core.exceptions import ObjectDoesNotExist


User = get_user_model()  # Get the user model dynamically
PREDEFINED_AMOUNT = 50

def home(request):
    template_name = 'home.html'
    return render(request, template_name)

class ExpenseViewSet(viewsets.ReadOnlyModelViewSet):
    """
        REST API endpoint for listing category and expense resources
    """
    serializer_class = ExpenseSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = {
        "category":['exact'],
        "date":['exact'],
        'price':['gte', 'lte', 'exact', 'gt', 'lt'],
    }
    search_fields = ["category_name",]
    ordering_fields = '__all__'
    ordering = ['-id']
    renderer_classes = [TemplateHTMLRenderer]

    def get_queryset(self):
        user = self.request.user
        return Expense.objects.filter(category__in=Category.objects.filter(user=user))\
        .annotate(category_name=F('category__name'))

    def list(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('home')

        response = super(ExpenseViewSet, self).list(request, *args, **kwargs)
        if request.accepted_renderer.format == 'html':
            user = Person.objects.filter(user=request.user).first()
            categories = Category.objects.filter(user=request.user)
            expenses = response.data
            queryset = self.filter_queryset(self.get_queryset())

            # Aggregations
            # - Truncate to month/quarter/year and add to select list
            # - group by month and sum prices
            monthly_agg = queryset \
                .annotate(month=TruncMonth('date')).values('month') \
                .annotate(s=Sum('price')).order_by()
            quarterly_agg = queryset \
                .annotate(quarter=TruncQuarter('date')).values('quarter') \
                .annotate(s=Coalesce(Sum('price'), 0.0)).order_by()
            yearly_agg = queryset \
                .annotate(year=TruncYear('date')).values('year') \
                .annotate(s=Sum('price')).order_by()

            # JSON response
            #from django.http import JsonResponse
            #return Response({'categories': CategorySerializer(categories, many=True).data,
            #                 'expenses': expenses,
            #                 'user': PersonSerializer(user).data})
            context = {'category_lst': categories,
                'expense_lst': expenses,
                'user': user,
                'monthly_agg': monthly_agg,
                'quarterly_agg': quarterly_agg,
                'yearly_agg': yearly_agg,
                }
            return Response(context, template_name='dashboards.html')
        return response

@api_view(['GET', 'POST'])
@swagger_auto_schema(request_body=CategorySerializer)
def category_new(request):
    form = CategoryForm(initial={'user': request.user.id})
    if request.method == 'POST':
        form = CategoryForm(request.POST)
        if form.is_valid():
            form.save()
            #return Response({'form':form.cleaned_data}) # inspect form directly
            return redirect('dashboards')
    field = form.fields['user']
    field.widget = field.hidden_widget()
    template_name = 'record_form.html'

    context = {'form': form, "record": "Category", "action": "Add"}
    return render(request, template_name, context)

@api_view(['GET','POST', 'PUT', 'PATCH'])
@swagger_auto_schema(request_body=CategorySerializer)
def category_edit(request, id):
    try:
        category = Category.objects.get(id=id)
    except ObjectDoesNotExist:
        return Response({"msg" : "nonexisting category"}, status=404)

    form = CategoryForm(instance=category)
    if request.method != 'GET':
        form = CategoryForm(request.POST, instance=category)
        if form.is_valid():
            form.save()
            #return Response({'form':form.cleaned_data}) # inspect form directly
            return redirect('dashboards')
    template_name = 'record_form.html'
    context = {'form': form, "record": "Category", "action": "Update"}
    return render(request, template_name, context)

@api_view(['DELETE'])
@swagger_auto_schema(request_body=CategorySerializer)
def category_delete(request, id):
    try:
        category = Category.objects.get(id=id)
    except ObjectDoesNotExist:
        return Response({"msg" : "nonexisting category"}, status=404)

    if request.method != 'GET':
        category.delete()
        return redirect('dashboards')
    template_name = 'confirm.html'
    context = {'deleting_category': category}
    return render(request, template_name, context)

@api_view(['GET', 'POST'])
@swagger_auto_schema(request_body=ExpenseSerializer)
def expense_new(request):
    form = ExpenseForm()
    if request.method == 'POST':
        form = ExpenseForm(request.POST)
        if form.is_valid():
            user = Person.objects.get(user=request.user)
            if float(form.data['price']) <= user.amount:
                form.save()
                user.amount -= float(form.data['price'])
                user.amount = round(user.amount,2)
                user.save()
                #return Response({'form':form.cleaned_data}) # inspect form directly
                return redirect('dashboards')
            else:
                messages.error(request, f'Too expensive for the current budget of {user.amount}.')
    template_name = 'record_form.html'
    context = {'form': form, "record": "Expense", "action": "Add"}
    return render(request, template_name, context)

@api_view(['GET', 'POST', 'PUT', 'PATCH'])
@swagger_auto_schema(request_body=ExpenseSerializer)
def expense_edit(request, id):
    try:
        expense = Expense.objects.get(id=id)
    except ObjectDoesNotExist:
        return Response({"msg" : "nonexisting category"}, status=404)

    form = ExpenseForm(instance=expense)
    if request.method != 'GET':
        form = ExpenseForm(request.POST, instance=expense)
        if form.is_valid():
            user = Person.objects.get(user=request.user)
            if float(form.data['price'])-expense.price <= user.amount:
                form.save()
                #return Response({'form':form.cleaned_data}) # inspect form directly
                user.amount -= float(form.data['price'])-expense.price
                user.amount = round(user.amount,2)
                user.save()
                return redirect('dashboards')
            else:
                messages.error(request, f'Too expensive for the current budget of {user.amount}.')
    template_name = 'record_form.html'
    context = {'form': form, "record": "Expense", "action": "Update"}
    return render(request, template_name, context)

@api_view(['DELETE'])
@swagger_auto_schema(request_body=ExpenseSerializer)
def expense_delete(request, id):
    try:
        expense = Expense.objects.get(id=id)
    except ObjectDoesNotExist:
        return Response({"msg" : "nonexisting category"}, status=404)

    if request.method != 'GET':
        expense.delete()
        user = Person.objects.get(user=request.user)
        user.amount += expense.price
        user.amount = round(user.amount,2)
        user.save()
        return redirect('dashboards')
    template_name = 'confirm.html'
    context = {'deleting_expense': expense}
    return render(request, template_name, context)

@api_view(['GET','POST'])
def signup(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        first_name = request.POST.get('first_name')
        password = request.POST.get('password')

        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username is already taken')
            return redirect('/myhomebudget/signup/')

        user = User.objects.create_user(
            username=username,
            password=password
        )

        try:
            person = Person(name=first_name,amount=PREDEFINED_AMOUNT,user=user)
            person.save()
        except Exception as e:
            messages.error(request, "Error in inserting Person.")

        messages.success(request, 'Account created successfully. Please log in.')
        return redirect('/myhomebudget/login/')

    template_name = 'signup.html'
    return render(request, template_name)

@api_view(['GET','POST'])
def user_login(request):
    if request.method == "POST":
        username = request.data.get('username')
        password = request.data.get('password')

        try:
            user = User.objects.get(username=username)
        except User.DoesNotExist:
            messages.error(request, 'Invalid username')
            return redirect('/myhomebudget/login/')

        if user is None:
            messages.error(request, 'Invalid Password')
            return redirect('/myhomebudget/login/')
        else:
            login(request, user)
            return redirect('/myhomebudget/dashboards/')

    template_name = 'login.html'
    return render(request, template_name)

@api_view(['GET'])
def user_logout(request):
    logout(request)
    return redirect('/myhomebudget/')
