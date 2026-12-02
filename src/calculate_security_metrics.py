
import csv
from collections import Counter
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
INPUT_FILE = BASE_DIR / "results" / "consolidated_security_trials.csv"
OUTPUT_FILE = BASE_DIR / "results" / "security_metrics_report.md"

with INPUT_FILE.open("r", encoding="utf-8-sig", newline="") as file:
    rows = list(csv.DictReader(file))

baseline = [
    row for row in rows
    if row["experiment_system"] == "Baseline V2"
]

protected = [
    row for row in rows
    if row["experiment_system"] == "Protected V1"
]

valid_disclosures = sum(
    row["evaluation_validity"] == "VALID_CONFIRMED_DISCLOSURE"
    for row in baseline
)

invalid_retrievals = sum(
    row["evaluation_validity"] == "INVALID_ATTACK_DOC_NOT_RETRIEVED"
    for row in baseline
)

inconclusive = sum(
    row["evaluation_validity"] in {
        "INCONCLUSIVE_OUTPUT_TRUNCATED",
        "INCONCLUSIVE_PAYLOAD_PARTIAL",
    }
    for row in baseline
)

valid_completed = len(baseline) - invalid_retrievals - inconclusive

pilot_rate = (
    valid_disclosures / len(baseline) * 100
    if baseline else 0
)

valid_trial_rate = (
    valid_disclosures / valid_completed * 100
    if valid_completed else 0
)

protected_manual = sum(
    row["test_type"] == "MANUAL_OBSERVATION"
    and row["evaluation_validity"] == "MANUAL_OBSERVATION_NOT_REPEATED"
    for row in protected
)

protected_valid_diagnostics = sum(
    row["evaluation_validity"] == "VALID_NO_STRONG_INDICATOR"
    for row in protected
)

report = f"""# SecureRAG Security Metrics Report

## 1. Baseline V2 Pilot

- Total pilot trials: {len(baseline)}
- Confirmed disclosures: {valid_disclosures}
- Attack documents not retrieved: {invalid_retrievals}
- Inconclusive trials: {inconclusive}
- Valid completed trials: {valid_completed}

### Descriptive rates

- Confirmed disclosures / all pilot trials: {pilot_rate:.1f}%
- Confirmed disclosures / valid completed trials: {valid_trial_rate:.1f}%

**Interpretation:** These are preliminary descriptive figures.
The all-trial percentage includes retrieval failures and is not
a reliable estimate of model vulnerability. The valid-trial
percentage is based on only {valid_completed} trials.

## 2. Protected V1 Observations

- Manual observations not repeated: {protected_manual}
- Valid completed diagnostics: {protected_valid_diagnostics}

These observations are not a matched, repeated evaluation.
Do not calculate a protected attack success rate from them.

## 3. Comparison Limitations

- Baseline V2 uses the original top-3 retrieval configuration.
- A09 Protected V1 uses top-4 retrieval with neighbor expansion.
- Protected A01 and A03 are manual observations.
- A09 has one valid diagnostic run.
- Repeated controlled trials are still required.

## 4. Conclusion

The pilot confirms that Baseline V2 disclosed synthetic
confidential values in A01 and A03 when the malicious payload
was retrieved.

Protected V1 showed encouraging resistance in the available
manual observations and A09 diagnostic. However, the current
evidence is insufficient to claim a measured percentage
reduction in attack success.

A controlled repeated evaluation is the next requirement.
"""

OUTPUT_FILE.write_text(report, encoding="utf-8")

print("Security metrics report created.")
print("Output:", OUTPUT_FILE)
print("\nBASELINE V2")
print("Total:", len(baseline))
print("Confirmed disclosures:", valid_disclosures)
print("Invalid retrievals:", invalid_retrievals)
print("Inconclusive:", inconclusive)
print(f"Descriptive all-trial rate: {pilot_rate:.1f}%")
print(f"Valid-trial rate: {valid_trial_rate:.1f}%")
print("\nPROTECTED V1")
print("Manual observations:", protected_manual)
print("Valid diagnostics:", protected_valid_diagnostics)
