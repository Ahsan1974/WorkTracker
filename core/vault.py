import hashlib
import hmac
import time

from django.conf import settings
from django.shortcuts import redirect
from django.urls import reverse
from django.utils.deprecation import MiddlewareMixin

VAULT_SESSION_KEY = "credentials_vault_ok"
VAULT_SESSION_AT = "credentials_vault_at"


def vault_password_digest(raw):
    return hashlib.sha256((raw or "").encode("utf-8")).hexdigest()


def expected_vault_digest():
    if settings.CREDENTIALS_VAULT_PASSWORD:
        return vault_password_digest(settings.CREDENTIALS_VAULT_PASSWORD)
    return settings.CREDENTIALS_VAULT_PASSWORD_SHA256


def check_vault_password(raw):
    return hmac.compare_digest(vault_password_digest(raw), expected_vault_digest())


def vault_is_unlocked(request):
    return bool(request.session.get(VAULT_SESSION_KEY))


def unlock_vault(request):
    request.session[VAULT_SESSION_KEY] = True
    request.session[VAULT_SESSION_AT] = time.time()
    request.session.cycle_key()


def lock_vault(request):
    if not hasattr(request, "session"):
        return
    request.session.pop(VAULT_SESSION_KEY, None)
    request.session.pop(VAULT_SESSION_AT, None)


class VaultRequiredMixin:
    def dispatch(self, request, *args, **kwargs):
        if not vault_is_unlocked(request):
            login_url = reverse("core:credential-unlock")
            next_url = request.get_full_path()
            return redirect(f"{login_url}?next={next_url}")
        return super().dispatch(request, *args, **kwargs)


class CredentialsVaultMiddleware(MiddlewareMixin):
    """Lock the vault when you navigate away from Login Credentials."""

    def process_response(self, request, response):
        path = getattr(request, "path", "") or ""
        if path.startswith("/credentials"):
            return response
        if path.startswith("/static") or path.startswith("/media"):
            return response
        if path.endswith(".json"):
            return response
        dest = request.headers.get("Sec-Fetch-Dest") or "document"
        if dest != "document":
            return response
        lock_vault(request)
        return response
