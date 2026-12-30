from app.domain.caller import Caller


def get_caller() -> Caller:
    """Resolves who is calling. Until Sign In exists no credential is accepted, so every
    caller is anonymous and every Administrator route refuses them. Tests stand in a
    caller by overriding this dependency."""
    return Caller()
