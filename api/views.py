from typing import cast

from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from django.db import transaction
from django.db.models import Q, Count

from rest_framework import status
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from rest_framework_simplejwt.tokens import AccessToken

from .models import (
    Company,
    KBEntry,
    QueryLog,
)

from .serializers import (
    RegisterSerializer,
    LoginSerializer,
    KBEntrySerializer,
    KBQuerySerializer,
)

from .permissions import IsAdminUser

# ============================================================
# COMPANY REGISTRATION API
# POST /api/auth/register/
# ============================================================

class RegisterView(APIView):

    authentication_classes = []
    permission_classes = []

    def post(self, request: Request) -> Response:

        # Validate registration data
        serializer = RegisterSerializer(
            data=request.data
        )

        serializer.is_valid(
            raise_exception=True
        )

        # Create Django user
        user = cast(User, serializer.save())

        # Retrieve signal-created company
        company = Company.objects.get(
            user=user
        )

        # Generate JWT access token
        access_token = AccessToken.for_user(user)

        return Response(
            {
                "username": user.username,
                "company_name": company.company_name,
                "api_key": company.api_key,
                "access": str(access_token),
            },
            status=status.HTTP_201_CREATED,
        )


# ============================================================
# COMPANY LOGIN API
# POST /api/auth/login/
# ============================================================

class LoginView(APIView):

    authentication_classes = []
    permission_classes = []

    def post(self, request: Request) -> Response:

        # Validate login credentials
        serializer = LoginSerializer(
            data=request.data
        )

        serializer.is_valid(
            raise_exception=True
        )

        validated_data = cast(
            dict[str, str],
            serializer.validated_data,
        )

        username = validated_data["username"]
        password = validated_data["password"]

        # Authenticate using Django authentication system
        user = authenticate(
            username=username,
            password=password,
        )

        # Handle invalid credentials
        if user is None:

            return Response(
                {
                    "detail": "Invalid username or password."
                },
                status=status.HTTP_401_UNAUTHORIZED,
            )

        # Retrieve company profile
        company = Company.objects.get(
            user=user
        )

        # Generate fresh JWT access token
        access_token = AccessToken.for_user(user)

        return Response(
            {
                "access": str(access_token),
                "company_name": company.company_name,
                "api_key": company.api_key,
            },
            status=status.HTTP_200_OK,
        )


# ============================================================
# KNOWLEDGE BASE QUERY API
# POST /api/kb/query/
# ============================================================

class KBQueryView(APIView):

    def post(self, request: Request) -> Response:

        # Validate incoming search request
        serializer = KBQuerySerializer(
            data=request.data
        )

        serializer.is_valid(
            raise_exception=True
        )

        # Retrieve validated search term
        validated_data = cast(
            dict[str, str],
            serializer.validated_data,
        )

        search_term = validated_data["search"]

        # Retrieve company from authenticated user
        company = cast(
            Company,
            request.user.company,
        )

        # Execute search and query logging atomically
        with transaction.atomic():

            # Case-insensitive search across both fields
            entries = KBEntry.objects.filter(
                Q(question__icontains=search_term)
                | Q(answer__icontains=search_term)
            ).order_by("id")

            # Serialize matching knowledge base entries
            results = KBEntrySerializer(
                entries,
                many=True,
            ).data

            # Count matching results
            results_count = len(results)

            # Create query log even when zero results match
            QueryLog.objects.create(
                company=company,
                search_term=search_term,
                results_count=results_count,
            )

        # Return search response
        return Response(
            {
                "search": search_term,
                "count": results_count,
                "results": results,
            },
            status=status.HTTP_200_OK,
        )

# ============================================================
# ADMIN USAGE SUMMARY API
# GET /api/admin/usage-summary/
# ============================================================

class UsageSummaryView(APIView):

    permission_classes = [IsAdminUser]

    def get(self, request: Request) -> Response:

        # Total number of queries across all companies
        total_queries = QueryLog.objects.aggregate(
            total=Count("id")
        )["total"]

        # Number of distinct companies that queried the KB
        active_companies = (
            QueryLog.objects
            .values("company")
            .distinct()
            .count()
        )

        # Top 5 most frequently searched terms
        top_search_terms = (
            QueryLog.objects
            .values("search_term")
            .annotate(count=Count("id"))
            .order_by("-count", "search_term")[:5]
        )

        # Return platform-wide usage statistics
        return Response(
            {
                "total_queries": total_queries,
                "active_companies": active_companies,
                "top_search_terms": list(top_search_terms),
            },
            status=status.HTTP_200_OK,
        )