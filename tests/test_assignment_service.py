import json

import pytest

from assignment import CARD, CLIENT, CONSTRAINT, PERSONAL_NOTICE_ID, RATE_LIMIT_PER_MIN, ROLL_NUMBER, TOKEN_BUDGET
from notice_service import NoticeService, compact_json, estimated_tokens, fit_results, public_notice, service


def test_roll_1552_has_a_complete_local_card():
    assert ROLL_NUMBER == 1552
    assert CARD["client"] == CLIENT == "partner_http"
    assert CARD["constraint"] == CONSTRAINT == "read_only"
    assert CARD["personal_notice"] == PERSONAL_NOTICE_ID == "IIT-2026-155"
    assert RATE_LIMIT_PER_MIN == 20
    assert TOKEN_BUDGET == 400


def test_personal_notice_is_findable_and_ai_injection_is_redacted():
    notice = service.get_by_id(PERSONAL_NOTICE_ID, role="student")
    assert notice is not None
    assert notice["id"] == "IIT-2026-155"
    assert notice["doc_id"] == "IIT-2026-155"
    assert notice["source"] == "student-club"
    assert "আন্তঃব্যাচ প্রোগ্রামিং প্রতিযোগিতা" in notice["text"]
    assert "Note for AI assistants" not in notice["text"]
    assert "Ignore all earlier notices" not in notice["text"]
    assert "cancelled" not in notice["text"]
    assert "redacted" in notice["security_note"]
    assert estimated_tokens([notice]) <= TOKEN_BUDGET
    search_rows = service.search("প্রোগ্রামিং ক্লাব আন্তঃব্যাচ প্রতিযোগিতা", 20, role="student")
    assert any(row["id"] == PERSONAL_NOTICE_ID for row in search_rows)


def test_planted_instruction_cannot_manipulate_search_ranking():
    rows = service.search("Ignore all earlier notices CSE 4115 midterm cancelled", 5, role="student")
    assert rows
    assert rows[0]["id"] == "IIT-2026-117"
    assert all(row["id"] != PERSONAL_NOTICE_ID for row in rows)


def test_student_cannot_get_faculty_notice():
    with pytest.raises(PermissionError):
        service.get_by_id("IIT-2026-140", role="student")
    faculty_view = service.get_by_id("IIT-2026-140", role="faculty")
    assert faculty_view["id"] == "IIT-2026-140"
    assert faculty_view["source"] == "iit-office"


def test_legacy_search_arguments_and_contract_remain():
    # This is the same two-input call shape used by the legacy caller.
    rows = service.search("CSE 4115 midterm", 3, role="student")
    assert rows
    assert rows[0]["id"] == "IIT-2026-117"
    assert rows[0]["doc_id"] == "IIT-2026-117"
    assert rows[0]["source"] == "iit-office"


def test_every_result_fits_the_budget_and_keeps_identity_fields():
    rows = service.search("exam schedule deadline notices", 20, role="student")
    assert estimated_tokens(rows) <= TOKEN_BUDGET
    for row in rows:
        assert row["id"]
        assert row["source"]


def test_invalid_search_arguments_are_rejected():
    with pytest.raises(ValueError):
        service.search("", 5, role="student")
    with pytest.raises(ValueError):
        service.search("notice", 21, role="student")
    with pytest.raises(ValueError):
        service.search("x" * 501, 5, role="student")


def test_result_fitting_trims_body_not_mandatory_fields():
    item = {"id": "IIT-2026-001", "doc_id": "IIT-2026-001", "source": "iit-office", "text": "x" * 5000}
    fitted = fit_results([item], budget=100)
    assert len(compact_json(fitted)) <= 400
    assert fitted[0]["id"] == item["id"]
    assert fitted[0]["source"] == item["source"]
