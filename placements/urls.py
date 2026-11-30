from django.urls import path

from . import views

app_name = "placements"

urlpatterns = [
    path("", views.organization_list, name="organization_list"),
    path("apply/<int:organization_id>/", views.apply, name="apply"),
    path("my-applications/", views.my_applications, name="my_applications"),
]