import json
from pathlib import Path

# Get encounter.json path
FILE_PATH = Path(__file__).resolve().parent.parent.parent / "data" / "encounter.json"


# READ ENCOUNTER DETAILS
def read_encounters():

    try:
        with open(FILE_PATH, "r", encoding="utf-8") as file:
            encounter = json.load(file)

        if encounter:
            print("\n========== ENCOUNTER DETAILS ==========")
            print("Encounter resource retrieved successfully!")
            print(json.dumps(encounter, indent=4))
        else:
            print("No Encounter resource available!")

    except FileNotFoundError:
        print("Encounter resource file not found!")

    except json.JSONDecodeError:
        print("Invalid JSON format!")


# SEARCH ENCOUNTER BY ID
def search_encounter(encounter_id):

    try:
        with open(FILE_PATH, "r", encoding="utf-8") as file:
            encounter = json.load(file)

        if encounter.get("id") == encounter_id:
            print("\nEncounter found!")
            print(json.dumps(encounter, indent=4))
        else:
            print("\nEncounter not found!")

    except FileNotFoundError:
        print("Encounter resource file not found!")

    except json.JSONDecodeError:
        print("Invalid JSON format!")
