from django.contrib.auth.models import User
from django.test import Client, TestCase
from django.urls import reverse

from core.csrf import MENSAJE


class FormularioVencidoTests(TestCase):
    """Un formulario con token CSRF vencido (otra pestaña inició sesión) no
    muestra «Prohibido (403)»: vuelve a la página con un aviso y no se procesa."""

    def setUp(self):
        self.client = Client(enforce_csrf_checks=True)
        User.objects.create_user("duena_csrf", "duena@example.com", "Segura123!")

    def test_login_vencido_vuelve_al_login_con_aviso(self):
        resp = self.client.post(reverse("login"), {"username": "duena_csrf", "password": "Segura123!"})
        self.assertRedirects(resp, reverse("login"), fetch_redirect_response=False)
        self.assertNotIn("_auth_user_id", self.client.session)  # no inició sesión

        pagina = self.client.get(reverse("login"))
        self.assertContains(pagina, "iniciaste sesión en otra pestaña")

    def test_llamada_json_recibe_json(self):
        resp = self.client.post(
            reverse("login"), data="{}", content_type="application/json",
        )
        self.assertEqual(resp.status_code, 403)
        self.assertEqual(resp.json()["error"], MENSAJE)

    def test_con_token_valido_el_login_funciona(self):
        self.client.get(reverse("login"))
        token = self.client.cookies["csrftoken"].value
        resp = self.client.post(reverse("login"), {
            "username": "duena_csrf", "password": "Segura123!", "csrfmiddlewaretoken": token,
        })
        self.assertIn("_auth_user_id", self.client.session)
        self.assertEqual(resp.status_code, 302)
