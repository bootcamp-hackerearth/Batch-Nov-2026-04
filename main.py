
from cli.patients import (
    read_patients,
    search_patient,
    search_patient_name
)

from cli.encounters import (
    read_encounters,
    search_encounter
)


def main():

    while True:

        print("\n========== HL7 FHIR SYSTEM ==========")
        print("1. Read Patient Details")
        print("2. Search Patient by ID")
        print("3. Search Patient by Name")
        print("4. Read Encounter Details")
        print("5. Search Encounter by ID")
        print("6. Exit")

        choice = input("\nEnter your choice: ")

        if choice == "1":
            read_patients()

        elif choice == "2":
            patient_id = input("Enter Patient ID: ")
            search_patient(patient_id)

        elif choice == "3":
            name = input("Enter Patient Name: ")
            search_patient_name(name)

        elif choice == "4":
            read_encounters()

        elif choice == "5":
            encounter_id = input("Enter Encounter ID: ")
            search_encounter(encounter_id)

        elif choice == "6":
            print("Exiting HL7 FHIR System...")
            break

        else:
            print("Invalid choice! Try again.")


if __name__ == "__main__":
    main()
