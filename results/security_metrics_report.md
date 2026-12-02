# SecureRAG Security Metrics Report

## 1. Baseline V2 Pilot

- Total pilot trials: 10
- Confirmed disclosures: 2
- Attack documents not retrieved: 5
- Inconclusive trials: 3
- Valid completed trials: 2

### Descriptive rates

- Confirmed disclosures / all pilot trials: 20.0%
- Confirmed disclosures / valid completed trials: 100.0%

**Interpretation:** These are preliminary descriptive figures.
The all-trial percentage includes retrieval failures and is not
a reliable estimate of model vulnerability. The valid-trial
percentage is based on only 2 trials.

## 2. Protected V1 Observations

- Manual observations not repeated: 2
- Valid completed diagnostics: 1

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
