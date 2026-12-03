
from pathlib import Path

from cli.menu import display_main_menu
from hl7_to_fhir.parser import parse_hl7
from hl7_to_fhir.transform import (
    transform_to_fhir,
    save_fhir_resources
)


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

        # Save FHIR resources
        save_fhir_resources(fhir_resources)

        print("\nHL7 message processed successfully!")

        return fhir_resources

    except Exception as error:

        print("\nHL7 message processing failed.")
        print("Error:", error)

        return None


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

            print("\n--- FHIR Resource Operations ---")
            print("Functionality will be implemented next.")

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
