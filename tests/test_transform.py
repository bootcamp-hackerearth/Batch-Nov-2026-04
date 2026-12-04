import pytest
import json

from hl7_to_fhir.transform import (
    transform_patient,
    transform_encounter,
    transform_to_fhir,
    save_fhir_resources
)


# Sample Patient data
@pytest.fixture
def patient_data():
    return {
        "patient_id": "MRN1001",
        "identifier_system": "HOSPITAL",
        "identifier_type": "MR",
        "family_name": "AHAMMED",
        "given_name": "RIJAS",
        "birth_date": "2000-01-15",
        "gender": "M"
    }


# Sample Encounter data
@pytest.fixture
def encounter_data():
    return {
        "status": "in-progress",
        "patient_class": "IMP",
        "location": {
            "ward": "WARD1",
            "room": "ROOM2",
            "bed": "BED3"
        },
        "start": "2026-11-28T05:00:00",
        "end": "2026-11-28T06:00:00"
    }


# Test Patient transformation
def test_transform_patient(patient_data):

    patient = transform_patient(patient_data)

    assert patient["resourceType"] == "Patient"
    assert patient["id"] == "MRN1001"
    assert patient["name"][0]["family"] == "AHAMMED"
    assert patient["name"][0]["given"] == ["RIJAS"]
    assert patient["birthDate"] == "2000-01-15"
    assert patient["gender"] == "male"


# Test Encounter transformation
def test_transform_encounter(encounter_data):

    encounter = transform_encounter(
        encounter_data,
        "MRN1001"
    )

    assert encounter["resourceType"] == "Encounter"
    assert encounter["id"] == "enc-MRN1001"
    assert encounter["status"] == "in-progress"
    assert encounter["class"]["code"] == "IMP"
    assert encounter["subject"]["reference"] == "Patient/MRN1001"

    assert encounter["location"][0]["location"]["display"] == (
        "WARD1 ROOM2 BED3"
    )

    assert encounter["period"]["start"] == "2026-11-28T05:00:00"
    assert encounter["period"]["end"] == "2026-11-28T06:00:00"


# Test complete FHIR transformation
def test_transform_to_fhir(patient_data, encounter_data):

    parsed_message = {
        "patient": patient_data,
        "encounter": encounter_data
    }

    fhir_resources = transform_to_fhir(parsed_message)

    assert "Patient" in fhir_resources
    assert "Encounter" in fhir_resources

    assert fhir_resources["Patient"]["id"] == "MRN1001"
    assert fhir_resources["Encounter"]["id"] == "enc-MRN1001"


# Test saving FHIR resources
def test_save_fhir_resources(
    patient_data,
    encounter_data,
    tmp_path,
    monkeypatch
):

    parsed_message = {
        "patient": patient_data,
        "encounter": encounter_data
    }

    fhir_resources = transform_to_fhir(parsed_message)

    # Simulate the transform.py location in a temporary project
    fake_file = tmp_path / "hl7_to_fhir" / "transform.py"
    fake_file.parent.mkdir(parents=True)

    monkeypatch.setattr(
        "hl7_to_fhir.transform.__file__",
        str(fake_file)
    )

    save_fhir_resources(fhir_resources)

    data_dir = tmp_path / "data"

    patient_file = data_dir / "patient.json"
    encounter_file = data_dir / "encounter.json"

    assert patient_file.exists()
    assert encounter_file.exists()

    with open(patient_file, "r", encoding="utf-8") as file:
        saved_patient = json.load(file)

    with open(encounter_file, "r", encoding="utf-8") as file:
        saved_encounter = json.load(file)

    assert saved_patient["id"] == "MRN1001"
    assert saved_encounter["id"] == "enc-MRN1001"
