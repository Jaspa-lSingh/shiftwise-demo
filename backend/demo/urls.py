from django.urls import path

from .views import demo_login

urlpatterns = [path("login/", demo_login, name="demo_login")]
