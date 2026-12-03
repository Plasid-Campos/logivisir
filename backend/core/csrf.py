"""
Pagina amable cuando falla la verificacion CSRF.

El caso tipico: el usuario tiene varias pestanas de LogiVisir abiertas, inicia
sesion en una y luego envia un formulario que estaba abierto en otra. Al
iniciar sesion Django cambia el token, asi que el formulario viejo llega con
uno vencido y Django responde «Prohibido (403)». En vez de esa pagina en
blanco, se vuelve a abrir la misma pagina (ya con un token nuevo) con un aviso.
La proteccion sigue igual: el formulario vencido NO se procesa.
"""
from django.contrib import messages
from django.http import JsonResponse
from django.shortcuts import redirect
from django.utils.http import url_has_allowed_host_and_scheme

MENSAJE = (
    "La página llevaba un rato abierta o iniciaste sesión en otra pestaña, "
    "así que por seguridad no se guardó. Vuelve a intentarlo."
)


def csrf_falla(request, reason=""):
    # Las llamadas desde JavaScript esperan JSON, no una redireccion.
    if request.content_type == "application/json" or "application/json" in request.headers.get("Accept", ""):
        return JsonResponse({"error": MENSAJE}, status=403)

    destino = request.path
    if not url_has_allowed_host_and_scheme(destino, allowed_hosts={request.get_host()}):
        destino = "/login/"
    messages.warning(request, MENSAJE)
    return redirect(destino)
