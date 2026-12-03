from datetime import datetime, timezone,timedelta
from messages.check_duplicates import check_duplicate


SENDER_TIMEZONES = {
    "HOSPITAL": "Asia/Kolkata"
}

KNOWN_SEGMENTS = {"MSH", "EVN", "PID", "PV1"}
SUPPORTED_EVENTS = {"A01", "A02", "A03", "A08"}

STATUS_MAPPING = {
    "A01": "in-progress",
    "A02": "in-progress",
    "A03": "finished",
    "A08": "in-progress"
}


# Segment and field helpers
def split_segments(raw_message):
    raw_message = raw_message.replace("\r\n", "\r")
    raw_message = raw_message.replace("\n", "\r")

    return [
        segment for segment in raw_message.split("\r")
        if segment.strip()
    ]


def get_field(segment, field_number):
    fields = segment.split("|")

    if field_number >= len(fields):
        return ""

    return fields[field_number]


def get_component(field, component_number):
    components = field.split("^")

    if len(components) < component_number:
        return ""

    return components[component_number - 1]


def get_msh_field(segment, field_number):
    if field_number == 1:
        return "|"

    fields = segment.split("|")
    index = field_number - 1

    return fields[index] if index < len(fields) else ""


# Date formatting
def format_hl7_date(value):
    if not value:
        return ""

    try:
        parsed_date = datetime.strptime(value, "%Y%m%d")
        return parsed_date.strftime("%Y-%m-%d")
    except ValueError:
        raise ValueError("Invalid patient birth date format")


def convert_hl7_to_utc(value, sender_timezone):
    if not value:
        return ""

    try:
        # Timestamp contains an explicit timezone offset
        parsed_datetime = datetime.strptime(
            value, "%Y%m%d%H%M%S%z"
        )

    except ValueError:
        try:
            # Timestamp uses the sender's configured timezone
            parsed_datetime = datetime.strptime(
                value, "%Y%m%d%H%M%S"
            )

            parsed_datetime = parsed_datetime.replace(
                tzinfo=timezone(timedelta(hours=5, minutes=30))
            )

        except ValueError:
            raise ValueError("Invalid HL7 timestamp format")

    utc_datetime = parsed_datetime.astimezone(timezone.utc)

    return utc_datetime.strftime("%Y-%m-%dT%H:%M:%S")


# MSH parsing
def parse_msh(msh_segment):
    message_type = get_msh_field(msh_segment, 9)

    return {
        "sending_application": get_msh_field(msh_segment, 3),
        "message_type": get_component(message_type, 1),
        "trigger_event": get_component(message_type, 2),
        "control_id": get_msh_field(msh_segment, 10)
    }


# PID parsing
def parse_patient(pid_segment):
    identifier = get_field(pid_segment, 3)
    patient_name = get_field(pid_segment, 5)

    return {
        "patient_id": get_component(identifier, 1),
        "identifier_system": get_component(identifier, 4),
        "identifier_type": get_component(identifier, 5),
        "family_name": get_component(patient_name, 1),
        "given_name": get_component(patient_name, 2),
        "birth_date": format_hl7_date(
            get_field(pid_segment, 7)
        )
    }


# PV1 parsing
def parse_pv1(pv1_segment, sender_timezone):
    patient_class = get_field(pv1_segment, 2)
    location = get_field(pv1_segment, 3).split("^")

    if patient_class == "I":
        patient_class = "IMP"
    elif patient_class == "O":
        patient_class = "AMB"

    return {
        "patient_class": patient_class,
        "location": {
            "ward": location[0],
            "room": location[1] if len(location) > 1 else "",
            "bed": location[2] if len(location) > 2 else ""
        },
        "start": convert_hl7_to_utc(
            get_field(pv1_segment, 44), sender_timezone
        ),
        "end": convert_hl7_to_utc(
            get_field(pv1_segment, 45), sender_timezone
        )
    }


# Main HL7 parser
def parse_hl7(raw_message):
    segments = split_segments(raw_message)
    segment_data = {}
    unknown_segments = []

    for segment in segments:
        segment_name = segment.split("|", 1)[0]

        if segment_name in KNOWN_SEGMENTS:
            segment_data[segment_name] = segment
        else:
            unknown_segments.append(segment)

    for name in ["MSH", "PID", "PV1"]:
        if name not in segment_data:
            raise ValueError(f"{name} segment is missing")

    msh_data = parse_msh(segment_data["MSH"])

    # Duplicate message validation
    if check_duplicate(
        msh_data["sending_application"],
        msh_data["control_id"]
    ):
        raise ValueError("Duplicate HL7 message")

    if msh_data["message_type"] != "ADT":
        raise ValueError("Unsupported message type")

    event = msh_data["trigger_event"]

    if event not in SUPPORTED_EVENTS:
        raise ValueError("Unsupported ADT event")

    if not msh_data["control_id"]:
        raise ValueError("Message control ID is missing")

    patient_data = parse_patient(segment_data["PID"])

    required_patient_fields = {
        "patient_id": "Patient ID is missing",
        "family_name": "Patient family name is missing",
        "given_name": "Patient given name is missing",
        "birth_date": "Patient birth date is missing"
    }

    for field, error_message in required_patient_fields.items():
        if not patient_data[field]:
            raise ValueError(error_message)

    sender_application = msh_data["sending_application"]
    sender_timezone = SENDER_TIMEZONES.get(sender_application)

    if sender_timezone is None:
        raise ValueError(
            "Timezone is not configured for sending application"
        )

    encounter_data = parse_pv1(
        segment_data["PV1"], sender_timezone
    )

    encounter_data["status"] = STATUS_MAPPING[event]

    return {
        "message": msh_data,
        "patient": patient_data,
        "encounter": encounter_data,
        "unknown_segments": unknown_segments
    }


# if __name__ == "__main__":
#     with open("hl7_to_fhir/samples/adt_a01.hl7", encoding="utf-8") as file:
#         message = file.read()

#     result = parse_hl7(message)
#     print(result)
    