import hashlib
import hmac
import time

from django.conf import settings
from django.shortcuts import redirect
from django.urls import reverse

VAULT_SESSION_KEY = "credentials_vault_ok"
VAULT_SESSION_AT = "credentials_vault_at"
VAULT_TTL_SECONDS = 30 * 60


def vault_password_digest(raw):
    return hashlib.sha256((raw or "").encode("utf-8")).hexdigest()


def expected_vault_digest():
    if settings.CREDENTIALS_VAULT_PASSWORD:
        return vault_password_digest(settings.CREDENTIALS_VAULT_PASSWORD)
    return settings.CREDENTIALS_VAULT_PASSWORD_SHA256


def check_vault_password(raw):
    return hmac.compare_digest(vault_password_digest(raw), expected_vault_digest())


def vault_is_unlocked(request):
    if not request.session.get(VAULT_SESSION_KEY):
        return False
    opened = float(request.session.get(VAULT_SESSION_AT) or 0)
    if time.time() - opened > VAULT_TTL_SECONDS:
        lock_vault(request)
        return False
    return True


def unlock_vault(request):
    request.session[VAULT_SESSION_KEY] = True
    request.session[VAULT_SESSION_AT] = time.time()
    request.session.cycle_key()


def lock_vault(request):
    request.session.pop(VAULT_SESSION_KEY, None)
    request.session.pop(VAULT_SESSION_AT, None)


class VaultRequiredMixin:
    def dispatch(self, request, *args, **kwargs):
        if not vault_is_unlocked(request):
            login_url = reverse("core:credential-unlock")
            next_url = request.get_full_path()
            return redirect(f"{login_url}?next={next_url}")
        return super().dispatch(request, *args, **kwargs)
