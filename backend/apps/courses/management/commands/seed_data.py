"""Seed the database with sample data for development."""

from django.core.management.base import BaseCommand
from django.utils.text import slugify

from apps.certificates.models import Certificate
from apps.courses.models import Category, Course, Enrollment, Lesson, Review, Section
from apps.interactive.models import CodeChallenge, InteractiveElement, PauseQuestion, QuizQuestion
from apps.payments.models import SubscriptionPlan
from apps.progress.models import Achievement
from apps.users.models import InstructorProfile, User


class Command(BaseCommand):
    help = "Seed database with sample data for development"

    def add_arguments(self, parser):
        parser.add_argument("--flush", action="store_true", help="Delete existing data before seeding")

    def handle(self, *args, **options):
        if options["flush"]:
            self.stdout.write("Flushing existing data...")
            Certificate.objects.all().delete()
            Review.objects.all().delete()
            Enrollment.objects.all().delete()
            InteractiveElement.objects.all().delete()
            Lesson.objects.all().delete()
            Section.objects.all().delete()
            Course.objects.all().delete()
            Category.objects.all().delete()
            SubscriptionPlan.objects.all().delete()
            Achievement.objects.all().delete()
            User.objects.filter(is_superuser=False).delete()

        self._create_users()
        self._create_categories()
        self._create_plans()
        self._create_achievements()
        self._create_courses()
        self.stdout.write(self.style.SUCCESS("✅ Seed data created successfully!"))

    def _create_users(self):
        self.stdout.write("Creating users...")

        # Admin
        self.admin, _ = User.objects.get_or_create(
            email="admin@dosera.com",
            defaults={
                "first_name": "Admin",
                "last_name": "User",
                "role": "admin",
                "is_staff": True,
                "is_superuser": True,
                "is_email_verified": True,
            },
        )
        self.admin.set_password("admin123!")
        self.admin.save()

        # Instructors
        self.instructor1, _ = User.objects.get_or_create(
            email="sarah.chen@dosera.com",
            defaults={
                "first_name": "Sarah",
                "last_name": "Chen",
                "role": "instructor",
                "bio": "Senior Software Engineer at Google. 10+ years building scalable systems. Passionate about teaching clean code and system design.",
                "is_email_verified": True,
            },
        )
        self.instructor1.set_password("instructor123!")
        self.instructor1.save()
        InstructorProfile.objects.update_or_create(
            user=self.instructor1,
            defaults={
                "headline": "Senior Software Engineer & Tech Educator",
                "specializations": ["Python", "System Design", "Backend Architecture"],
                "is_verified": True,
            },
        )

        self.instructor2, _ = User.objects.get_or_create(
            email="james.murphy@dosera.com",
            defaults={
                "first_name": "James",
                "last_name": "Murphy",
                "role": "instructor",
                "bio": "Full-stack developer and course creator. Built 3 startups. Teaching React, Node.js, and modern web development.",
                "is_email_verified": True,
            },
        )
        self.instructor2.set_password("instructor123!")
        self.instructor2.save()
        InstructorProfile.objects.update_or_create(
            user=self.instructor2,
            defaults={
                "headline": "Full-Stack Developer & Startup Founder",
                "specializations": ["React", "Node.js", "TypeScript", "AWS"],
                "is_verified": True,
            },
        )

        # Students
        self.student1, _ = User.objects.get_or_create(
            email="marcus@example.com",
            defaults={
                "first_name": "Marcus",
                "last_name": "Johnson",
                "role": "student",
                "is_email_verified": True,
            },
        )
        self.student1.set_password("student123!")
        self.student1.save()

        self.student2, _ = User.objects.get_or_create(
            email="priya@example.com",
            defaults={
                "first_name": "Priya",
                "last_name": "Sharma",
                "role": "student",
                "is_email_verified": True,
            },
        )
        self.student2.set_password("student123!")
        self.student2.save()

    def _create_categories(self):
        self.stdout.write("Creating categories...")
        cats = [
            ("Web Development", "web-development", "💻", 0),
            ("Data Science", "data-science", "📊", 1),
            ("Mobile Development", "mobile-development", "📱", 2),
            ("DevOps & Cloud", "devops-cloud", "☁️", 3),
            ("Programming Languages", "programming-languages", "🔤", 4),
            ("System Design", "system-design", "🏗️", 5),
            ("Cybersecurity", "cybersecurity", "🔒", 6),
        ]
        self.categories = {}
        for name, slug, icon, order in cats:
            cat, _ = Category.objects.get_or_create(
                slug=slug, defaults={"name": name, "icon": icon, "order": order}
            )
            self.categories[slug] = cat

    def _create_plans(self):
        self.stdout.write("Creating subscription plans...")
        plans = [
            {
                "name": "Free",
                "slug": "free",
                "price_monthly": 0,
                "price_annual": 0,
                "features": ["Access to free courses", "Basic progress tracking", "Community forums"],
                "max_courses": 3,
                "trial_days": 0,
                "order": 0,
            },
            {
                "name": "Pro",
                "slug": "pro",
                "price_monthly": 29,
                "price_annual": 290,
                "features": [
                    "Unlimited course access",
                    "Interactive code challenges",
                    "Certificate generation",
                    "Priority support",
                    "Offline downloads",
                ],
                "max_courses": -1,
                "trial_days": 7,
                "order": 1,
            },
            {
                "name": "Team",
                "slug": "team",
                "price_monthly": 49,
                "price_annual": 490,
                "features": [
                    "Everything in Pro",
                    "Team analytics dashboard",
                    "Admin controls",
                    "Custom learning paths",
                    "SSO integration",
                    "Invoice billing",
                ],
                "max_courses": -1,
                "trial_days": 14,
                "order": 2,
            },
        ]
        for plan_data in plans:
            SubscriptionPlan.objects.get_or_create(slug=plan_data["slug"], defaults=plan_data)

    def _create_achievements(self):
        self.stdout.write("Creating achievements...")
        achievements = [
            ("First Steps", "first-steps", "🎯", "first_course", 1, "Complete your first course"),
            ("Week Warrior", "week-warrior", "🔥", "streak_days", 7, "Maintain a 7-day learning streak"),
            ("Month Master", "month-master", "💪", "streak_days", 30, "Maintain a 30-day learning streak"),
            ("Lesson Legend", "lesson-legend", "📚", "lessons_completed", 50, "Complete 50 lessons"),
            ("Course Collector", "course-collector", "🏆", "courses_completed", 5, "Complete 5 courses"),
            ("Perfect Score", "perfect-score", "💯", "quizzes_perfect", 10, "Score 100% on 10 quizzes"),
        ]
        for name, slug, icon, criteria_type, criteria_value, description in achievements:
            Achievement.objects.get_or_create(
                slug=slug,
                defaults={
                    "name": name,
                    "icon": icon,
                    "criteria_type": criteria_type,
                    "criteria_value": criteria_value,
                    "description": description,
                },
            )

    def _create_courses(self):
        self.stdout.write("Creating courses with lessons and interactive elements...")

        # ── Course 1: Advanced Node.js ─────────────────────────────────
        course1, _ = Course.objects.get_or_create(
            slug="advanced-nodejs-architecture",
            defaults={
                "title": "Advanced Node.js Architecture",
                "description": "Master building scalable, production-ready Node.js applications. Learn clean architecture, design patterns, microservices, event-driven systems, and deployment strategies used by top companies.",
                "short_description": "Build scalable Node.js apps with clean architecture and design patterns.",
                "instructor": self.instructor2,
                "category": self.categories["web-development"],
                "difficulty": "advanced",
                "price": 79.00,
                "is_free": False,
                "status": "published",
                "is_featured": True,
                "requirements": [
                    "Intermediate JavaScript/Node.js experience",
                    "Basic understanding of REST APIs",
                    "Familiarity with npm and package management",
                ],
                "what_youll_learn": [
                    "Clean architecture patterns for Node.js",
                    "Build and deploy microservices",
                    "Implement event-driven architectures",
                    "Advanced error handling and logging",
                    "Performance optimization techniques",
                    "Docker and Kubernetes deployment",
                ],
                "tags": ["nodejs", "architecture", "backend", "microservices", "javascript"],
                "avg_rating": 4.72,
                "total_reviews": 342,
                "total_students": 2847,
            },
        )

        s1, _ = Section.objects.get_or_create(
            course=course1, order=0, defaults={"title": "Introduction & Setup"}
        )
        s2, _ = Section.objects.get_or_create(
            course=course1, order=1, defaults={"title": "Clean Architecture Fundamentals"}
        )
        s3, _ = Section.objects.get_or_create(
            course=course1, order=2, defaults={"title": "Building Your First Microservice"}
        )

        # Lessons for Section 1
        l1, _ = Lesson.objects.get_or_create(
            slug="course-overview-nodejs",
            defaults={
                "section": s1,
                "title": "Course Overview & What You'll Build",
                "description": "Introduction to the course structure and the real-world project we'll build together.",
                "video_duration_seconds": 480,
                "order": 0,
                "is_free_preview": True,
            },
        )
        l2, _ = Lesson.objects.get_or_create(
            slug="dev-environment-setup",
            defaults={
                "section": s1,
                "title": "Development Environment Setup",
                "description": "Set up Node.js, Docker, VS Code extensions, and project scaffolding.",
                "video_duration_seconds": 720,
                "order": 1,
                "is_free_preview": True,
            },
        )

        # Lessons for Section 2
        l3, _ = Lesson.objects.get_or_create(
            slug="solid-principles-nodejs",
            defaults={
                "section": s2,
                "title": "SOLID Principles in Node.js",
                "description": "Apply SOLID design principles to write maintainable Node.js code.",
                "video_duration_seconds": 1200,
                "order": 0,
            },
        )
        l4, _ = Lesson.objects.get_or_create(
            slug="dependency-injection-patterns",
            defaults={
                "section": s2,
                "title": "Dependency Injection Patterns",
                "description": "Implement DI containers and IoC for testable, loosely-coupled code.",
                "video_duration_seconds": 900,
                "order": 1,
            },
        )

        # Lessons for Section 3
        l5, _ = Lesson.objects.get_or_create(
            slug="microservice-architecture-overview",
            defaults={
                "section": s3,
                "title": "Microservice Architecture Overview",
                "description": "Understand when and how to decompose a monolith into microservices.",
                "video_duration_seconds": 1080,
                "order": 0,
            },
        )

        # Interactive Elements
        # Quiz on SOLID principles
        elem1, _ = InteractiveElement.objects.get_or_create(
            lesson=l3,
            trigger_timestamp_seconds=480,
            defaults={
                "element_type": "quiz",
                "title": "SOLID Principles Check",
                "description": "Test your understanding of SOLID principles.",
                "is_required": True,
                "points": 20,
            },
        )
        QuizQuestion.objects.get_or_create(
            element=elem1,
            order=0,
            defaults={
                "question_text": "What does the 'S' in SOLID stand for?",
                "question_type": "multiple_choice",
                "options": [
                    {"id": "a", "text": "Single Responsibility Principle"},
                    {"id": "b", "text": "Simple Responsibility Principle"},
                    {"id": "c", "text": "Structured Response Pattern"},
                    {"id": "d", "text": "Service Registry Protocol"},
                ],
                "correct_answer": "a",
                "explanation": "The Single Responsibility Principle states that a class should have only one reason to change.",
            },
        )
        QuizQuestion.objects.get_or_create(
            element=elem1,
            order=1,
            defaults={
                "question_text": "Which principle states that software entities should be open for extension but closed for modification?",
                "question_type": "multiple_choice",
                "options": [
                    {"id": "a", "text": "Single Responsibility"},
                    {"id": "b", "text": "Open/Closed Principle"},
                    {"id": "c", "text": "Liskov Substitution"},
                    {"id": "d", "text": "Dependency Inversion"},
                ],
                "correct_answer": "b",
                "explanation": "The Open/Closed Principle (OCP) allows extending behavior without modifying existing code.",
            },
        )

        # Code challenge on DI
        elem2, _ = InteractiveElement.objects.get_or_create(
            lesson=l4,
            trigger_timestamp_seconds=600,
            defaults={
                "element_type": "code_challenge",
                "title": "Implement a Service Container",
                "description": "Build a simple dependency injection container.",
                "is_required": False,
                "points": 50,
            },
        )
        CodeChallenge.objects.get_or_create(
            element=elem2,
            defaults={
                "language": "javascript",
                "instructions": "Create a ServiceContainer class with register(name, factory) and resolve(name) methods.",
                "starter_code": "class ServiceContainer {\n  constructor() {\n    // your code here\n  }\n\n  register(name, factory) {\n    // register a service factory\n  }\n\n  resolve(name) {\n    // resolve and return the service\n  }\n}",
                "solution_code": "class ServiceContainer {\n  constructor() {\n    this.services = new Map();\n  }\n\n  register(name, factory) {\n    this.services.set(name, factory);\n  }\n\n  resolve(name) {\n    const factory = this.services.get(name);\n    if (!factory) throw new Error(`Service ${name} not found`);\n    return factory(this);\n  }\n}",
                "test_cases": [
                    {"input": "register + resolve", "expected_output": "service instance", "is_hidden": False},
                    {"input": "resolve unknown", "expected_output": "throws error", "is_hidden": False},
                    {"input": "nested resolve", "expected_output": "dependency chain works", "is_hidden": True},
                ],
                "hints": [
                    "Use a Map to store service factories",
                    "A factory is a function that returns a service instance",
                    "Pass 'this' (the container) to factories so they can resolve dependencies",
                ],
                "time_limit_seconds": 600,
            },
        )

        # Pause question
        elem3, _ = InteractiveElement.objects.get_or_create(
            lesson=l5,
            trigger_timestamp_seconds=300,
            defaults={
                "element_type": "pause_question",
                "title": "Reflect: Monolith vs Microservices",
                "description": "Think about your current project.",
                "is_required": False,
                "points": 10,
            },
        )
        PauseQuestion.objects.get_or_create(
            element=elem3,
            defaults={
                "question_text": "Think about a project you've worked on. Would it have benefited from a microservice architecture? Why or why not?",
                "suggested_answer": "Consider factors like: team size (>5 devs may benefit), deployment frequency (independent deploys), scaling needs (different components scale differently), and complexity trade-offs (distributed systems are inherently harder to debug).",
                "discussion_prompt": "Share your thoughts in the discussion below!",
            },
        )

        # ── Course 2: Python for Data Science ──────────────────────────
        course2, _ = Course.objects.get_or_create(
            slug="python-predictive-analytics",
            defaults={
                "title": "Python for Predictive Analytics",
                "description": "Go from data analyst to data scientist. Master pandas, scikit-learn, and modern ML workflows through hands-on projects with real-world datasets. Build and deploy production ML models.",
                "short_description": "Master Python data science with hands-on ML projects and real datasets.",
                "instructor": self.instructor1,
                "category": self.categories["data-science"],
                "difficulty": "intermediate",
                "price": 89.00,
                "is_free": False,
                "status": "published",
                "is_featured": True,
                "requirements": [
                    "Basic Python knowledge",
                    "Understanding of statistics fundamentals",
                    "Familiarity with Jupyter notebooks",
                ],
                "what_youll_learn": [
                    "Data manipulation with pandas and NumPy",
                    "Machine learning with scikit-learn",
                    "Feature engineering and selection",
                    "Model evaluation and validation",
                    "Deploy ML models to production",
                ],
                "tags": ["python", "data-science", "machine-learning", "pandas", "scikit-learn"],
                "avg_rating": 4.85,
                "total_reviews": 528,
                "total_students": 4210,
            },
        )

        ds_s1, _ = Section.objects.get_or_create(
            course=course2, order=0, defaults={"title": "Getting Started with Data Science"}
        )
        ds_l1, _ = Lesson.objects.get_or_create(
            slug="data-science-landscape",
            defaults={
                "section": ds_s1,
                "title": "The Data Science Landscape in 2026",
                "description": "Overview of the data science field, career paths, and tools we'll use.",
                "video_duration_seconds": 600,
                "order": 0,
                "is_free_preview": True,
            },
        )

        # ── Course 3: Free Intro Course ────────────────────────────────
        course3, _ = Course.objects.get_or_create(
            slug="web-development-fundamentals",
            defaults={
                "title": "Web Development Fundamentals",
                "description": "Start your journey into web development. Learn HTML, CSS, and JavaScript from scratch with interactive exercises and real projects.",
                "short_description": "Learn HTML, CSS, and JavaScript from absolute zero.",
                "instructor": self.instructor2,
                "category": self.categories["web-development"],
                "difficulty": "beginner",
                "price": 0,
                "is_free": True,
                "status": "published",
                "is_featured": False,
                "requirements": ["No prior experience needed", "A computer with internet access"],
                "what_youll_learn": [
                    "HTML document structure",
                    "CSS styling and layouts",
                    "JavaScript basics",
                    "Build your first website",
                ],
                "tags": ["html", "css", "javascript", "beginner", "web"],
                "avg_rating": 4.60,
                "total_reviews": 1205,
                "total_students": 12400,
            },
        )

        # Enroll sample students
        Enrollment.objects.get_or_create(user=self.student1, course=course1, defaults={"payment_type": "subscription"})
        Enrollment.objects.get_or_create(user=self.student1, course=course3, defaults={"payment_type": "free"})
        Enrollment.objects.get_or_create(user=self.student2, course=course2, defaults={"payment_type": "subscription"})

        # Add reviews
        Review.objects.get_or_create(
            user=self.student1,
            course=course1,
            defaults={
                "rating": 5,
                "title": "Exactly what I needed for my career switch",
                "content": "The interactive challenges are a game-changer. I actually built things while learning instead of just watching.",
                "is_verified": True,
            },
        )

        self.stdout.write(f"  Created {Course.objects.count()} courses, {Lesson.objects.count()} lessons, {InteractiveElement.objects.count()} interactive elements")
