from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import Group
from django.db import transaction
from django.shortcuts import redirect, render
from .forms import RegisterForm, UserUpdateForm, ProfileUpdateForm
from .models import Profile
from django.contrib.auth import get_user_model
from django.urls import reverse
from datetime import date, timedelta
from accounts.forms import UserUpdateForm


def register(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                user = form.save()
                hikers_group = Group.objects.get(name="Hikers")
                user.groups.add(hikers_group)
            return redirect("login")
    else:
        form = RegisterForm()

    return render(request, "accounts/register.html", {"form": form})


@login_required
def profile(request):
    user_profile, _ = Profile.objects.get_or_create(user=request.user)
    if request.method == "POST":
        user_form = UserUpdateForm(request.POST, instance=request.user)
        profile_form = ProfileUpdateForm(
            request.POST,
            request.FILES,
            instance=user_profile,
        )
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            return redirect("profile")
    else:
        user_form = UserUpdateForm(instance=request.user)
        profile_form = ProfileUpdateForm(instance=user_profile)

    context = {
        "profile": user_profile,
        "user_form": user_form,
        "profile_form": profile_form,
    }
    return render(request, "accounts/profile.html", context)


def home(request):
    return render(request, "home.html")