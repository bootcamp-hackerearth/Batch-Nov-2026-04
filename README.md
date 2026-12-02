HC-CP-04 – HL7/FHIR-Based Interoperability

1.Project Overview

This project focuses on converting healthcare messages from HL7 v2 format into FHIR resources to support standardized healthcare data exchange between different healthcare systems.

2.Objectives

- Read incoming HL7 messages.
- Parse HL7 message segments.
- Extract patient and admission information.
- Transform HL7 data into FHIR resources.
- Store generated FHIR JSON resources.
- Detect duplicate HL7 messages.
- Display processing information through a command-line interface (CLI).

3.Technology Stack

- Python
- HL7 v2.5.1
- FHIR R4
- JSON

4.Project Structure

hl7_fhir_project/
├── main.py
├── README.md
├── samples/
│   └── adt_a01.hl7
├── hl7_to_fhir/
│   ├── parser.py
│   └── transform.py
├── data/
│   ├── patient.json
│   └── encounter.json
├── messages/
│   ├── log.json
│   └── check_duplicates.py
└── cli/
    └── menu.py

5.Prerequisites
- Python 3.10+
- Git
- A code editor such as Visual Studio Code

6.Installation

- Clone the repository
  git clone https://github.com/bootcamp-hackerearth/Batch-Nov-2026-04

- Navigate to the project
  cd Batch-Nov-2026-04

- Install dependencies