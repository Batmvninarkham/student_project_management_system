from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods
from django.utils.http import url_has_allowed_host_and_scheme

from .forms import AttachmentApplicationForm, RegistrationForm
from .models import AttachmentApplication, HostOrganization


@require_http_methods(["GET", "POST"])
def register(request):
    if request.user.is_authenticated:
        return redirect("placements:organization_list")
    next_url = request.POST.get("next", request.GET.get("next", ""))
    if not url_has_allowed_host_and_scheme(
        next_url, allowed_hosts={request.get_host()}, require_https=request.is_secure()
    ):
        next_url = ""
    form = RegistrationForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, "Your account is ready. Welcome to Student Placements!")
        return redirect(next_url or "placements:organization_list")
    return render(request, "registration/register.html", {"form": form, "next": next_url})

def organization_list(request):
    organizations = HostOrganization.objects.order_by("name")
    return render(
        request,
        "placements/organization_list.html",
        {"organizations": organizations},
    )

@login_required
@require_http_methods(["GET", "POST"])
def apply(request, organization_id):
    organization = get_object_or_404(HostOrganization, pk=organization_id)

    if request.method == "POST":
        form = AttachmentApplicationForm(request.POST)
        if form.is_valid():
            application = form.save(commit=False)
            application.student = request.user
            application.host_organization = organization
            application.save()

            messages.success(request, "Your application was submitted successfully.")
            return redirect("placements:my_applications")
    else:
        form = AttachmentApplicationForm()

    return render(
        request,
        "placements/application_form.html",
        {"form": form, "organization": organization},
    )


@login_required
def my_applications(request):
    applications = (
        AttachmentApplication.objects
        .filter(student=request.user)
        .select_related("host_organization")
        .order_by("-pk")
    )
    return render(
        request,
        "placements/my_applications.html",
        {"applications": applications},
    )
