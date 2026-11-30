from datetime import date

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import AttachmentApplication, HostOrganization


class PlacementTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.student = get_user_model().objects.create_user(
            username="student", password="test-password-123"
        )
        cls.other_student = get_user_model().objects.create_user(username="other")
        cls.admin = get_user_model().objects.create_superuser(
            username="admin", password="test-password-123", email="admin@example.com"
        )
        cls.organization = HostOrganization.objects.create(
            name="Example Host", location="Nairobi", contact="0123456789",
            email="host@example.com", industry="Technology",
        )

    def application_data(self):
        return {
            "student_name": "Test Student", "reg_no": "REG001",
            "course": "Computer Science", "start_date": "2027-01-15",
        }

    def create_application(self, student):
        return AttachmentApplication.objects.create(
            student=student, host_organization=self.organization,
            **{**self.application_data(), "start_date": date(2027, 1, 15)},
        )

    def test_home_redirects_to_organizations(self):
        self.assertRedirects(self.client.get("/"), reverse("placements:organization_list"))

    def test_organization_list_renders(self):
        response = self.client.get(reverse("placements:organization_list"))
        self.assertContains(response, self.organization.name)
        self.assertTemplateUsed(response, "placements/organization_list.html")

    def test_empty_organization_list(self):
        HostOrganization.objects.all().delete()
        self.assertContains(
            self.client.get(reverse("placements:organization_list")),
            "No host organizations are available.",
        )

    def test_application_pages_require_login(self):
        for url in [reverse("placements:apply", args=[self.organization.pk]),
                    reverse("placements:my_applications")]:
            with self.subTest(url=url):
                self.assertRedirects(self.client.get(url), f"{reverse('login')}?next={url}")

    def test_login_and_logout(self):
        self.assertContains(self.client.get(reverse("login")), "Log in")
        response = self.client.post(reverse("login"), {
            "username": "student", "password": "test-password-123",
        })
        self.assertRedirects(response, reverse("placements:organization_list"))
        self.assertRedirects(
            self.client.post(reverse("logout")), reverse("placements:organization_list")
        )
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_login_preserves_application_destination(self):
        destination = reverse("placements:apply", args=[self.organization.pk])
        response = self.client.post(reverse("login"), {
            "username": "student", "password": "test-password-123", "next": destination,
        })
        self.assertRedirects(response, destination)
        self.assertContains(self.client.get(destination), 'type="date"')

    def test_submit_application_uses_authenticated_student_and_url_host(self):
        self.client.force_login(self.student)
        response = self.client.post(
            reverse("placements:apply", args=[self.organization.pk]),
            {**self.application_data(), "student": self.other_student.pk,
             "status": AttachmentApplication.Status.APPROVED},
            follow=True,
        )
        self.assertRedirects(response, reverse("placements:my_applications"))
        self.assertContains(response, "Your application was submitted successfully.")
        application = AttachmentApplication.objects.get()
        self.assertEqual(application.student, self.student)
        self.assertEqual(application.host_organization, self.organization)
        self.assertEqual(application.status, AttachmentApplication.Status.PENDING)

    def test_invalid_application_is_not_saved(self):
        self.client.force_login(self.student)
        response = self.client.post(
            reverse("placements:apply", args=[self.organization.pk]),
            {**self.application_data(), "start_date": "invalid"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("start_date", response.context["form"].errors)
        self.assertFalse(AttachmentApplication.objects.exists())

    def test_unknown_host_returns_404(self):
        self.client.force_login(self.student)
        response = self.client.get(reverse("placements:apply", args=[999]))
        self.assertEqual(response.status_code, 404)

    def test_students_only_see_their_own_applications(self):
        own = self.create_application(self.student)
        self.create_application(self.other_student)
        self.client.force_login(self.student)
        response = self.client.get(reverse("placements:my_applications"))
        self.assertEqual(list(response.context["applications"]), [own])

    def test_empty_applications(self):
        self.client.force_login(self.student)
        self.assertContains(
            self.client.get(reverse("placements:my_applications")),
            "You have no applications yet.",
        )

    def test_admin_can_search_applications_by_host(self):
        self.create_application(self.student)
        self.client.force_login(self.admin)
        response = self.client.get(
            reverse("admin:placements_attachmentapplication_changelist"),
            {"q": self.organization.name},
        )
        self.assertContains(response, "REG001")


class RegistrationTests(TestCase):
    def registration_data(self, **overrides):
        return {
            "first_name": "Amina", "last_name": "Otieno", "username": "amina",
            "email": "amina@example.com", "password1": "River!Campus2027",
            "password2": "River!Campus2027", **overrides,
        }

    def test_registration_page_links_to_login(self):
        response = self.client.get(reverse("register"))
        self.assertContains(response, "Create your account")
        self.assertContains(response, reverse("login"))
        self.assertContains(response, "placements/styles.css")

    def test_registration_creates_student_and_logs_them_in(self):
        response = self.client.post(reverse("register"), self.registration_data())
        self.assertRedirects(response, reverse("placements:organization_list"))
        user = get_user_model().objects.get(username="amina")
        self.assertEqual(user.email, "amina@example.com")
        self.assertEqual(user.first_name, "Amina")
        self.assertTrue(user.check_password("River!Campus2027"))
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)
        self.assertEqual(int(self.client.session["_auth_user_id"]), user.pk)

    def test_registration_validates_password_and_email(self):
        for overrides, field in [
            ({"password2": "different"}, "password2"),
            ({"password1": "123", "password2": "123"}, "password2"),
            ({"email": "invalid"}, "email"),
        ]:
            with self.subTest(field=field, overrides=overrides):
                response = self.client.post(
                    reverse("register"), self.registration_data(**overrides)
                )
                self.assertEqual(response.status_code, 200)
                self.assertIn(field, response.context["form"].errors)
                self.assertFalse(get_user_model().objects.exists())

    def test_duplicate_username_is_rejected(self):
        get_user_model().objects.create_user(username="amina")
        response = self.client.post(reverse("register"), self.registration_data())
        self.assertIn("username", response.context["form"].errors)
        self.assertEqual(get_user_model().objects.count(), 1)

    def test_registration_preserves_application_destination(self):
        destination = reverse("placements:my_applications")
        response = self.client.get(reverse("register"), {"next": destination})
        self.assertContains(response, f'value="{destination}"')
        response = self.client.post(
            reverse("register"), self.registration_data(next=destination)
        )
        self.assertRedirects(response, destination)

    def test_registration_rejects_external_redirect(self):
        response = self.client.post(
            reverse("register"), self.registration_data(next="https://example.com/")
        )
        self.assertRedirects(response, reverse("placements:organization_list"))

    def test_signed_in_user_is_redirected_from_registration(self):
        user = get_user_model().objects.create_user(username="student")
        self.client.force_login(user)
        self.assertRedirects(
            self.client.get(reverse("register")), reverse("placements:organization_list")
        )
