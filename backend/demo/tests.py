from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.core.management import CommandError, call_command
from django.test import TestCase, override_settings
from rest_framework.test import APIClient

from shifts.models import Shift


@override_settings(DEMO_MODE=True, SECURE_SSL_REDIRECT=False)
class DemoModeTests(TestCase):
    def setUp(self):
        cache.clear()
        call_command("seed_demo", verbosity=0)
        self.client = APIClient()

    def login(self, role):
        token = self.client.post("/api/demo/login/", {"role": role}, format="json").json()["access"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")

    def test_admin_can_read_but_not_change(self):
        self.login("admin")
        for path in ("shifts", "users/admin/users", "inquiries/admin", "leaves/admin", "swaps/admin",
                     "coverup/admin", "attendance/all", "payroll/employees", "roles"):
            response = self.client.get(f"/api/{path}/")
            self.assertEqual(response.status_code, 200, path)
            self.assertTrue(response.json(), path)
        shift = Shift.objects.first()
        for method in ("delete", "patch", "put", "post"):
            response = getattr(self.client, method)(f"/api/shifts/{shift.pk}/", {}, format="json")
            self.assertEqual(response.status_code, 403, method)
        self.assertTrue(Shift.objects.filter(pk=shift.pk).exists())

    def test_employee_cannot_read_admin_data(self):
        self.login("employee")
        for path in ("users/admin/users", "payroll/employees", "shifts", "attendance/all"):
            self.assertEqual(self.client.get(f"/api/{path}/").status_code, 403, path)
        self.assertEqual(self.client.get("/api/shifts/available-for-swap/").status_code, 200)

    def test_email_registration_and_admin_login_are_blocked(self):
        for path in ("/api/email-verification/send-admin-otp/", "/api/auth/auth/register/", "/admin/login/"):
            self.assertEqual(self.client.post(path, {"email": "a@example.com"}).status_code, 403, path)

    def test_demo_login_rejects_unknown_role(self):
        self.assertEqual(self.client.post("/api/demo/login/", {"role": "root"}, format="json").status_code, 400)

    def test_seed_can_run_again_and_refuses_real_data(self):
        call_command("seed_demo", verbosity=0)
        get_user_model().objects.create_user("person@company.test", "x", id_code="R1")
        with self.assertRaises(CommandError):
            call_command("seed_demo", verbosity=0)


class NormalModeTests(TestCase):
    @override_settings(DEMO_MODE=False, SECURE_SSL_REDIRECT=False)
    def test_demo_features_are_off(self):
        self.assertEqual(self.client.post("/api/demo/login/", {"role": "admin"}).status_code, 404)
        with self.assertRaises(CommandError):
            call_command("seed_demo", verbosity=0)
