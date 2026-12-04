import json

from messages.check_duplicates import check_duplicate


def read_log(path):
    with open(path, encoding="utf-8") as file:
        return json.load(file)


def test_new_message_is_not_duplicate(tmp_path):
    log_file = str(tmp_path / "log.json")

    assert check_duplicate("HOSPITAL", "MSG0001", log_file) is False


def test_same_message_twice_is_duplicate(tmp_path):
    log_file = str(tmp_path / "log.json")

    assert check_duplicate("HOSPITAL", "MSG0001", log_file) is False
    assert check_duplicate("HOSPITAL", "MSG0001", log_file) is True


def test_same_control_id_different_sender_is_not_duplicate(tmp_path):
    log_file = str(tmp_path / "log.json")

    check_duplicate("HOSPITAL", "MSG0001", log_file)

    assert check_duplicate("LAB", "MSG0001", log_file) is False


def test_same_sender_different_control_id_is_not_duplicate(tmp_path):
    log_file = str(tmp_path / "log.json")

    check_duplicate("HOSPITAL", "MSG0001", log_file)

    assert check_duplicate("HOSPITAL", "MSG0002", log_file) is False


def test_log_statuses_received_then_duplicate(tmp_path):
    log_file = str(tmp_path / "log.json")

    check_duplicate("HOSPITAL", "MSG0001", log_file)
    check_duplicate("HOSPITAL", "MSG0001", log_file)

    statuses = [entry["status"] for entry in read_log(log_file)]
    assert statuses == ["received", "duplicate"]


def test_log_entry_has_required_fields(tmp_path):
    log_file = str(tmp_path / "log.json")

    check_duplicate("HOSPITAL", "MSG0001", log_file)

    entry = read_log(log_file)[0]
    assert entry["sending_app"] == "HOSPITAL"
    assert entry["control_id"] == "MSG0001"
    assert entry["status"] == "received"
    assert entry["processed_at"]


def test_every_call_adds_one_log_entry(tmp_path):
    log_file = str(tmp_path / "log.json")

    check_duplicate("HOSPITAL", "MSG0001", log_file)
    check_duplicate("HOSPITAL", "MSG0001", log_file)
    check_duplicate("HOSPITAL", "MSG0001", log_file)

    assert len(read_log(log_file)) == 3


def test_missing_log_file_is_created(tmp_path):
    log_file = tmp_path / "log.json"
    assert not log_file.exists()

    check_duplicate("HOSPITAL", "MSG0001", str(log_file))

    assert log_file.exists()


def test_empty_log_file_is_treated_as_empty_log(tmp_path):
    log_file = tmp_path / "log.json"
    log_file.write_text("", encoding="utf-8")

    assert check_duplicate("HOSPITAL", "MSG0001", str(log_file)) is False


def test_existing_log_entry_is_detected(tmp_path):
    log_file = tmp_path / "log.json"
    log_file.write_text(json.dumps([{
        "sending_app": "HOSPITAL",
        "control_id": "MSG0001",
        "status": "received",
        "processed_at": "2026-12-01T10:00:00+00:00",
    }]), encoding="utf-8")

    assert check_duplicate("HOSPITAL", "MSG0001", str(log_file)) is True