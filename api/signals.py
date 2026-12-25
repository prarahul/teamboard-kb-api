import secrets

from django.contrib.auth.models import User
from django.db.models.signals import pre_save, post_save
from django.dispatch import receiver

from .models import Company


# ============================================================
# DETECT FIRST USER CREATION
# ============================================================

@receiver(pre_save, sender=User)
def detect_new_user(sender, instance, **kwargs):
    """
    Capture whether the User is being created
    for the first time.
    """

    instance._is_new_user = instance._state.adding


# ============================================================
# AUTOMATIC COMPANY PROFILE CREATION
# ============================================================

@receiver(post_save, sender=User)
def create_company_profile(
    sender,
    instance,
    created,
    raw,
    using,
    **kwargs,
):
    """
    Automatically create a Company profile
    whenever a new User is created.
    """

    is_new_user = getattr(
        instance,
        "_is_new_user",
        False,
    )

    if raw:
        return

    if created and is_new_user:

        Company.objects.using(using).create(
            user=instance,
            company_name=instance.email,
            api_key=secrets.token_urlsafe(32),
        )