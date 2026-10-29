import pytest

from industrial.error_codes import (
    ErrorCodeNotFoundError,
    ErrorCodeRecord,
    ErrorCodeService,
)


def test_default_catalog_contains_expected_examples():
    service = ErrorCodeService()
    assert len(service.all()) >= 3
    assert service.get("E001").title == "Overtemperature"


def test_lookup_is_case_and_whitespace_insensitive():
    assert ErrorCodeService().get(" e001 ").code == "E001"


def test_default_entries_include_causes_and_actions():
    item = ErrorCodeService().get("E001")
    assert item.probable_causes
    assert item.recommended_actions


def test_unknown_code_raises_domain_error():
    with pytest.raises(ErrorCodeNotFoundError):
        ErrorCodeService().get("NOT-REAL")


def test_text_search_matches_probable_cause():
    assert [x.code for x in ErrorCodeService().find(query="cooling")] == ["E001"]


def test_severity_filter():
    assert [x.code for x in ErrorCodeService().find(severity="HIGH")] == ["E001", "E003"]


def test_machine_type_filter():
    assert [x.code for x in ErrorCodeService().find(machine_type="pump")] == ["E002"]


def test_add_custom_error_code():
    service = ErrorCodeService()
    service.add(ErrorCodeRecord("e010", "Valve Fault", "Valve response is abnormal.",
                                "critical", machine_type="valve"))
    assert service.get("E010").severity == "critical"


def test_rejects_empty_code_and_invalid_severity():
    service = ErrorCodeService()
    with pytest.raises(ValueError):
        service.add(ErrorCodeRecord(" ", "Title", "Description", "low"))
    with pytest.raises(ValueError):
        service.add(ErrorCodeRecord("E020", "Title", "Description", "urgent"))


def test_serialization_is_json_friendly():
    payload = ErrorCodeService().get("E001").to_dict()
    assert payload["code"] == "E001"
    assert isinstance(payload["probable_causes"], list)
    assert isinstance(payload["recommended_actions"], list)
