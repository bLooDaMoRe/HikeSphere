from django.contrib.auth.views import LoginView, LogoutView
from django.urls import path
from .views import profile, register

urlpatterns = [
    path("register/", register, name="register"),
    path(
        "login/",
        LoginView.as_view(template_name="accounts/login.html"),
        name="login",
    ),
    path("logout/", LogoutView.as_view(), name="logout"),
    path("profile/", profile, name="profile"),
]