from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from .models import Vacancy
from .forms import VacancyForm
from teams.models import Team


def vacancy_list(request):
    query = request.GET.get('q', '').strip()
    status_filter = request.GET.get('status', 'open')  # Default to 'open'
    skill_filter = request.GET.get('skill', '').strip()

    vacancies = Vacancy.objects.select_related('team', 'team__leader', 'team__hackathon').all()

    if status_filter in ['open', 'closed']:
        vacancies = vacancies.filter(status=status_filter)

    if skill_filter:
        vacancies = vacancies.filter(required_skills__icontains=skill_filter)

    if query:
        vacancies = vacancies.filter(
            Q(title__icontains=query) |
            Q(required_skills__icontains=query) |
            Q(description__icontains=query) |
            Q(team__name__icontains=query) |
            Q(team__hackathon__title__icontains=query)
        )

    context = {
        'vacancies': vacancies,
        'query': query,
        'status_filter': status_filter,
        'skill_filter': skill_filter,
    }
    return render(request, 'vacancies/vacancy_list.html', context)


def vacancy_detail(request, pk):
    vacancy = get_object_or_404(
        Vacancy.objects.select_related('team', 'team__leader', 'team__hackathon'),
        pk=pk
    )

    is_leader = (request.user == vacancy.team.leader) if request.user.is_authenticated else False
    is_member = vacancy.team.is_user_member(request.user) if request.user.is_authenticated else False

    user_application = None
    if request.user.is_authenticated:
        user_application = vacancy.applications.filter(student=request.user).first()

    context = {
        'vacancy': vacancy,
        'is_leader': is_leader,
        'is_member': is_member,
        'user_application': user_application,
    }
    return render(request, 'vacancies/vacancy_detail.html', context)


@login_required
def vacancy_create(request, team_id):
    team = get_object_or_404(Team, pk=team_id)

    # Permission check: Only team leader can create vacancy
    if request.user != team.leader:
        messages.error(request, "Permission denied. Only the team leader can create vacancies for this team.")
        return redirect('team_detail', pk=team.pk)

    if request.method == 'POST':
        form = VacancyForm(request.POST)
        if form.is_valid():
            vacancy = form.save(commit=False)
            vacancy.team = team
            vacancy.save()
            messages.success(request, f"Vacancy '{vacancy.title}' created successfully!")
            return redirect('vacancy_detail', pk=vacancy.pk)
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = VacancyForm()

    context = {
        'form': form,
        'team': team,
    }
    return render(request, 'vacancies/vacancy_create.html', context)


@login_required
def vacancy_edit(request, pk):
    vacancy = get_object_or_404(Vacancy, pk=pk)

    # Permission check: Only team leader can edit
    if request.user != vacancy.team.leader:
        messages.error(request, "Permission denied. You are not authorized to edit this vacancy.")
        return redirect('vacancy_detail', pk=vacancy.pk)

    if request.method == 'POST':
        form = VacancyForm(request.POST, instance=vacancy)
        if form.is_valid():
            form.save()
            messages.success(request, "Vacancy updated successfully.")
            return redirect('vacancy_detail', pk=vacancy.pk)
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = VacancyForm(instance=vacancy)

    context = {
        'form': form,
        'vacancy': vacancy,
    }
    return render(request, 'vacancies/vacancy_edit.html', context)


@login_required
def vacancy_toggle_status(request, pk):
    if request.method != 'POST':
        messages.error(request, "Invalid request method.")
        return redirect('vacancy_detail', pk=pk)

    vacancy = get_object_or_404(Vacancy, pk=pk)

    if request.user != vacancy.team.leader:
        messages.error(request, "Permission denied. Only the team leader can change vacancy status.")
        return redirect('vacancy_detail', pk=vacancy.pk)

    if vacancy.status == 'open':
        vacancy.status = 'closed'
        messages.info(request, f"Vacancy '{vacancy.title}' has been closed.")
    else:
        vacancy.status = 'open'
        messages.success(request, f"Vacancy '{vacancy.title}' has been reopened.")

    vacancy.save()
    return redirect('vacancy_detail', pk=vacancy.pk)


@login_required
def vacancy_delete(request, pk):
    if request.method != 'POST':
        messages.error(request, "Invalid request method.")
        return redirect('vacancy_detail', pk=pk)

    vacancy = get_object_or_404(Vacancy, pk=pk)
    team_pk = vacancy.team.pk

    if request.user != vacancy.team.leader:
        messages.error(request, "Permission denied. Only the team leader can delete this vacancy.")
        return redirect('vacancy_detail', pk=vacancy.pk)

    vacancy.delete()
    messages.success(request, "Vacancy deleted successfully.")
    return redirect('team_detail', pk=team_pk)
