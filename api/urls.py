from django.urls import path

from .views import (
    RegisterView,
    LoginView,
    KBQueryView,
    UsageSummaryView,
)


urlpatterns = [

    # ========================================================
    # AUTHENTICATION ENDPOINTS
    # ========================================================

    path(
        "auth/register/",
        RegisterView.as_view(),
        name="register",
    ),

    path(
        "auth/login/",
        LoginView.as_view(),
        name="login",
    ),

    # ========================================================
    # KNOWLEDGE BASE ENDPOINT
    # ========================================================

    path(
        "kb/query/",
        KBQueryView.as_view(),
        name="kb-query",
    ),

    # ========================================================
    # ADMIN USAGE SUMMARY ENDPOINT
    # ========================================================

    path(
        "admin/usage-summary/",
        UsageSummaryView.as_view(),
        name="usage-summary",
    ),

]