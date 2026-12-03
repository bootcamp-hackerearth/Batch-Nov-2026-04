import json
import pytest
from resources import encounter


@pytest.fixture
def encounter_data():
    return {
        "resourceType": "Encounter",
        "id": "E001",
        "status": "finished"
    }


@pytest.fixture
def setup_encounter_file(tmp_path, monkeypatch, encounter_data):
    file_path = tmp_path / "encounter.json"

    with open(file_path, "w", encoding="utf-8") as file:
        json.dump(encounter_data, file)

    monkeypatch.setattr(encounter, "FILE_PATH", file_path)
    return file_path


def test_read_encounters(setup_encounter_file, capsys):
    encounter.read_encounters()
    output = capsys.readouterr().out

    assert "ENCOUNTER DETAILS" in output
    assert "E001" in output


def test_search_encounter_success(setup_encounter_file, capsys):
    encounter.search_encounter("E001")
    output = capsys.readouterr().out

    assert "Encounter found!" in output


def test_search_encounter_failure(setup_encounter_file, capsys):
    encounter.search_encounter("E999")
    output = capsys.readouterr().out

    assert "Encounter not found!" in output


def test_encounter_file_not_found(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(encounter, "FILE_PATH", tmp_path / "missing.json")

    encounter.read_encounters()
    output = capsys.readouterr().out

    assert "Encounter resource file not found!" in output


def test_invalid_encounter_json(tmp_path, monkeypatch, capsys):
    file_path = tmp_path / "encounter.json"
    file_path.write_text("{invalid json", encoding="utf-8")

    monkeypatch.setattr(encounter, "FILE_PATH", file_path)

    encounter.read_encounters()
    output = capsys.readouterr().out

    assert "Invalid JSON format!" in output