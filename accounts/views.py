from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from .forms import StudentRegistrationForm, StudentProfileForm, StudentLoginForm
from .models import Profile


def register_view(request):
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = StudentRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Account created successfully! Welcome to TeamForge.")
            return redirect('home')
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = StudentRegistrationForm()

    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = StudentLoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f"Welcome back, {user.username}!")
            next_url = request.GET.get('next') or request.POST.get('next') or 'home'
            return redirect(next_url)
        else:
            messages.error(request, "Invalid username or password.")
    else:
        form = StudentLoginForm()

    return render(request, 'accounts/login.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect('home')


def profile_view(request, username=None):
    if username:
        user = get_object_or_404(User, username=username)
    else:
        if not request.user.is_authenticated:
            messages.warning(request, "Please log in to view your profile.")
            return redirect('login')
        user = request.user

    profile, _ = Profile.objects.get_or_create(
        user=user,
        defaults={
            'full_name': user.get_full_name() or user.username,
            'college': 'Not specified',
            'course': 'Not specified',
            'skills': '',
            'bio': ''
        }
    )

    # Teams where user is leader or member
    user_memberships = user.team_memberships.select_related('team', 'team__hackathon').all()
    user_led_teams = user.led_teams.select_related('hackathon').all()

    context = {
        'profile_user': user,
        'profile': profile,
        'is_own_profile': request.user == user,
        'user_memberships': user_memberships,
        'user_led_teams': user_led_teams,
    }
    return render(request, 'accounts/profile.html', context)


@login_required
def profile_edit_view(request):
    profile, _ = Profile.objects.get_or_create(
        user=request.user,
        defaults={
            'full_name': request.user.get_full_name() or request.user.username,
            'college': 'Not specified',
            'course': 'Not specified',
            'skills': '',
            'bio': ''
        }
    )

    if request.method == 'POST':
        form = StudentProfileForm(request.POST, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated successfully.")
            return redirect('profile')
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = StudentProfileForm(instance=profile)

    return render(request, 'accounts/edit_profile.html', {'form': form, 'profile': profile})
