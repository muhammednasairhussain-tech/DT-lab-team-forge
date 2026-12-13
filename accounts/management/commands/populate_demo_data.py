from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import date, timedelta
from accounts.models import Profile
from hackathons.models import Hackathon
from teams.models import Team, TeamMember
from vacancies.models import Vacancy
from applications.models import Application
from notifications.models import Notification


class Command(BaseCommand):
    help = 'Populates the database with realistic demo data for students, hackathons, teams, vacancies, and applications.'

    def handle(self, *args, **options):
        self.stdout.write("Populating demo data for TeamForge...")

        # 1. Superuser
        if not User.objects.filter(username='admin').exists():
            admin_user = User.objects.create_superuser('admin', 'admin@teamforge.edu', 'admin123')
            Profile.objects.create(
                user=admin_user,
                full_name='System Administrator',
                college='TeamForge HQ',
                course='Platform Engineering',
                skills='Python, Django, System Architecture, DevOps',
                bio='TeamForge platform administrator managing student hackathons and teams.'
            )
            self.stdout.write(self.style.SUCCESS("Created superuser: admin / admin123"))

        # 2. Students
        students_data = [
            {
                'username': 'alice',
                'full_name': 'Alice Chen',
                'email': 'alice@stanford.edu',
                'college': 'Stanford University',
                'course': 'B.S. Computer Science',
                'skills': 'Python, Django, PostgreSQL, Docker, FastApi',
                'bio': 'Passionate backend developer with 3 hackathon wins. Love building scalable REST APIs and distributed microservices.'
            },
            {
                'username': 'bob',
                'full_name': 'Bob Martinez',
                'email': 'bob@mit.edu',
                'college': 'MIT',
                'course': 'B.S. EECS',
                'skills': 'React, TypeScript, Next.js, Tailwind CSS, UI/UX',
                'bio': 'Frontend developer and UI designer. Enthusiastic about creating accessible, pixel-perfect web experiences.'
            },
            {
                'username': 'charlie',
                'full_name': 'Charlie Zhang',
                'email': 'charlie@berkeley.edu',
                'college': 'UC Berkeley',
                'course': 'B.A. Data Science & AI',
                'skills': 'Python, PyTorch, Scikit-learn, Pandas, HuggingFace, LLMs',
                'bio': 'Machine learning researcher specializing in NLP and LLM agent frameworks.'
            },
            {
                'username': 'diana',
                'full_name': 'Diana Ross',
                'email': 'diana@cmu.edu',
                'college': 'Carnegie Mellon University',
                'course': 'B.S. Software Engineering',
                'skills': 'Java, Spring Boot, AWS, Kubernetes, CyberSecurity',
                'bio': 'Cloud systems fanatic and cloud-native security enthusiast looking for high-impact projects.'
            },
            {
                'username': 'evan',
                'full_name': 'Evan Brooks',
                'email': 'evan@harvard.edu',
                'college': 'Harvard College',
                'course': 'B.A. Computer Science',
                'skills': 'Flutter, Dart, Firebase, Swift, Mobile Development',
                'bio': 'Mobile app developer excited about cross-platform student productivity tools.'
            }
        ]

        student_users = {}
        for s in students_data:
            user, created = User.objects.get_or_create(username=s['username'], defaults={'email': s['email']})
            if created:
                user.set_password('password123')
                user.save()
            profile, _ = Profile.objects.get_or_create(
                user=user,
                defaults={
                    'full_name': s['full_name'],
                    'college': s['college'],
                    'course': s['course'],
                    'skills': s['skills'],
                    'bio': s['bio'],
                }
            )
            student_users[s['username']] = user
        self.stdout.write(self.style.SUCCESS("Created 5 demo students (all with password: 'password123')"))

        # 3. Hackathons
        today = date.today()
        hackathons_data = [
            {
                'title': 'HackMIT 2026',
                'description': 'MIT’s premier annual undergraduate hackathon bringing 1,000+ hackers from around the globe to build innovative software and hardware projects in 36 hours.',
                'organizer': 'MIT TechX',
                'start_date': today + timedelta(days=14),
                'end_date': today + timedelta(days=16),
                'registration_deadline': today + timedelta(days=7),
                'location': 'Cambridge, MA (Hybrid)',
                'website': 'https://hackmit.org'
            },
            {
                'title': 'CalHacks 13.0',
                'description': 'The world’s largest collegiate hackathon hosted at UC Berkeley. Build with cutting-edge tech in AI, decentralized systems, climate tech, and education.',
                'organizer': 'Cal Hacks Team',
                'start_date': today + timedelta(days=30),
                'end_date': today + timedelta(days=32),
                'registration_deadline': today + timedelta(days=20),
                'location': 'San Francisco, CA',
                'website': 'https://calhacks.io'
            },
            {
                'title': 'Global AI Hackathon 2026',
                'description': 'A fully virtual global hackathon exploring autonomous agents, multimodal models, and trustworthy AI with industry mentors from Google, OpenAI, and DeepMind.',
                'organizer': 'AI Student League',
                'start_date': today + timedelta(days=45),
                'end_date': today + timedelta(days=47),
                'registration_deadline': today + timedelta(days=35),
                'location': 'Online / Virtual',
                'website': 'https://globalaihackathon.com'
            },
            {
                'title': 'PennApps XXVI',
                'description': 'The nation’s first collegiate hackathon returns at the University of Pennsylvania with tracks in healthcare, fintech, web3, and social good.',
                'organizer': 'PennApps Organizing Committee',
                'start_date': today + timedelta(days=60),
                'end_date': today + timedelta(days=62),
                'registration_deadline': today + timedelta(days=50),
                'location': 'Philadelphia, PA',
                'website': 'https://pennapps.com'
            }
        ]

        hackathons = {}
        for h in hackathons_data:
            hack, _ = Hackathon.objects.get_or_create(title=h['title'], defaults=h)
            hackathons[h['title']] = hack
        self.stdout.write(self.style.SUCCESS("Created 4 upcoming hackathons"))

        # 4. Teams
        # Team 1: NeuralForge led by Alice
        team1, _ = Team.objects.get_or_create(
            name='NeuralForge',
            hackathon=hackathons['HackMIT 2026'],
            defaults={
                'leader': student_users['alice'],
                'description': 'We are building an interactive AI workspace where student teams can co-create mindmaps and system designs with real-time LLM agents.'
            }
        )
        TeamMember.objects.get_or_create(team=team1, user=student_users['alice'])
        TeamMember.objects.get_or_create(team=team1, user=student_users['charlie'])

        # Team 2: QuantumCoders led by Bob
        team2, _ = Team.objects.get_or_create(
            name='QuantumCoders',
            hackathon=hackathons['CalHacks 13.0'],
            defaults={
                'leader': student_users['bob'],
                'description': 'Designing a zero-knowledge verifiable credential system for university student clubs and hackathon achievements.'
            }
        )
        TeamMember.objects.get_or_create(team=team2, user=student_users['bob'])

        # Team 3: CyberKnights led by Diana
        team3, _ = Team.objects.get_or_create(
            name='CyberKnights',
            hackathon=hackathons['Global AI Hackathon 2026'],
            defaults={
                'leader': student_users['diana'],
                'description': 'Building an automated autonomous penetration testing agent that flags vulnerabilities in student web applications.'
            }
        )
        TeamMember.objects.get_or_create(team=team3, user=student_users['diana'])
        self.stdout.write(self.style.SUCCESS("Created 3 active student teams"))

        # 5. Vacancies
        # Vacancies in NeuralForge
        vac1, _ = Vacancy.objects.get_or_create(
            team=team1,
            title='Frontend UI/UX Specialist',
            defaults={
                'description': 'We need a frontend developer skilled in React, Tailwind, and interactive canvas components (such as React Flow or HTML Canvas) to build the whiteboard UI.',
                'required_skills': 'React, TypeScript, Tailwind CSS, Canvas API',
                'openings': 1,
                'status': 'open'
            }
        )
        vac2, _ = Vacancy.objects.get_or_create(
            team=team1,
            title='Backend & DevOps Engineer',
            defaults={
                'description': 'Help optimize our async Python WebSocket server, manage Redis caching, and deploy containerized services on cloud infrastructure.',
                'required_skills': 'Python, Django, WebSockets, Docker, Redis',
                'openings': 1,
                'status': 'open'
            }
        )

        # Vacancies in QuantumCoders
        vac3, _ = Vacancy.objects.get_or_create(
            team=team2,
            title='Smart Contract & Cryptography Dev',
            defaults={
                'description': 'Looking for someone experienced in smart contract development or zero-knowledge cryptography protocols to write verifier contracts.',
                'required_skills': 'Solidity, Rust, Python, Web3, Cryptography',
                'openings': 2,
                'status': 'open'
            }
        )

        # Vacancies in CyberKnights
        vac4, _ = Vacancy.objects.get_or_create(
            team=team3,
            title='LLM Security Researcher',
            defaults={
                'description': 'Looking for an AI enthusiast familiar with prompt injection testing, red-teaming techniques, and Python evaluation scripts.',
                'required_skills': 'Python, Prompt Engineering, Security, LLMs',
                'openings': 1,
                'status': 'open'
            }
        )
        self.stdout.write(self.style.SUCCESS("Created 4 open vacancies"))

        # 6. Applications
        # Evan applied to NeuralForge frontend role
        app1, created = Application.objects.get_or_create(
            student=student_users['evan'],
            vacancy=vac1,
            defaults={
                'message': 'Hi Alice! I have built several interactive frontend web and mobile dashboards. I am super excited about real-time collaborative canvas applications and would love to build the UI for NeuralForge!',
                'status': 'pending'
            }
        )
        if created:
            Notification.objects.create(
                recipient=team1.leader,
                message=f"Evan Brooks has applied for your 'Frontend UI/UX Specialist' vacancy in NeuralForge.",
                link='/applications/manage/'
            )

        # Bob applied to CyberKnights
        app2, created = Application.objects.get_or_create(
            student=student_users['bob'],
            vacancy=vac4,
            defaults={
                'message': 'Hey Diana! I have experience doing red teaming tests on multimodal APIs. Would love to join CyberKnights for the Global AI Hackathon.',
                'status': 'pending'
            }
        )
        if created:
            Notification.objects.create(
                recipient=team3.leader,
                message=f"Bob Martinez has applied for your 'LLM Security Researcher' vacancy in CyberKnights.",
                link='/applications/manage/'
            )

        self.stdout.write(self.style.SUCCESS("Demo data successfully populated!"))
