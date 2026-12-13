from django.shortcuts import render, get_object_or_404
from django.db.models import Q
from .models import Hackathon


def hackathon_list(request):
    query = request.GET.get('q', '').strip()
    hackathons = Hackathon.objects.all()

    if query:
        hackathons = hackathons.filter(
            Q(title__icontains=query) |
            Q(organizer__icontains=query) |
            Q(location__icontains=query) |
            Q(description__icontains=query)
        )

    context = {
        'hackathons': hackathons,
        'query': query,
    }
    return render(request, 'hackathons/hackathon_list.html', context)


def hackathon_detail(request, pk):
    hackathon = get_object_or_404(Hackathon, pk=pk)
    teams = hackathon.teams.select_related('leader').prefetch_related('members', 'vacancies').all()

    context = {
        'hackathon': hackathon,
        'teams': teams,
    }
    return render(request, 'hackathons/hackathon_detail.html', context)
