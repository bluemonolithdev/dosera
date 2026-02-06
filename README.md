# Dosera — Interactive Video Learning Platform

Dosera transforms passive video learning into an engaging, interactive experience. Videos pause at strategic moments to present quizzes, code challenges, and reflective exercises — so learners master skills by **doing**, not just watching.

## Tech Stack

| Layer | Technology |
|-------|-----------|
| **Backend** | Django 5.x + Django REST Framework |
| **Frontend** | Next.js 15 (coming soon) |
| **Database** | PostgreSQL 16 |
| **Cache/Queue** | Redis 7 + Celery |
| **Payments** | Stripe (subscriptions + one-time) |
| **Video** | Mux / HLS adaptive streaming |
| **Auth** | JWT (SimpleJWT) + Google/GitHub OAuth |
| **Docs** | OpenAPI 3.0 (drf-spectacular) |

## Quick Start

### Option 1: Docker Compose (recommended — full stack)

```bash
# Clone the repo
git clone https://github.com/bluemonolithdev/dosera.git
cd dosera

# Start everything (Postgres, Redis, Django, Next.js, Celery)
docker compose up --build

# In another terminal — run migrations and seed data:
docker compose exec backend python manage.py migrate
docker compose exec backend python manage.py seed_data
docker compose exec backend python manage.py createsuperuser
```

Visit:
- **Frontend:** http://localhost:3000
- **API:** http://localhost:8000/api/v1/
- **Admin:** http://localhost:8000/admin/
- **Swagger Docs:** http://localhost:8000/api/docs/

### Option 2: Local Development (no Docker)

**Backend (SQLite):**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_data
python manage.py runserver
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```

### Docker Compose Services

| Service | Port | Description |
|---------|------|-------------|
| `frontend` | 3000 | Next.js dev server with hot reload |
| `backend` | 8000 | Django REST API + Admin |
| `db` | 5432 | PostgreSQL 16 |
| `redis` | 6379 | Cache + Celery broker |
| `celery` | — | Async task worker |
| `celery-beat` | — | Scheduled task runner |

## API Endpoints

### Auth (`/api/v1/auth/`)
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/register/` | Register with email/password |
| POST | `/login/` | Login, get JWT tokens |
| POST | `/logout/` | Logout, blacklist token |
| POST | `/token/refresh/` | Refresh access token |

### Users (`/api/v1/users/`)
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET/PUT | `/me/` | Get/update current user |
| POST | `/me/password/` | Change password |
| GET/PUT | `/me/instructor/` | Instructor profile |
| GET | `/instructors/` | List verified instructors |
| GET | `/{id}/` | Public user profile |

### Courses (`/api/v1/courses/`)
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | List courses (filter, search, sort) |
| POST | `/` | Create course (instructor) |
| GET | `/{slug}/` | Course detail |
| POST | `/{slug}/enroll/` | Enroll in course |
| POST | `/{slug}/publish/` | Publish course |
| GET | `/categories/` | List categories |
| GET | `/my/enrollments/` | My enrolled courses |
| GET | `/my/teaching/` | My taught courses |

### Interactive (`/api/v1/interactive/`)
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/lessons/{id}/elements/` | Get interactive elements |
| POST | `/elements/{id}/submit/quiz/` | Submit quiz answer |
| POST | `/elements/{id}/submit/code/` | Submit code challenge |
| POST | `/elements/{id}/submit/pause/` | Submit reflection |
| GET | `/lessons/{id}/my-responses/` | My responses |

### Progress (`/api/v1/progress/`)
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/stats/` | Learning statistics dashboard |
| GET | `/streak/` | Current learning streak |
| POST | `/watch/` | Update video watch position |
| GET | `/courses/` | All course progress |
| GET | `/achievements/` | Earned achievements |

### Payments (`/api/v1/payments/`)
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/plans/` | Available subscription plans |
| GET | `/subscription/` | My subscription |
| POST | `/checkout/` | Create Stripe checkout |
| POST | `/billing-portal/` | Stripe billing portal |
| POST | `/webhook/` | Stripe webhook |

### Certificates (`/api/v1/certificates/`)
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | My certificates |
| POST | `/generate/{course_id}/` | Generate certificate |
| GET | `/verify/{uuid}/` | Public verification |

## Seed Data Accounts

| Email | Password | Role |
|-------|----------|------|
| admin@dosera.com | admin123! | Admin |
| sarah.chen@dosera.com | instructor123! | Instructor |
| james.murphy@dosera.com | instructor123! | Instructor |
| marcus@example.com | student123! | Student |
| priya@example.com | student123! | Student |

## Project Structure

```
dosera/
├── backend/                   # Django REST API
│   ├── Dockerfile
│   ├── dosera/                # Project config & settings
│   │   ├── settings/          # base, development, production
│   │   ├── urls.py            # Root URL config
│   │   └── celery.py          # Celery configuration
│   ├── apps/
│   │   ├── users/             # Auth, profiles, RBAC
│   │   ├── courses/           # Courses, sections, lessons, reviews
│   │   ├── interactive/       # Quizzes, code challenges, pause points
│   │   ├── progress/          # Watch progress, streaks, achievements
│   │   ├── payments/          # Stripe subscriptions & purchases
│   │   └── certificates/      # Completion certificates
│   └── utils/                 # Permissions, mixins, exceptions
├── frontend/                  # Next.js Frontend
│   ├── Dockerfile / Dockerfile.dev
│   ├── src/
│   │   ├── app/               # Pages (App Router)
│   │   │   ├── page.tsx       # Homepage
│   │   │   ├── courses/       # Course catalog
│   │   │   ├── course/[slug]/ # Course detail
│   │   │   ├── learn/[slug]/  # Video player + interactive
│   │   │   ├── dashboard/     # Student dashboard
│   │   │   ├── login/         # Auth
│   │   │   ├── register/
│   │   │   ├── pricing/       # Subscription plans
│   │   │   └── verify/[id]/   # Certificate verification
│   │   ├── components/        # Reusable components
│   │   │   ├── layout/        # Navbar, Footer, AuthProvider
│   │   │   ├── course/        # CourseCard
│   │   │   └── interactive/   # QuizOverlay, CodeOverlay, PauseOverlay
│   │   ├── stores/            # Zustand state (auth)
│   │   ├── lib/               # API client, utils
│   │   └── types/             # TypeScript interfaces
│   └── public/
├── docker-compose.yml         # Full stack orchestration
├── .env.example
└── README.md
```

## License

Private — All rights reserved.
