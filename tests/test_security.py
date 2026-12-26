import pytest

from security import SlidingWindowRateLimiter, parse_notice_tokens, validate_bearer_token


def test_parse_tokens_accepts_only_student_and_faculty_roles():
    tokens = parse_notice_tokens("student-token:student,faculty-token:faculty,bad-token:admin,broken")
    assert tokens == {"student-token": "student", "faculty-token": "faculty"}


def test_bearer_validation_returns_role_and_opaque_principal():
    role, principal = validate_bearer_token("Bearer student-token", {"student-token": "student"})
    assert role == "student"
    assert principal != "student-token"
    assert len(principal) == 16
    # HTTP auth scheme names are case-insensitive.
    assert validate_bearer_token("bearer student-token", {"student-token": "student"})[0] == "student"


def test_bearer_validation_rejects_unsupported_roles_even_in_supplied_mapping():
    with pytest.raises(PermissionError):
        validate_bearer_token("Bearer admin-token", {"admin-token": "admin"})


@pytest.mark.parametrize("header", [None, "", "Basic abc", "Bearer ", "Bearer invalid"])
def test_invalid_bearer_tokens_are_rejected(header):
    with pytest.raises(PermissionError):
        validate_bearer_token(header, {"good": "student"})


def test_rate_limiter_enforces_sliding_window_and_per_principal_isolation():
    limiter = SlidingWindowRateLimiter(limit=2, window_seconds=60)
    limiter.check("principal-a", now=0)
    limiter.check("principal-a", now=10)
    with pytest.raises(PermissionError):
        limiter.check("principal-a", now=20)
    # Another principal has an independent quota.
    limiter.check("principal-b", now=20)
    # The oldest call expires after the minute boundary.
    limiter.check("principal-a", now=61)
