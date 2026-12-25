from django.apps import AppConfig


class ApiConfig(AppConfig):

    default_auto_field = "django.db.models.BigAutoField"

    name = "api"

    def ready(self):
        """
        Register application signals when Django starts.
        """

        from . import signals