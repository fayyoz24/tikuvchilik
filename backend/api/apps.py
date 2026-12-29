from django.apps import AppConfig


class ApiConfig(AppConfig):
    def ready(self):
        from django.contrib.auth.models import User
        User.REQUIRED_FIELDS = []  # createsuperuser faqat login va parol so\'raydi

    default_auto_field = "django.db.models.BigAutoField"
    name = "api"
    verbose_name = "Dilsewer.uz"
