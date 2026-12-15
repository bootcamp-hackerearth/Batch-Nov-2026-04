import json
from pathlib import Path

class FHIRResource:

    def __init__(self, resource_id):
        self.resource_id = resource_id

    def to_dict(self):
        raise NotImplementedError(
            "Child classes must implement to_dict()"
        )


class PatientResource(FHIRResource):

    def __init__(self, patient_data):

        super().__init__(
            patient_data.get("resource_id", patient_data["patient_id"])
        )

        self.patient_data = patient_data

    def to_dict(self):

        patient_data = self.patient_data

        gender_mapping = {
            "M": "male",
            "F": "female",
            "O": "other",
            "U": "unknown",
            "MALE": "male",
            "FEMALE": "female",
            "OTHER": "other",
            "UNKNOWN": "unknown"
        }

        identifier = {
            "value": patient_data["patient_id"]
        }

        if patient_data.get("identifier_system"):
            identifier["system"] = (
                f"urn:oid:{patient_data['identifier_system']}"
                if patient_data["identifier_system"].replace(".", "").isdigit()
                else f"urn:id:{patient_data['identifier_system']}"
            )

        if patient_data.get("identifier_type"):
            identifier["type"] = {
                "text": patient_data["identifier_type"]
            }

        patient = {
            "resourceType": "Patient",
            "id": self.resource_id,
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

class EncounterResource(FHIRResource):

    def __init__(self, encounter_data, patient_id):

        super().__init__(
            encounter_data.get("resource_id", f"enc-{patient_id}")
        )

        self.encounter_data = encounter_data
        self.patient_id = patient_id

    def to_dict(self):

        encounter_data = self.encounter_data

        encounter = {
            "resourceType": "Encounter",
            "id": self.resource_id,
            "status": encounter_data["status"],
            "class": {
                "system": "http://terminology.hl7.org/CodeSystem/v3-ActCode",
                "code": encounter_data["patient_class"]
            },
            "subject": {
                "reference": f"Patient/{self.patient_id}"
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

    patient_data = parsed_message["patient"]
    encounter_data = parsed_message["encounter"]

    patient = PatientResource(patient_data)

    encounter = EncounterResource(
        encounter_data,
        patient.resource_id
    )

    return {
        "Patient": patient.to_dict(),
        "Encounter": encounter.to_dict()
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

