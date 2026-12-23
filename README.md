# ShiftWise

A web app for scheduling shifts, tracking attendance and handling leave requests.
I (Jaspal Singh) built it as a college project in 2025.

- **Admins** schedule shifts, manage users and roles, track attendance, and respond to leave requests and inquiries.
- **Employees** view and confirm shifts, clock in and out, ask for leave, and request swaps.

**Built with:** React, Vite, Tailwind CSS, Django REST Framework, PostgreSQL

## About the demo

The public demo is read-only, and every person and record in it is made up. Visitors choose "View as admin" or
"View as employee". The full app signs people in with an emailed code, a password and an ID code.

The payroll and reports pages are design prototypes: most of their numbers are placeholders.

## Run it locally

You need Python 3.11 and Node 22.

```bash
cd backend
python3.11 -m venv .venv
.venv/bin/pip install -r requirements.txt
cp .env.example .env
.venv/bin/python manage.py migrate
.venv/bin/python manage.py seed_demo
.venv/bin/python manage.py runserver
```

In a second terminal:

```bash
cd frontend
cp .env.example .env
npm ci
npm run dev
```

Open http://localhost:3000. Run the backend tests with `.venv/bin/python manage.py test`.

## Deploy for free on Render

1. Push this folder to a GitHub repository.
2. In Render, choose **New > Blueprint** and select the repository. Render reads `render.yaml`.
3. If Render gives either service a different address, correct `FRONTEND_URL` and `VITE_BACKEND_URL` in
   `render.yaml` and push again.

The demo needs no database account: it is read-only, so it rebuilds a small SQLite file each time it starts.
To run the full app, set `DATABASE_URL` to a PostgreSQL database and `DEMO_MODE` to `False`.

The free backend sleeps when nobody is using it, so the first visit can take about a minute.
