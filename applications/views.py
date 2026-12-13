from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.urls import reverse
from .models import Application
from .forms import ApplicationForm
from vacancies.models import Vacancy
from teams.models import Team, TeamMember
from notifications.models import Notification


@login_required
def apply_to_vacancy(request, vacancy_id):
    vacancy = get_object_or_404(
        Vacancy.objects.select_related('team', 'team__leader', 'team__hackathon'),
        pk=vacancy_id
    )

    # Validation 1: Vacancy is closed or no openings
    if not vacancy.is_open:
        messages.error(request, "This vacancy is currently closed and is not accepting applications.")
        return redirect('vacancy_detail', pk=vacancy.pk)

    # Validation 2: User is team leader
    if request.user == vacancy.team.leader:
        messages.warning(request, "You are the leader of this team; you cannot apply to your own vacancy.")
        return redirect('vacancy_detail', pk=vacancy.pk)

    # Validation 3: User is already a member
    if vacancy.team.is_user_member(request.user):
        messages.warning(request, "You are already a member of this team.")
        return redirect('vacancy_detail', pk=vacancy.pk)

    # Validation 4: Duplicate application
    if Application.objects.filter(student=request.user, vacancy=vacancy).exists():
        messages.warning(request, "You have already submitted an application for this vacancy.")
        return redirect('vacancy_detail', pk=vacancy.pk)

    if request.method == 'POST':
        form = ApplicationForm(request.POST)
        if form.is_valid():
            application = form.save(commit=False)
            application.student = request.user
            application.vacancy = vacancy
            application.status = 'pending'
            application.save()

            # Create notification for team leader
            applicant_name = request.user.profile.full_name if hasattr(request.user, 'profile') and request.user.profile.full_name else request.user.username
            Notification.objects.create(
                recipient=vacancy.team.leader,
                message=f"{applicant_name} has applied for your '{vacancy.title}' vacancy in {vacancy.team.name}.",
                link=reverse('manage_applications')
            )

            messages.success(request, "Application submitted successfully.")
            return redirect('my_applications')
        else:
            messages.error(request, "Please enter a valid message.")
    else:
        form = ApplicationForm()

    context = {
        'form': form,
        'vacancy': vacancy,
    }
    return render(request, 'applications/apply.html', context)


@login_required
def my_applications(request):
    applications = Application.objects.filter(student=request.user).select_related(
        'vacancy', 'vacancy__team', 'vacancy__team__hackathon', 'vacancy__team__leader'
    )
    return render(request, 'applications/my_applications.html', {'applications': applications})


@login_required
def manage_applications(request, team_id=None):
    # Find all teams led by this user
    led_teams = Team.objects.filter(leader=request.user)

    if team_id:
        current_team = get_object_or_404(led_teams, pk=team_id)
        applications = Application.objects.filter(
            vacancy__team=current_team
        ).select_related('student', 'student__profile', 'vacancy', 'vacancy__team')
    else:
        current_team = None
        applications = Application.objects.filter(
            vacancy__team__in=led_teams
        ).select_related('student', 'student__profile', 'vacancy', 'vacancy__team')

    context = {
        'applications': applications,
        'led_teams': led_teams,
        'current_team': current_team,
    }
    return render(request, 'applications/manage_applications.html', context)


@login_required
def accept_application(request, application_id):
    if request.method != 'POST':
        messages.error(request, "Invalid request method.")
        return redirect('manage_applications')

    application = get_object_or_404(
        Application.objects.select_related('vacancy', 'vacancy__team', 'student'),
        pk=application_id
    )
    team = application.vacancy.team
    vacancy = application.vacancy

    # Security check: Only team leader can accept
    if request.user != team.leader:
        messages.error(request, "Permission denied. You are not authorized to accept applications for this team.")
        return redirect('manage_applications')

    if application.status == 'accepted':
        messages.info(request, "This application has already been accepted.")
        return redirect('manage_applications')

    # Add student to team members (ensuring no duplicates)
    TeamMember.objects.get_or_create(team=team, user=application.student)

    # Update application status
    application.status = 'accepted'
    application.save()

    # Decrement vacancy openings and auto-close if full
    if vacancy.openings > 0:
        vacancy.openings -= 1
        if vacancy.openings == 0:
            vacancy.status = 'closed'
        vacancy.save()

    # Notify applicant
    Notification.objects.create(
        recipient=application.student,
        message=f"Your application for '{vacancy.title}' in team '{team.name}' has been accepted!",
        link=reverse('team_detail', kwargs={'pk': team.pk})
    )

    messages.success(request, f"Application accepted. {application.student.username} has been added to {team.name}.")
    return redirect('manage_applications')


@login_required
def reject_application(request, application_id):
    if request.method != 'POST':
        messages.error(request, "Invalid request method.")
        return redirect('manage_applications')

    application = get_object_or_404(
        Application.objects.select_related('vacancy', 'vacancy__team', 'student'),
        pk=application_id
    )
    team = application.vacancy.team
    vacancy = application.vacancy

    # Security check: Only team leader can reject
    if request.user != team.leader:
        messages.error(request, "Permission denied. You are not authorized to reject applications for this team.")
        return redirect('manage_applications')

    if application.status == 'rejected':
        messages.info(request, "This application has already been rejected.")
        return redirect('manage_applications')

    application.status = 'rejected'
    application.save()

    # Notify applicant
    Notification.objects.create(
        recipient=application.student,
        message=f"Your application for '{vacancy.title}' in team '{team.name}' has been rejected.",
        link=reverse('my_applications')
    )

    messages.info(request, "Application rejected.")
    return redirect('manage_applications')
