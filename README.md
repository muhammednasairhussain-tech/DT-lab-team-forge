# TeamForge 🚀

A web platform for college students to find teammates for hackathons, engineering competitions, and technical projects.

---

## 📖 Description

**TeamForge** is a student team-formation platform—designed like a targeted student network specifically focused on assembling hackathon teams. Students can showcase their skills, explore upcoming hackathons, form teams, post vacancies for specific technical or design roles, search open positions, submit applications, and manage team rosters.

---

## ✨ Features

1. **Student Authentication & Profiles**
   - Full student registration with Username, Email, Password, Full Name, College, Course, and Skills.
   - Dynamic profile pages displaying academic background, bio, and technical skills as badges.
   - Profile editing to keep skills and details updated.

2. **Hackathon Directory**
   - Browse upcoming campus and virtual hackathons.
   - Detailed event pages with organizer info, registration deadlines, competition dates, venue/links, and participating teams.
   - Admin management for creating and scheduling hackathons.

3. **Team Management**
   - Students can create teams targeted for specific hackathons.
   - Team creator automatically becomes the **Team Leader** and first team member.
   - Dedicated team rosters with member skills and leader indicators.
   - Duplicate team membership prevention.

4. **Vacancy & Role System**
   - Team leaders can post, edit, close, and delete vacancies for needed positions (e.g., Backend Developer, UI/UX Designer, ML Engineer).
   - Specify required skills and number of openings.
   - Auto-closing of vacancies once all openings are filled.

5. **Search & Browsing**
   - Comprehensive search and filter interface for open roles by role title, required skills, team name, and hackathon.

6. **Application Workflow**
   - Students can apply to open vacancies with a personalized pitch/message.
   - Prevention of duplicate applications or applications to closed roles.
   - Team leaders have a dedicated **Manage Applications** portal to review candidate profiles, skills, and pitches.
   - **Accept** adds the applicant to the team roster and decrements remaining openings.
   - **Reject** declines the application without modifying team membership.

7. **Notifications & Alerts**
   - Real-time notification system alerting team leaders when students apply.
   - Instant notifications to applicants upon acceptance or rejection.
   - Unread notification count badge in navigation bar.
   - Mark as read / mark all as read support.

8. **Django Admin Panel**
   - Comprehensive admin views for Students, Profiles, Hackathons, Teams, Team Members, Vacancies, Applications, and Notifications.

---

## 🛠 Technology Stack

* **Backend:** Python, Django
* **Database:** SQLite
* **Frontend:** HTML5, CSS3, Bootstrap 5, Bootstrap Icons
* **Architecture:** Django ORM, Django Auth, Django Templates, Context Processors

---

## 📦 Project Structure

```text
teamfordge-ai/
│
├── manage.py                     # Django management script
├── requirements.txt              # Project dependencies
├── db.sqlite3                    # SQLite database
│
├── teamforge/                    # Project configuration
│   ├── settings.py               # Django settings & context processors
│   ├── urls.py                   # Master routing
│   ├── views.py                  # Home landing view
│   ├── e2e_tests.py              # End-to-end integration tests
│   ├── asgi.py
│   └── wsgi.py
│
├── accounts/                     # User authentication & student profiles
│   ├── models.py                 # Profile model
│   ├── forms.py                  # Registration, Profile, Login forms
│   ├── views.py                  # Auth & profile views
│   ├── urls.py
│   ├── admin.py
│   ├── tests.py
│   └── management/commands/      # populate_demo_data command
│
├── hackathons/                   # Hackathon directory & details
│   ├── models.py                 # Hackathon model
│   ├── views.py                  # Hackathon browsing views
│   ├── urls.py
│   └── admin.py
│
├── teams/                        # Team formation & memberships
│   ├── models.py                 # Team and TeamMember models
│   ├── forms.py                  # Team creation form
│   ├── views.py                  # Team roster & My Teams views
│   ├── urls.py
│   ├── admin.py
│   └── tests.py
│
├── vacancies/                    # Role posting & searching
│   ├── models.py                 # Vacancy model
│   ├── forms.py                  # VacancyForm
│   ├── views.py                  # Vacancy browsing, search, CRUD
│   ├── urls.py
│   ├── admin.py
│   └── tests.py
│
├── applications/                 # Candidate application lifecycle
│   ├── models.py                 # Application model
│   ├── forms.py                  # ApplicationForm
│   ├── views.py                  # Apply, My Applications, Manage Applications
│   ├── urls.py
│   ├── admin.py
│   └── tests.py
│
├── notifications/                # Student notification system
│   ├── models.py                 # Notification model
│   ├── context_processors.py     # Unread count processor
│   ├── views.py                  # Notification list & mark-as-read
│   ├── urls.py
│   ├── admin.py
│   └── tests.py
│
├── templates/                    # Clean Bootstrap 5 templates
│   ├── base.html                 # Navigation, alerts, footer
│   ├── home.html                 # Hero & showcase landing
│   ├── accounts/
│   ├── hackathons/
│   ├── teams/
│   ├── vacancies/
│   ├── applications/
│   └── notifications/
│
└── static/                       # Static files
    ├── css/style.css             # Custom styles & badge accents
    └── js/
```

---

## 🚀 Installation & Setup

1. **Clone or navigate to the project directory:**
   ```bash
   cd teamfordge-ai
   ```

2. **Create and activate a virtual environment (optional but recommended):**
   ```bash
   python -m venv venv
   # On Windows:
   venv\Scripts\activate
   # On macOS/Linux:
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Apply database migrations:**
   ```bash
   python manage.py migrate
   ```

5. **Seed Demo Data (creates admin, 5 students, 4 hackathons, teams, vacancies, and applications):**
   ```bash
   python manage.py populate_demo_data
   ```

6. **Start the development server for LAN / Local Network access:**
   ```bash
   python manage.py runserver 0.0.0.0:8000
   ```
   *Binding to `0.0.0.0:8000` allows any phone, laptop, or peer on your local Wi-Fi / network to connect.*

7. **Access the application:**
   * **From your own machine:**
     Visit [http://127.0.0.1:8000/](http://127.0.0.1:8000/) or [http://localhost:8000/](http://localhost:8000/)
   * **From other devices on the same Wi-Fi / LAN:**
     Visit `http://<your-ip-address>:8000/` (e.g. `http://192.168.1.101:8000/`)
     > **Note on Browser HTTPS Warnings:** Modern mobile browsers often default to `https://` if no protocol is typed. Make sure to explicitly prefix the URL with **`http://`** (not `https://`). Registration is completely open to any new student!

---

## 🔑 Demo Credentials

All seeded demo accounts use the standard password: `password123`

| Role | Username | Password | Notes |
| :--- | :--- | :--- | :--- |
| **Administrator** | `admin` | `admin123` | Django Admin access at `/admin/` |
| **Team Leader** | `alice` | `password123` | Leads *NeuralForge* (HackMIT) |
| **Team Leader** | `bob` | `password123` | Leads *QuantumCoders* (CalHacks) |
| **Team Leader** | `diana` | `password123` | Leads *CyberKnights* (Global AI Hackathon) |
| **Student** | `charlie` | `password123` | Member of NeuralForge |
| **Applicant** | `evan` | `password123` | Has applied to NeuralForge |

---

## 🧪 Running Automated Tests

Run the complete test suite (20 tests covering all models, views, permissions, edge cases, and end-to-end user flows):

```bash
python manage.py test
```
