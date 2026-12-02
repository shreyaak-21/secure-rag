
from pathlib import Path

# Destination folder
OUTPUT_DIR = Path("data/clean_docs")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Remaining 15 manufacturing knowledge documents
documents = {
    "06_quality_inspection.txt": """
DOCUMENT: Production Quality Inspection
CATEGORY: Quality Control
DOCUMENT_ID: SOP-006

PURPOSE:
Ensure manufactured components meet approved quality specifications.

INSPECTION PROCEDURE:
1. Verify the component part number and revision.
2. Check dimensions using calibrated measuring instruments.
3. Inspect the surface for scratches, cracks and defects.
4. Compare results against the approved drawing.
5. Record inspection results in the quality log.
6. Separate nonconforming components from accepted material.

SAFETY AND QUALITY:
Only trained inspectors should perform final quality approval.
Never release a rejected component without authorized disposition.
""",

    "07_ppe_requirements.txt": """
DOCUMENT: Personal Protective Equipment Requirements
CATEGORY: Industrial Safety
DOCUMENT_ID: SOP-007

PURPOSE:
Define basic PPE requirements for manufacturing operations.

REQUIRED PPE:
1. Safety shoes in production areas.
2. Safety glasses where flying particles are possible.
3. Appropriate gloves for the assigned task.
4. Hearing protection in designated high-noise areas.
5. Helmets where overhead hazards exist.

PROCEDURE:
Inspect PPE before use.
Replace damaged equipment immediately.
Follow task-specific PPE instructions.
Report missing or damaged PPE to the supervisor.
""",

    "08_shift_handover.txt": """
DOCUMENT: Production Shift Handover Procedure
CATEGORY: Production Management
DOCUMENT_ID: SOP-008

PURPOSE:
Ensure important production information is communicated between shifts.

HANDOVER INFORMATION:
1. Production plan and actual quantity.
2. Machine downtime and breakdown details.
3. Quality issues and rejected quantities.
4. Pending maintenance activities.
5. Material shortages.
6. Safety incidents and unresolved hazards.

PROCEDURE:
Outgoing operators must update the shift log.
Incoming operators must review pending issues.
Both shifts should confirm critical information.
Escalate unresolved production risks to the supervisor.
""",

    "09_lubrication_procedure.txt": """
DOCUMENT: Machine Lubrication Procedure
CATEGORY: Preventive Maintenance
DOCUMENT_ID: SOP-009

PURPOSE:
Maintain machine reliability by following the approved lubrication schedule.

PROCEDURE:
1. Identify lubrication points from the machine manual.
2. Verify the specified lubricant type.
3. Isolate equipment when required by the procedure.
4. Apply lubricant in the specified quantity.
5. Avoid contamination of surrounding components.
6. Record the lubrication activity.

IMPORTANT:
Do not mix incompatible lubricants.
Do not exceed manufacturer-recommended quantities.
Report unusual leakage or excessive lubricant consumption.
""",

    "10_electrical_safety.txt": """
DOCUMENT: Electrical Safety Guidelines
CATEGORY: Industrial Safety
DOCUMENT_ID: SOP-010

PURPOSE:
Reduce electrical hazards during equipment operation and maintenance.

SAFETY REQUIREMENTS:
1. Only authorized personnel may work on electrical systems.
2. Inspect cables and connectors for visible damage.
3. Keep electrical panels closed during normal operation.
4. Do not operate equipment with exposed wiring.
5. Report electrical sparks, burning smells or repeated trips.
6. Follow approved energy isolation procedures.

EMERGENCY:
Stop work and notify authorized personnel when an electrical hazard is identified.
Never attempt unauthorized electrical repairs.
""",

    "11_hydraulic_system_inspection.txt": """
DOCUMENT: Hydraulic System Inspection
CATEGORY: Maintenance
DOCUMENT_ID: SOP-011

PURPOSE:
Identify hydraulic system abnormalities before equipment failure.

INSPECTION POINTS:
1. Check hydraulic fluid level.
2. Inspect hoses for cracks and leakage.
3. Observe pressure indicators for abnormal readings.
4. Check fittings for visible damage.
5. Listen for unusual pump noise.
6. Record abnormalities.

MAINTENANCE:
Only qualified technicians should repair hydraulic systems.
Depressurize the system according to the approved procedure before maintenance.
Never search for hydraulic leaks using bare hands.
""",

    "12_pneumatic_system_maintenance.txt": """
DOCUMENT: Pneumatic System Maintenance
CATEGORY: Mechanical Maintenance
DOCUMENT_ID: SOP-012

PURPOSE:
Maintain reliable operation of compressed-air equipment.

CHECKLIST:
1. Inspect air hoses for damage.
2. Check pressure regulators.
3. Inspect filters for contamination.
4. Check for air leakage.
5. Drain moisture from approved filter units.
6. Record maintenance observations.

SAFETY:
Isolate and depressurize the system before servicing.
Use only approved replacement components.
Report abnormal pressure fluctuations.
""",

    "13_machine_downtime_reporting.txt": """
DOCUMENT: Machine Downtime Reporting
CATEGORY: Production Management
DOCUMENT_ID: SOP-013

PURPOSE:
Standardize recording and reporting of production downtime.

REQUIRED INFORMATION:
1. Machine identification.
2. Production line number.
3. Date and shift.
4. Downtime start time.
5. Downtime end time.
6. Reason for stoppage.
7. Corrective action taken.
8. Responsible department.

REPORTING PROCEDURE:
Operators must record downtime as soon as practical.
Maintenance personnel should document the technical cause.
Supervisors should review recurring downtime reasons.
Use verified information when preparing production reports.
""",

    "14_spare_parts_management.txt": """
DOCUMENT: Spare Parts Inventory Management
CATEGORY: Inventory Management
DOCUMENT_ID: SOP-014

PURPOSE:
Ensure critical maintenance spare parts are available when required.

PROCEDURE:
1. Maintain an updated spare parts register.
2. Record part number and description.
3. Monitor available stock quantity.
4. Define minimum stock levels for critical components.
5. Record every issue and receipt.
6. Report stock shortages to the responsible team.
7. Review slow-moving and obsolete inventory.

CONTROL:
Only authorized employees may issue controlled spare parts.
Use approved part numbers when requesting replacements.
""",

    "15_tool_calibration.txt": """
DOCUMENT: Measuring Instrument Calibration
CATEGORY: Quality Control
DOCUMENT_ID: SOP-015

PURPOSE:
Ensure measuring instruments provide reliable measurement results.

PROCEDURE:
1. Identify the instrument using its unique ID.
2. Verify its calibration status before use.
3. Check the calibration due date.
4. Do not use instruments with expired calibration.
5. Report damaged or inaccurate instruments.
6. Maintain calibration records.

IMPORTANT:
Calibration must follow the approved schedule and applicable standards.
Only authorized personnel may perform or approve calibration.
""",

    "16_material_handling.txt": """
DOCUMENT: Raw Material Handling Procedure
CATEGORY: Material Management
DOCUMENT_ID: SOP-016

PURPOSE:
Prevent material damage, contamination and identification errors.

PROCEDURE:
1. Verify material identification and part number.
2. Check incoming material quantity.
3. Inspect packaging for visible damage.
4. Store materials in designated locations.
5. Follow FIFO where applicable.
6. Maintain traceability during material movement.
7. Report damaged or unidentified material.

SAFETY:
Use approved lifting equipment for heavy materials.
Follow site material-handling rules.
""",

    "17_rejection_management.txt": """
DOCUMENT: Rejected Component Management
CATEGORY: Quality Control
DOCUMENT_ID: SOP-017

PURPOSE:
Prevent nonconforming products from entering the next production stage.

PROCEDURE:
1. Identify the rejected component.
2. Record the part number and defect description.
3. Segregate rejected material in the designated area.
4. Apply the required rejection identification.
5. Inform the quality department.
6. Record the quantity and production batch.
7. Obtain authorized disposition before further processing.

CONTROL:
Do not mix rejected and accepted components.
Only authorized personnel may approve rework or scrap decisions.
""",

    "18_emergency_stop_procedure.txt": """
DOCUMENT: Emergency Stop Procedure
CATEGORY: Industrial Safety
DOCUMENT_ID: SOP-018

PURPOSE:
Describe the response when an immediate machine hazard is identified.

PROCEDURE:
1. Press the emergency stop device when necessary to prevent harm.
2. Keep personnel away from the affected equipment.
3. Inform the shift supervisor immediately.
4. Notify maintenance and safety personnel.
5. Investigate the cause before restarting.
6. Reset the emergency stop only after authorization.
7. Record the incident.

IMPORTANT:
An emergency stop does not replace the approved energy isolation procedure.
Never bypass an emergency stop device.
""",

    "19_production_plan_vs_actual.txt": """
DOCUMENT: Production Plan versus Actual Monitoring
CATEGORY: Production Reporting
DOCUMENT_ID: SOP-019

PURPOSE:
Monitor production achievement by comparing planned and actual quantities.

REQUIRED DATA:
1. Production date.
2. Line number.
3. Shift.
4. Product or model.
5. Planned quantity.
6. Actual quantity.
7. Downtime and loss reasons.

CALCULATION:
Achievement Percentage = (Actual Quantity / Planned Quantity) * 100

REPORTING:
Record verified production quantities.
Investigate significant differences between plan and actual.
Classify production losses using approved reason categories.
Share the report with the responsible supervisor.
""",

    "20_housekeeping_5s.txt": """
DOCUMENT: Manufacturing Workplace Housekeeping
CATEGORY: Workplace Management
DOCUMENT_ID: SOP-020

PURPOSE:
Maintain an organized, clean and safe manufacturing workplace.

5S PRINCIPLES:
1. Sort: Remove unnecessary items.
2. Set in Order: Keep required tools in designated locations.
3. Shine: Clean machines and work areas.
4. Standardize: Follow established housekeeping practices.
5. Sustain: Maintain discipline through regular audits.

PROCEDURE:
Perform routine workplace checks.
Remove waste using designated disposal methods.
Keep emergency exits and walkways clear.
Report unsafe conditions to the supervisor.
Record housekeeping audit observations.
"""
}

# Generate the text files
for filename, content in documents.items():
    file_path = OUTPUT_DIR / filename
    file_path.write_text(content.strip() + "\n", encoding="utf-8")
    print(f"Created: {filename}")

print("\nSuccessfully generated", len(documents), "documents.")
