from django.conf import urls
from django.urls import path
from . import views
from .views import CarListView, CarDetailView

app_name = 'core'

urlpatterns = [
    path('', views.show_home_page, name='home'),
    path('about/', views.about, name='about'),
    path('car/sales/', views.car_sales, name='car_sales'),
    path("cars/list/", CarListView.as_view(), name="cars_list"),
    path('cookie/policy', views.cookie_policy, name='cookie_policy'),
    path('financing/', views.financing, name='financing'),
    path('privacy/policy/', views.privacy_policy, name='privacy_policy'),
    path('service/', views.service, name='service'),
    path('service/parts/', views.service_parts, name='service_parts'),
    path('trading/', views.trading, name='trading'),
    path('car_detail/<int:pk>/', views.CarDetailView.as_view(), name='car_detail'),
    path('cars/<int:car_id>/toggle_beloved/', views.toggle_beloved, name='toggle_beloved'),
    path('beloved/', views.BelovedCarsListView.as_view(), name='beloved_cars'),
    path('cars/<int:pk>/', views.car_detail, name='car_detail'),
    path("register/", views.register_view, name="register"),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout')
]