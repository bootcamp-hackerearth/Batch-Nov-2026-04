
import json
import pytest

from hl7_to_fhir.transform import (
    FHIRResource,
    PatientResource,
    EncounterResource,
    transform_to_fhir,
    save_fhir_resources
)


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


# Test base FHIR resource class
def test_fhir_resource_to_dict():
    resource = FHIRResource("TEST001")

    with pytest.raises(NotImplementedError):
        resource.to_dict()


# Test Patient resource creation
def test_patient_resource(patient_data):

    patient = PatientResource(patient_data)

    assert patient.resource_id == "MRN1001"

    patient_dict = patient.to_dict()

    assert patient_dict["resourceType"] == "Patient"
    assert patient_dict["id"] == "MRN1001"
    assert patient_dict["name"][0]["family"] == "AHAMMED"
    assert patient_dict["name"][0]["given"] == ["RIJAS"]
    assert patient_dict["birthDate"] == "2000-01-15"
    assert patient_dict["gender"] == "male"


# Test Encounter resource creation
def test_encounter_resource(encounter_data):

    encounter = EncounterResource(
        encounter_data,
        "MRN1001"
    )

    assert encounter.resource_id == "enc-MRN1001"

    encounter_dict = encounter.to_dict()

    assert encounter_dict["resourceType"] == "Encounter"
    assert encounter_dict["id"] == "enc-MRN1001"
    assert encounter_dict["status"] == "in-progress"
    assert encounter_dict["class"]["code"] == "IMP"
    assert encounter_dict["subject"]["reference"] == "Patient/MRN1001"

    assert encounter_dict["location"][0]["location"]["display"] == (
        "WARD1 ROOM2 BED3"
    )

    assert encounter_dict["period"]["start"] == "2026-11-28T05:00:00"
    assert encounter_dict["period"]["end"] == "2026-11-28T06:00:00"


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
