import json
import pytest
from resources import patient


@pytest.fixture
def patient_data():
    return {
        "resourceType": "Patient",
        "id": "P001",
        "name": [
            {
                "given": ["Bhuvaneswaran"],
                "family": "Kumar"
            }
        ]
    }


@pytest.fixture
def setup_patient_file(tmp_path, monkeypatch, patient_data):
    file_path = tmp_path / "patient.json"

    with open(file_path, "w", encoding="utf-8") as file:
        json.dump(patient_data, file)

    monkeypatch.setattr(patient, "FILE_PATH", file_path)
    return file_path


def test_read_patients(setup_patient_file, capsys):
    patient.read_patients()
    output = capsys.readouterr().out

    assert "PATIENT DETAILS" in output
    assert "P001" in output


def test_search_patient_success(setup_patient_file, capsys):
    patient.search_patient("P001")
    output = capsys.readouterr().out

    assert "Patient found!" in output


def test_search_patient_failure(setup_patient_file, capsys):
    patient.search_patient("P999")
    output = capsys.readouterr().out

    assert "Patient not found!" in output


def test_search_patient_name_success(setup_patient_file, capsys):
    patient.search_patient_name("Bhuvaneswaran")
    output = capsys.readouterr().out

    assert "Patient found!" in output


def test_search_patient_name_failure(setup_patient_file, capsys):
    patient.search_patient_name("Rahul")
    output = capsys.readouterr().out

    assert "Patient not found!" in output


def test_patient_file_not_found(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(patient, "FILE_PATH", tmp_path / "missing.json")

    patient.read_patients()
    output = capsys.readouterr().out

    assert "Patient resource file not found!" in output


def test_invalid_patient_json(tmp_path, monkeypatch, capsys):
    file_path = tmp_path / "patient.json"
    file_path.write_text("{invalid json", encoding="utf-8")

    monkeypatch.setattr(patient, "FILE_PATH", file_path)

    patient.read_patients()
    output = capsys.readouterr().out

    assert "Invalid JSON format!" in output