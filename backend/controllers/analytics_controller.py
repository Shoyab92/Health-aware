"""Analytics dashboard data — open to logged-in users (no PII leaked)."""
from backend.middleware.auth import api_login_required
from backend.services import analytics_service
from backend.utils.responses import ok


@api_login_required
def dashboard():
    return ok(analytics_service.dashboard())
