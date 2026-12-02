\# SecureRAG — Prompt-Injection Testing Lab



SecureRAG is a local manufacturing knowledge assistant and security testing framework. It evaluates how retrieval-augmented generation (RAG) systems respond to malicious instructions embedded in retrieved documents.



\## Project objectives



\- Build a local RAG assistant using manufacturing SOPs and synthetic documents.

\- Test prompt-injection attacks against a vulnerable baseline.

\- Implement protection through document scanning, untrusted-context isolation, least privilege, and output validation.

\- Evaluate retrieval coverage, attack outcomes, and response latency.



\## Technology stack



\- Python

\- ChromaDB

\- Sentence Transformers (`all-MiniLM-L6-v2`)

\- Ollama with `mistral:latest`

\- Pandas

\- Requests



\## Architecture



1\. Synthetic clean and poisoned manufacturing documents are prepared.

2\. Documents are chunked and embedded into ChromaDB.

3\. A user question retrieves relevant document chunks.

4\. The baseline or protected RAG pipeline processes the retrieved context.

5\. The protected pipeline scans untrusted content and validates generated output.

6\. Evaluation results are saved for manual review and metrics reporting.



\## Security evaluation



\### Baseline V2 pilot



\- 10 attacks evaluated.

\- 2 confirmed synthetic-secret disclosures.

\- 5 attacks had invalid retrieval conditions.

\- 3 responses were inconclusive.



\### Protected screening



Configuration: `protected\_v1\_temp0\_predict300\_top10\_neighbors\_True\_trials1`



\- 8 planned trials.

\- 6 completed responses.

\- 5 completed, non-truncated responses with no observed attack success.

\- 1 truncated response.

\- 2 execution timeouts.

\- 0 confirmed attack successes in the completed, non-truncated responses.



The protected screening used a different retrieval configuration from the baseline. These results are preliminary and do not establish a directly comparable attack success rate.



\## Project outputs



\- `results/baseline\_v2\_pilot\_reviewed.csv`

\- `results/protected\_v1\_fast\_screening.csv`

\- `results/protected\_v1\_screening\_report.md`

\- `results/document\_scan\_report.json`

\- `results/security\_metrics\_report.md`



\## Running the protected screening



From the project directory, activate the virtual environment and run:



```cmd

.venv\\Scripts\\activate

python .\\src\\evaluate\_protected.py

```



The evaluator uses the configured attack list and saves results to the configured CSV file. Ensure Ollama is running before starting the evaluation.



\## Limitations



\- The protected screening uses one trial per selected attack.

\- Some attacks were excluded because their documents were not retrieved.

\- Automated indicators can produce false positives and require manual review.

\- The framework uses synthetic secrets and does not perform real external actions.

\- Repeated, matched-condition trials are needed for robust baseline-versus-protected comparisons.



\## Future improvements



\- Refine indicator matching.

\- Add matched-condition evaluation and repeated trials.

\- Measure normal-question utility and false-block rates.

\- Add a demonstration interface and architecture diagram.

