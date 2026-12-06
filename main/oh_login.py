"""
Open Humans login views. The login keeps a random OAuth state in the session
and the callback refuses any other, so a callback link cannot sign a browser
into an account it did not log in to. The callback then hands over to the
openhumans package's own complete view.
"""

import secrets
from urllib.parse import urlencode

from django.contrib import messages
from django.shortcuts import redirect
from openhumans import views as openhumans_views
from openhumans.models import OpenHumansMember

SESSION_KEY = 'openhumans_oauth2_state'


def login(request):
    state = secrets.token_urlsafe(32)
    request.session[SESSION_KEY] = state
    return redirect(OpenHumansMember.get_auth_url() + '&' + urlencode({'state': state}))


def complete(request):
    expected = request.session.pop(SESSION_KEY, None)
    state = request.GET.get('state') or ''
    if not expected or not secrets.compare_digest(state, expected):
        messages.warning(request, 'Logging in did not finish. Please log in again.')
        return redirect('/')
    return openhumans_views.complete(request)
