from django.shortcuts import render
from django.views.generic import ListView, DetailView
from django.shortcuts import get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from decimal import Decimal
from django.contrib.auth.models import User
from django.contrib.auth import login, authenticate, logout
from django.shortcuts import redirect, render
from django.contrib import messages
from django.http import QueryDict
from .forms import ReviewForm
from .models import Car

def show_home_page(request):
    return render(request, 'core/home.html')

def about(request):
    return render(request, 'core/about.html')

def car_sales(request):
    return render(request, 'core/car_sales.html')

class CarDetailView(DetailView):
    model = Car
    template_name = "core/car_detail.html"
    context_object_name = "car"

def cookie_policy(request):
    return render(request, 'core/cookie_policy.html')

def financing(request):
    return render(request, 'core/financing.html')

def privacy_policy(request):
    return render(request, 'core/privacy_policy.html')

def service(request):
    return render(request, 'core/service.html')

def service_parts(request):
    return render(request, 'core/service_parts.html')

def trading(request):
    return render(request, 'core/trading.html')


class CarListView(ListView):
    model = Car
    template_name = "core/cars_list.html"
    context_object_name = "cars"
    paginate_by = 9

    def get_queryset(self):
        queryset = Car.objects.all()

        brand = self.request.GET.get("brand")
        price_min = self.request.GET.get("price_min")
        price_max = self.request.GET.get("price_max")
        year = self.request.GET.get("year")
        fuel_type = self.request.GET.get("fuel_type")

        if brand:
            queryset = queryset.filter(brand=brand)
        if price_min:
            queryset = queryset.filter(price__gte=price_min)
        if price_max:
            queryset = queryset.filter(price__lte=price_max)
        if year:
            queryset = queryset.filter(year=year)
        if fuel_type:
            queryset = queryset.filter(fuel_type=fuel_type)

        return queryset.order_by("-id")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # Total cars
        context["total_cars"] = context["page_obj"].paginator.count

        # Filters for dropdowns
        context["brands"] = Car.objects.values_list("brand", flat=True).distinct()
        context["years"] = Car.objects.values_list("year", flat=True).distinct().order_by("-year")

        # Clean querystring: preserve GET params except 'page'
        querydict = self.request.GET.copy()
        querydict.pop("page", None)
        context["querystring"] = querydict.urlencode()

        return context
@login_required
def toggle_beloved(request, car_id):
    car = get_object_or_404(Car, id=car_id)

    if request.user in car.beloved_by.all():
        car.beloved_by.remove(request.user)
    else:
        car.beloved_by.add(request.user)

    # Перенаправляем на страницу "мои любимые"
    return redirect('core:beloved_cars')

from django.utils.decorators import method_decorator

@method_decorator(login_required, name='dispatch')
class BelovedCarsListView(ListView):
    model = Car
    template_name = "core/beloved_cars.html"
    context_object_name = "cars"

    def get_queryset(self):
        return self.request.user.beloved_cars.all()
from django.shortcuts import get_object_or_404, render
from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.models import User
from django.contrib import messages

def register_view(request):
    if request.method == "POST":
        fullname = request.POST.get("fullname", "").strip()
        email = request.POST.get("email", "").strip()
        password = request.POST.get("password", "").strip()

        # Split fullname safely
        if " " in fullname:
            first_name, last_name = fullname.split(" ", 1)
        else:
            first_name = fullname
            last_name = ""  # fallback so it’s not NULL

        # Create the user
        user = User.objects.create_user(
            username=email,
            email=email,
            password=password,
            first_name=first_name,
            last_name=last_name
        )
        user.save()

        login(request, user)
        return redirect("core:home")

    return render(request, "core/register.html")



# Login view
def login_view(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')

        user = authenticate(request, username=email, password=password)
        if user is not None:
            login(request, user)
            return redirect('core:home')
        else:
            messages.error(request, "Invalid email or password")
            return redirect('core:login')

    return render(request, 'core/login.html')


# Logout view
def logout_view(request):
    logout(request)
    return redirect('core:home')

def car_detail(request, pk):
    car = get_object_or_404(Car, pk=pk)

    # ===== Reviews =====
    reviews = car.reviews.order_by('-created_at')

    if request.method == 'POST':
        if request.user.is_authenticated:
            form = ReviewForm(request.POST)
            if form.is_valid():
                review = form.save(commit=False)
                review.car = car
                review.user = request.user
                review.save()
                return redirect('core:car_detail', pk=car.pk)
        else:
            return redirect('core:login')
    else:
        form = ReviewForm()

    # ===== Pricing =====
    tax_rate = Decimal('0.08')
    tax_amount = car.price * tax_rate
    total_price = car.price + tax_amount
    monthly_payment = total_price / Decimal('48')

    context = {
        'car': car,
        'reviews': reviews,
        'form': form,
        'tax_amount': tax_amount,
        'total_price': total_price,
        'monthly_payment': monthly_payment,
    }

    return render(request, 'core/car_detail.html', context)


