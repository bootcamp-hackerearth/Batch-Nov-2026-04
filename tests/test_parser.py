import pytest

from hl7_to_fhir.parser import (
    split_segments,
    get_field,
    get_component,
    parse_msh,
    parse_patient,
)

def test_split_segments():
    message = "MSH|ABC\r\nPID|123\r\nPV1|456"

    result = split_segments(message)

    assert len(result) == 3
    assert result[0] == "MSH|ABC"
    assert result[1] == "PID|123"
    assert result[2] == "PV1|456"

def test_get_field():
    segment = "PID|1||12345||Smith^John"

    assert get_field(segment, 3) == "12345"
    assert get_field(segment, 5) == "Smith^John"

def test_get_component():
    field = "Smith^John"

    assert get_component(field, 1) == "Smith"
    assert get_component(field, 2) == "John"

def test_parse_msh():
    msh = (
        "MSH|^~\\&|HOSPITAL|FACILITY|RECEIVER|"
        "FACILITY|20261203120000||ADT^A01|MSG001|P|2.5"
    )

    result = parse_msh(msh)

    assert result["sending_application"] == "HOSPITAL"
    assert result["message_type"] == "ADT"
    assert result["trigger_event"] == "A01"
    assert result["control_id"] == "MSG001"

def test_parse_patient():
    pid = "PID|1||12345^^^HOSPITAL^MR||Smith^John||19980115"

    result = parse_patient(pid)

    assert result["patient_id"] == "12345"
    assert result["family_name"] == "Smith"
    assert result["given_name"] == "John"
    assert result["birth_date"] == "1998-01-15"