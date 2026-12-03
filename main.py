
from pathlib import Path

from cli.menu import (
    display_main_menu,
    display_fhir_menu,
    display_patient_menu,
    display_encounter_menu
)

from hl7_to_fhir.parser import parse_hl7

from hl7_to_fhir.transform import (
    transform_to_fhir,
    save_fhir_resources
)

from fhir.resources.patient import (
    read_patients,
    search_patient,
    search_patient_name
)

from fhir.resources.encounter import (
    read_encounters,
    search_encounter
)


# ==========================================
# PROCESS HL7 MESSAGE
# ==========================================

def process_hl7_file(file_path):

    try:
        file_path = Path(file_path)

        # Read incoming HL7 message
        if not file_path.exists():
            raise FileNotFoundError(
                f"HL7 file not found: {file_path}"
            )

        with open(file_path, "r", encoding="utf-8") as file:
            raw_message = file.read()

        # Parse HL7 message
        print("\nParsing HL7 message...")
        parsed_message = parse_hl7(raw_message)

        # Transform into FHIR resources
        print("\nTransforming into FHIR resources...")
        fhir_resources = transform_to_fhir(parsed_message)

        # Display generated resources
        import json
        print("\nGenerated FHIR Resources:")
        print(json.dumps(fhir_resources, indent=4))

        # Save FHIR resources
        save_fhir_resources(fhir_resources)

        print("\nHL7 message processed successfully!")

        return fhir_resources

    except Exception as error:

        print("\nHL7 message processing failed.")
        print("Error:", error)

        return None


# ==========================================
# PATIENT OPERATIONS
# ==========================================

def patient_operations():

    while True:

        display_patient_menu()

        choice = input("\nEnter your choice: ").strip()

        if choice == "1":

            read_patients()

        elif choice == "2":

            patient_id = input(
                "\nEnter Patient ID: "
            ).strip()

            search_patient(patient_id)

        elif choice == "3":

            name = input(
                "\nEnter Patient Name: "
            ).strip()

            search_patient_name(name)

        elif choice == "4":

            break

        else:

            print("\nInvalid choice. Please try again.")


# ==========================================
# ENCOUNTER OPERATIONS
# ==========================================

def encounter_operations():

    while True:

        display_encounter_menu()

        choice = input("\nEnter your choice: ").strip()

        if choice == "1":

            read_encounters()

        elif choice == "2":

            encounter_id = input(
                "\nEnter Encounter ID: "
            ).strip()

            search_encounter(encounter_id)

        elif choice == "3":

            break

        else:

            print("\nInvalid choice. Please try again.")


# ==========================================
# FHIR RESOURCE OPERATIONS
# ==========================================

def fhir_resource_operations():

    while True:

        display_fhir_menu()

        choice = input("\nEnter your choice: ").strip()

        if choice == "1":

            patient_operations()

        elif choice == "2":

            encounter_operations()

        elif choice == "3":

            break

        else:

            print("\nInvalid choice. Please try again.")


# ==========================================
# MAIN APPLICATION
# ==========================================

def main():

    while True:

        display_main_menu()

        choice = input("\nEnter your choice: ").strip()

        # Option 1: Process HL7 Message
        if choice == "1":

            print("\n--- Process HL7 Message ---")

            file_path = input(
                "Enter HL7 file path: "
            ).strip()

            process_hl7_file(file_path)

        # Option 2: FHIR Resource Operations
        elif choice == "2":

            fhir_resource_operations()

        # Option 3: Message Monitoring
        elif choice == "3":

            print("\n--- Message Monitoring ---")
            print("Functionality will be implemented later.")

        # Option 4: Exit
        elif choice == "4":

            print("\nExiting Healthcare Interoperability Gateway...")
            break

        else:

            print("\nInvalid choice. Please try again.")


if __name__ == "__main__":
    main()
