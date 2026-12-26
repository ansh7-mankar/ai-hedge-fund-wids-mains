# Week 2 — Fundamental Analyst: TCS

## 1. Annual report ingestion and chunking

Company: Tata Consultancy Services (TCS)  
Report: FY2025–26 Integrated Annual Report

The PDF was ingested using `week2/ingest.py`, generating 1,230 chunks. Each chunk preserves an ID, page number and extracted text.

Inspection of 10 random chunks showed:
- Page references were preserved.
- Tables sometimes lost their original column structure.
- Some headings and words contained spacing or extraction errors.
- Important financial figures and disclosures remained readable and retrievable.

## 2. Retrieval evaluation

Evaluation used 10 questions covering exact numerical facts, paraphrased questions, risks and outlook.

| Metric | BM25 | Dense |
|---|---:|---:|
| Hit@5 | 90.0% | 80.0% |
| MRR | 0.703 | 0.533 |
| Misses | 1 | 2 |

**Selected retriever: BM25.**

BM25 performed better on this evaluation set, likely because annual reports contain specific financial terminology, figures and phrases that keyword retrieval can match effectively.

Dense retrieval was implemented and passed its automated semantic retrieval test, but performed less well on this real-report evaluation.

BM25 missed the customer/counterparty risk question (expected page 194). Dense missed the renewable energy question (page 44) and the same risk question.

## 3. Fundamental Analyst

The analyst was successfully run using BM25.

- Six search-tool calls were completed.
- A structured `FundamentalReport` was generated.
- Stance: Bullish.
- Confidence: 0.80.
- Four strengths and three risks were produced.
- Automated citation-page checking passed.
- Output saved to `week2/outputs/TCS_bm25.json`.

## 4. Manual citation verification

Five claims were checked against the annual report:

- Revenue growth of 4.6% and five-year CAGR of 10.2%: verified.
- Operating margin of 25.0%, improving by 70 basis points: verified.
- Cash conversion of 105.9%: verified.
- Debt-equity ratio of 0.1× and debt service coverage ratios of 19.8× and 23.5×: verified.
- Cybersecurity, privacy, foreign-exchange and intellectual-property risks: partially verified. The cited page supports cybersecurity, information security, privacy and data protection, but does not establish every item in the model's claim.

Result: Four claims fully verified; one partially verified.

The automated citation checker verifies that cited pages were retrieved, not that every claim is factually correct. Manual PDF inspection is therefore necessary.

## 5. Improvement idea

Improve PDF table extraction and preserve table headers and column relationships during chunking. This could improve retrieval accuracy for financial figures and reduce incorrect interpretation of extracted data.