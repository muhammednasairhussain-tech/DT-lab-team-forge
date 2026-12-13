from django.shortcuts import render
from hackathons.models import Hackathon
from vacancies.models import Vacancy
from teams.models import Team


def home_view(request):
    featured_hackathons = Hackathon.objects.all()[:3]
    recent_vacancies = Vacancy.objects.filter(status='open').select_related('team', 'team__hackathon')[:6]
    recent_teams = Team.objects.select_related('leader', 'hackathon').prefetch_related('members')[:4]

    context = {
        'featured_hackathons': featured_hackathons,
        'recent_vacancies': recent_vacancies,
        'recent_teams': recent_teams,
    }
    return render(request, 'home.html', context)
