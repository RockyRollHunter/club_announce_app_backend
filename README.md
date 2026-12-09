# InSync — Campus Club & Event Hub (Backend)

Django REST Framework backend powering InSync, supporting school club announcements, event schedules and registrations, QR check-in workflows, and student/canteen feedback.

## Key Capabilities

- **Events & Announcements API:** Serves school-wide events and club bulletins with schedules, venues, rules, and organizer details.
- **Registration & Attendance Support:** Handles event sign-ups and check-in/staff verification endpoints.
- **Feedback & Canteen Endpoints:** Stores student feedback submissions and daily canteen/meal ratings.
- **Seeded Demo Dataset:** Pre-populated with sample campus data (`db.sqlite3`) for local testing and live walkthroughs.

## Intended Features

- **Timeline, Campus Navigation & Engagement Endpoints:** Backend support for structured event run-of-show timelines, campus zone layouts, polls, and discussion threads.

## Tech Stack

- **Framework:** Python, Django, Django REST Framework
- **Database:** SQLite (`db.sqlite3` seeded demo dataset)
- **Hosting:** Render
- **Frontend Client:** [InSync Flutter Frontend](https://github.com/rockyrollhunter/club_announce_app_frontend)

# AI Assistance: 

Used AI tools during development to brainstorm API/data structure, troubleshoot environment and deployment errors, and speed up boilerplate and documentation drafting, with all code and seeded data reviewed and integrated manually.

## Project Structure

```text
.
├── manage.py
├── db.sqlite3
├── requirements.txt
├── club_announce_app_backend/   # Django project config (settings, root URLs, WSGI/ASGI)
└── events/                      # Core API app (models, serializers, event/canteen/check-in views)