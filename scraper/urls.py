
from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('update-custom-search/', views.update_custom_search, name='update_custom_search'),
    path('update-subcategory-options/', views.update_subcategory_options, name='update_subcategory_options'),
]