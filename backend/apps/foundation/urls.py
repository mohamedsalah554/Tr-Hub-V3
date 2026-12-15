from django.urls import path

from .views import system_status

app_name = "foundation"

urlpatterns = [path("status/", system_status, name="status")]
