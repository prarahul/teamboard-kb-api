from django.core.management.base import BaseCommand
from django.db import transaction

from api.models import KBEntry


class Command(BaseCommand):

    help = "Seed the TeamBoard knowledge base with technical Q&A entries."

    @transaction.atomic
    def handle(self, *args, **options):

        knowledge_entries = [

            # ==================================================
            # API CATEGORY
            # ==================================================

            {
                "question": "What is a REST API?",
                "answer": (
                    "REST stands for Representational State Transfer. "
                    "A REST API allows applications to communicate "
                    "through HTTP methods such as GET, POST, PUT, "
                    "PATCH and DELETE."
                ),
                "category": KBEntry.Category.API,
            },

            {
                "question": "What is JWT authentication?",
                "answer": (
                    "JWT stands for JSON Web Token. A signed JWT "
                    "allows a server to verify claims about a user. "
                    "Clients commonly send the token using the "
                    "Authorization Bearer header."
                ),
                "category": KBEntry.Category.API,
            },

            {
                "question": "What are HTTP status codes?",
                "answer": (
                    "HTTP status codes describe the outcome of an "
                    "API request. Common examples include 200 OK, "
                    "201 Created, 400 Bad Request, 401 Unauthorized, "
                    "403 Forbidden and 404 Not Found."
                ),
                "category": KBEntry.Category.API,
            },

            # ==================================================
            # DATABASE CATEGORY
            # ==================================================

            {
                "question": "What is select_related in Django ORM?",
                "answer": (
                    "Django select_related performs a SQL JOIN to "
                    "retrieve related objects in a single database "
                    "query. It is useful for ForeignKey and "
                    "OneToOneField relationships. To understand how "
                    "to use select_related, consider "
                    "Order.objects.select_related('customer')."
                ),
                "category": KBEntry.Category.DATABASE,
            },

            {
                "question": (
                    "What is the difference between select_related "
                    "and prefetch_related?"
                ),
                "answer": (
                    "Understanding how to use select_related helps "
                    "optimize Django database queries. select_related "
                    "uses SQL JOIN operations, while prefetch_related "
                    "executes separate queries and combines related "
                    "objects in Python. It supports many-to-many "
                    "and reverse foreign key relationships."
                ),
                "category": KBEntry.Category.DATABASE,
            },

            {
                "question": "How does transaction.atomic() work in Django?",
                "answer": (
                    "Django transaction.atomic() groups database "
                    "operations into an atomic transaction. If an "
                    "exception escapes the block, changes within "
                    "that block are rolled back. This helps maintain "
                    "database consistency and integrity."
                ),
                "category": KBEntry.Category.DATABASE,
            },

            # ==================================================
            # CLOUD CATEGORY
            # ==================================================

            {
                "question": "What is Docker?",
                "answer": (
                    "Docker is a containerization platform that "
                    "packages applications and their dependencies "
                    "into containers. Docker Compose can manage "
                    "multiple services such as Django, PostgreSQL "
                    "and Redis."
                ),
                "category": KBEntry.Category.CLOUD,
            },

            {
                "question": "What is AWS EC2?",
                "answer": (
                    "Amazon Elastic Compute Cloud provides virtual "
                    "servers in the AWS cloud. Developers can deploy "
                    "backend applications, REST APIs and Docker "
                    "containers on EC2 instances."
                ),
                "category": KBEntry.Category.CLOUD,
            },

            {
                "question": "What is load balancing?",
                "answer": (
                    "Load balancing distributes incoming network "
                    "traffic across multiple servers. It helps "
                    "improve application availability, scalability "
                    "and performance in cloud environments."
                ),
                "category": KBEntry.Category.CLOUD,
            },

            # ==================================================
            # FRAMEWORK CATEGORY
            # ==================================================

            {
                "question": "What is Django ORM?",
                "answer": (
                    "Django ORM stands for Object Relational Mapping. "
                    "It allows developers to interact with relational "
                    "databases using Python models and querysets "
                    "instead of writing raw SQL for every operation."
                ),
                "category": KBEntry.Category.FRAMEWORK,
            },

            {
                "question": "When should I use Q objects in Django?",
                "answer": (
                    "Django Q objects allow developers to construct "
                    "complex database queries using OR, AND and NOT "
                    "conditions. They are useful when implementing "
                    "keyword search across multiple model fields "
                    "using icontains."
                ),
                "category": KBEntry.Category.FRAMEWORK,
            },

            {
                "question": "What are Django signals?",
                "answer": (
                    "Django signals allow applications to respond "
                    "automatically to events. The pre_save signal "
                    "runs before saving a model, while post_save "
                    "runs after saving. Signals can automatically "
                    "create related company profiles."
                ),
                "category": KBEntry.Category.FRAMEWORK,
            },

            # ==================================================
            # GENERAL CATEGORY
            # ==================================================

            {
                "question": (
                    "What is the difference between authentication "
                    "and authorization?"
                ),
                "answer": (
                    "Authentication verifies the identity of a user, "
                    "while authorization determines what resources "
                    "the authenticated user can access. JWT "
                    "authentication and role-based permissions "
                    "are commonly used in backend applications."
                ),
                "category": KBEntry.Category.GENERAL,
            },

            {
                "question": "What is caching in backend development?",
                "answer": (
                    "Caching stores frequently accessed data in a "
                    "faster storage layer to reduce repeated database "
                    "queries and improve API response time. Redis "
                    "is commonly used as a caching solution."
                ),
                "category": KBEntry.Category.GENERAL,
            },

            {
                "question": "What is idempotency in REST APIs?",
                "answer": (
                    "Idempotency means repeating an operation has "
                    "the same intended effect as performing it once. "
                    "Idempotency keys help prevent duplicate records "
                    "when clients retry API requests."
                ),
                "category": KBEntry.Category.GENERAL,
            },
        ]

        # ======================================================
        # INSERT OR UPDATE KNOWLEDGE BASE ENTRIES
        # ======================================================

        created_count = 0
        updated_count = 0

        for entry in knowledge_entries:

            _, created = KBEntry.objects.update_or_create(
                question=entry["question"],
                defaults={
                    "answer": entry["answer"],
                    "category": entry["category"],
                },
            )

            if created:
                created_count += 1
            else:
                updated_count += 1

        # ======================================================
        # DISPLAY RESULTS
        # ======================================================

        self.stdout.write(
            self.style.SUCCESS(
                "Knowledge base seeded successfully!"
            )
        )

        self.stdout.write(
            f"Created entries: {created_count}"
        )

        self.stdout.write(
            f"Updated entries: {updated_count}"
        )

        self.stdout.write(
            f"Total KB entries: {KBEntry.objects.count()}"
        )