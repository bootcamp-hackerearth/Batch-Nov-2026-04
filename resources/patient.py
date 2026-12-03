import json
from pathlib import Path

# Get patient.json path
FILE_PATH = Path(__file__).resolve().parent.parent.parent / "data" / "patient.json"


# READ PATIENT DETAILS
def read_patients():

    try:
        with open(FILE_PATH, "r", encoding="utf-8") as file:
            patient = json.load(file)

        if patient:
            print("\n========== PATIENT DETAILS ==========")
            print("Patient resource retrieved successfully!")
            print(json.dumps(patient, indent=4))
        else:
            print("No Patient resource available!")

    except FileNotFoundError:
        print("Patient resource file not found!")

    except json.JSONDecodeError:
        print("Invalid JSON format!")


# SEARCH PATIENT BY ID
def search_patient(patient_id):

    try:
        with open(FILE_PATH, "r", encoding="utf-8") as file:
            patient = json.load(file)

        if patient.get("id") == patient_id:
            print("\nPatient found!")
            print(json.dumps(patient, indent=4))
        else:
            print("\nPatient not found!")

    except FileNotFoundError:
        print("Patient resource file not found!")

    except json.JSONDecodeError:
        print("Invalid JSON format!")


# SEARCH PATIENT BY NAME
def search_patient_name(name):

    try:
        with open(FILE_PATH, "r", encoding="utf-8") as file:
            patient = json.load(file)

        names = patient.get("name", [])

        for item in names:

            full_name = " ".join(
                item.get("given", []) +
                [item.get("family", "")]
            ).strip()

            if name.lower() in full_name.lower():
                print("\nPatient found!")
                print(json.dumps(patient, indent=4))
                return

        print("\nPatient not found!")

    except FileNotFoundError:
        print("Patient resource file not found!")

    except json.JSONDecodeError:
        print("Invalid JSON format!")
