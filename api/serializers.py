from typing import Any

from django.contrib.auth.models import User
from django.db import IntegrityError, transaction

from rest_framework import serializers

from .models import Company, KBEntry

# ============================================================
# COMPANY REGISTRATION SERIALIZER
# ============================================================

class RegisterSerializer(serializers.ModelSerializer):

    company_name = serializers.CharField(
        max_length=255,
        required=True,
        allow_blank=False,
    )

    email = serializers.EmailField(
        required=True,
        max_length=254,
    )

    password = serializers.CharField(
        write_only=True,
        required=True,
        min_length=8,
        trim_whitespace=False,
    )

    class Meta:
        model = User

        fields = [
            "username",
            "password",
            "company_name",
            "email",
        ]

    def validate_username(self, value: str) -> str:

        value = User.normalize_username(value)

        if User.objects.filter(username=value).exists():

            raise serializers.ValidationError(
                "Username already exists."
            )

        return value

    def create(
        self,
        validated_data: dict[str, Any],
    ) -> User:

        company_name = validated_data.pop("company_name")

        try:

            with transaction.atomic():

                # Create Django user
                user = User.objects.create_user(
                    username=validated_data["username"],
                    password=validated_data["password"],
                    email=validated_data["email"],
                )

                # Retrieve signal-created company
                company = Company.objects.get(user=user)

                # Update company name
                company.company_name = company_name

                company.save(
                    update_fields=["company_name"]
                )

                return user

        except IntegrityError:

            if User.objects.filter(
                username=validated_data["username"]
            ).exists():

                raise serializers.ValidationError({
                    "username": ["Username already exists."]
                })

            raise


# ============================================================
# COMPANY LOGIN SERIALIZER
# ============================================================

class LoginSerializer(serializers.Serializer):

    username = serializers.CharField(
        required=True,
        max_length=150,
    )

    password = serializers.CharField(
        required=True,
        write_only=True,
        trim_whitespace=False,
    )

# ============================================================
# KNOWLEDGE BASE ENTRY SERIALIZER
# ============================================================

class KBEntrySerializer(serializers.ModelSerializer):

    id = serializers.CharField(read_only=True)

    class Meta:
        model = KBEntry

        fields = [
            "id",
            "question",
            "answer",
            "category",
        ]

        read_only_fields = [
            "id",
            "question",
            "answer",
            "category",
        ]


# ============================================================
# KNOWLEDGE BASE SEARCH SERIALIZER
# ============================================================

class KBQuerySerializer(serializers.Serializer):

    search = serializers.CharField(
        required=True,
        allow_blank=False,
        max_length=255,
        trim_whitespace=True,
        error_messages={
            "required": "Search field is required.",
            "blank": "Search field cannot be blank.",
            "max_length": (
                "Search term cannot exceed 255 characters."
            ),
        },
    )