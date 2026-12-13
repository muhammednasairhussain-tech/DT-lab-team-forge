from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from .models import Team, TeamMember
from .forms import TeamForm
from hackathons.models import Hackathon


def team_list(request):
    query = request.GET.get('q', '').strip()
    hackathon_id = request.GET.get('hackathon')

    teams = Team.objects.select_related('leader', 'hackathon').prefetch_related('members').all()

    if hackathon_id:
        teams = teams.filter(hackathon_id=hackathon_id)

    if query:
        teams = teams.filter(
            Q(name__icontains=query) |
            Q(description__icontains=query) |
            Q(leader__username__icontains=query) |
            Q(hackathon__title__icontains=query)
        )

    hackathons = Hackathon.objects.all()

    context = {
        'teams': teams,
        'query': query,
        'hackathons': hackathons,
        'selected_hackathon': hackathon_id,
    }
    return render(request, 'teams/team_list.html', context)


def team_detail(request, pk):
    team = get_object_or_404(Team.objects.select_related('leader', 'hackathon'), pk=pk)
    members = team.members.select_related('user', 'user__profile').all()
    vacancies = team.vacancies.all()

    is_leader = (request.user == team.leader) if request.user.is_authenticated else False
    is_member = team.is_user_member(request.user)

    context = {
        'team': team,
        'members': members,
        'vacancies': vacancies,
        'is_leader': is_leader,
        'is_member': is_member,
    }
    return render(request, 'teams/team_detail.html', context)


@login_required
def team_create(request):
    hackathon_id = request.GET.get('hackathon')
    initial_hackathon = None
    if hackathon_id:
        initial_hackathon = get_object_or_404(Hackathon, pk=hackathon_id)

    if request.method == 'POST':
        form = TeamForm(request.POST)
        if form.is_valid():
            team = form.save(commit=False)
            team.leader = request.user
            team.save()

            # Automatically add creator as team member
            TeamMember.objects.create(team=team, user=request.user)

            messages.success(request, f"Team '{team.name}' created successfully! You are the team leader.")
            return redirect('team_detail', pk=team.pk)
        else:
            messages.error(request, "Please check the form for errors.")
    else:
        form = TeamForm(initial_hackathon=initial_hackathon)

    return render(request, 'teams/team_create.html', {'form': form, 'initial_hackathon': initial_hackathon})


@login_required
def my_teams(request):
    led_teams = Team.objects.filter(leader=request.user).select_related('hackathon').prefetch_related('members')
    member_teams = Team.objects.filter(members__user=request.user).exclude(leader=request.user).select_related('leader', 'hackathon').prefetch_related('members')

    context = {
        'led_teams': led_teams,
        'member_teams': member_teams,
    }
    return render(request, 'teams/my_teams.html', context)
