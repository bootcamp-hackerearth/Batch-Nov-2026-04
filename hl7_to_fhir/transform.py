
import json
from pathlib import Path


def transform_patient(patient_data):
    """Convert parsed HL7 patient data into a FHIR Patient resource."""

    gender_mapping = {
        "M": "male",
        "F": "female",
        "O": "other",
        "U": "unknown"
    }

    identifier = {
        "value": patient_data["patient_id"]
    }

    # Add identifier system if available
    if patient_data.get("identifier_system"):
        identifier["system"] = (
            f"urn:oid:{patient_data['identifier_system']}"
            if patient_data["identifier_system"].replace(".", "").isdigit()
            else f"urn:id:{patient_data['identifier_system']}"
        )

    # Add identifier type if available
    if patient_data.get("identifier_type"):
        identifier["type"] = {
            "text": patient_data["identifier_type"]
        }

    patient = {
        "resourceType": "Patient",
        "id": patient_data["patient_id"],
        "identifier": [identifier],
        "name": [
            {
                "use": "official",
                "family": patient_data["family_name"],
                "given": [patient_data["given_name"]]
            }
        ],
        "birthDate": patient_data["birth_date"],
        "gender": gender_mapping.get(
            patient_data.get("gender", "").upper(),
            "unknown"
        )
    }

    return patient


def transform_encounter(encounter_data, patient_id):
    """Convert parsed HL7 encounter data into a FHIR Encounter resource."""

    encounter = {
        "resourceType": "Encounter",
        "id": f"enc-{patient_id}",
        "status": encounter_data["status"],
        "class": {
            "system": "http://terminology.hl7.org/CodeSystem/v3-ActCode",
            "code": encounter_data["patient_class"]
        },
        "subject": {
            "reference": f"Patient/{patient_id}"
        }
    }

    # Add encounter location if available
    location = encounter_data.get("location", {})

    location_display = " ".join(
        value for value in [
            location.get("ward", ""),
            location.get("room", ""),
            location.get("bed", "")
        ]
        if value
    )

    if location_display:
        encounter["location"] = [
            {
                "location": {
                    "display": location_display
                }
            }
        ]

    # Add encounter period
    start = encounter_data.get("start")
    end = encounter_data.get("end")

    if start or end:
        encounter["period"] = {}

        if start:
            encounter["period"]["start"] = start

        if end:
            encounter["period"]["end"] = end

    return encounter


def transform_to_fhir(parsed_message):
    """Convert parsed HL7 message into FHIR resources."""

    patient_data = parsed_message["patient"]
    encounter_data = parsed_message["encounter"]

    patient = transform_patient(patient_data)

    encounter = transform_encounter(
        encounter_data,
        patient["id"]
    )

    return {
        "Patient": patient,
        "Encounter": encounter
    }


def save_fhir_resources(fhir_resources):
    """Save Patient and Encounter resources into separate JSON files."""

    data_dir = Path(__file__).resolve().parent.parent / "data"

    data_dir.mkdir(parents=True, exist_ok=True)

    patient_file = data_dir / "patient.json"
    encounter_file = data_dir / "encounter.json"

    # Save Patient
    with open(patient_file, "w", encoding="utf-8") as file:
        json.dump(fhir_resources["Patient"], file, indent=4)

    # Save Encounter
    with open(encounter_file, "w", encoding="utf-8") as file:
        json.dump(fhir_resources["Encounter"], file, indent=4)

    print("\nFHIR resources saved successfully!")
    print(f"Patient: {patient_file}")
    print(f"Encounter: {encounter_file}")


if __name__ == "__main__":

    from parser import parse_hl7

    # Read sample HL7 message
    sample_file = (
        Path(__file__).resolve().parent.parent
        / "samples"
        / "adt_a01.hl7"
    )

    with open(sample_file, "r", encoding="utf-8") as file:
        raw_message = file.read()

    # Parse HL7 message
    parsed_data = parse_hl7(raw_message)

    # Transform into FHIR resources
    fhir_resources = transform_to_fhir(parsed_data)

    # Display generated resources
    print("\nGenerated FHIR Resources:")
    print(json.dumps(fhir_resources, indent=4))

    # Save resources
    save_fhir_resources(fhir_resources)
