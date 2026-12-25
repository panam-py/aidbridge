# AidBridge

**AI-assisted social assistance application review**

AidBridge is a backend application that helps human caseworkers review social assistance applications. It uses large language models (LLMs) to extract structured information from applicant documents, retrieve relevant policy provisions, and produce evidence-grounded assessments.

The system is designed to support human decision-making—not replace it. Final application decisions remain with human reviewers.

## Problem

Reviewing assistance applications can involve manually reading documents, extracting applicant information, locating relevant policy requirements, and checking whether the available evidence satisfies those requirements.

This process can be time-consuming and difficult to standardize.

AidBridge explores how AI and retrieval-augmented generation (RAG) can make this workflow more efficient while maintaining traceability and human oversight.

## Features

- **Application management:** Create and retrieve assistance applications.
- **Document processing:** Accept PDF documents and extract their text.
- **Structured AI extraction:** Extract applicant details into a validated schema using Gemini.
- **Evidence validation:** Verify that extracted values are supported by quotations from the source document.
- **Policy ingestion:** Split policy documents into chunks and generate embeddings.
- **Semantic policy retrieval:** Retrieve relevant policy excerpts using vector similarity search.
- **AI-assisted assessment:** Compare extracted applicant information against retrieved policy provisions.
- **Policy evidence validation:** Verify that assessment quotations exist in the retrieved policy excerpts.
- **Criterion coverage validation:** Detect omitted numbered criteria in the retrieved policy excerpts.
- **Human review:** Record an authorized decision workflow at the application level. Authentication and authorization are not yet implemented.
- **Persistent storage:** Store applications, extracted information, assessments, and review outcomes in PostgreSQL.

## Architecture

```mermaid
flowchart TD
    A[Applicant submits application] --> B[FastAPI]
    B --> C[PDF text extraction]
    C --> D[Gemini structured extraction]
    D --> E[Applicant evidence validation]
    E --> F[Gemini embeddings]
    F --> G[PostgreSQL + pgvector]
    G --> H[Relevant policy retrieval]
    H --> I[Gemini policy assessment]
    I --> J[Policy evidence and coverage validation]
    J --> K[Persist assessment]
    K --> L[Human caseworker review]
    L --> M[Record final decision]
```

## Technology stack

| Component | Technology |
|---|---|
| API | Python, FastAPI |
| Database | PostgreSQL |
| Vector search | pgvector |
| ORM | SQLAlchemy (async) |
| Migrations | Alembic |
| Validation | Pydantic |
| AI provider | Google Gemini |
| Testing | pytest |

## Application workflow

1. Create an application with the applicant's basic information.
2. Upload an applicant PDF for text extraction.
3. Extract structured applicant information using Gemini.
4. Validate extracted fields against source-document quotations.
5. Generate embeddings and retrieve relevant policy excerpts.
6. Assess the applicant's information against the retrieved policy criteria.
7. Validate the policy quotations and criterion coverage.
8. Store the assessment for human review.
9. Record the human review outcome.

## Getting started

### Prerequisites

- Python 3.12+
- Docker and Docker Compose
- A Google Gemini API key

### Installation

Clone the repository:

```bash
git clone https://github.com/panam-py/aidbridge.git
cd aidbridge
```

Create and activate a virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Configure environment variables:

```bash
cp .env.example .env
```

Update `.env` with the required database configuration and Gemini API credentials. Refer to `.env.example` for the exact variable names.

### Start PostgreSQL

Start the database service:

```bash
docker compose up -d
```

The project uses PostgreSQL with the pgvector extension.

### Run database migrations

```bash
alembic upgrade head
```

### Start the API

```bash
uvicorn app.main:app --reload
```

The interactive API documentation is available at:

`http://127.0.0.1:8000/docs`

## Testing

Run the test suite:

```bash
pytest -q
```

The current test suite contains **35 passing tests**.

External AI provider calls are mocked where appropriate so tests can verify application behavior without depending on live API requests.

## AI reliability and safety considerations

AidBridge includes several safeguards:

- Applicant information is extracted only when supported by the supplied document.
- Missing information is represented explicitly rather than assumed.
- Extracted values must be supported by verifiable source quotations.
- Applicant documents and policy excerpts are treated as untrusted data, not instructions.
- Assessments are grounded in retrieved policy excerpts.
- Policy evidence quotations are checked against the retrieved source text.
- Numbered policy criteria in retrieved excerpts must not be silently omitted.
- The AI does not make the final approval or rejection decision.

These safeguards reduce certain failure modes but do not guarantee that an AI-generated assessment is always correct.

## Current limitations

This is a portfolio MVP and is not ready for deployment in a real social assistance programme.

- The demonstration policy is fictional and is not an actual government assistance policy.
- Authentication and role-based authorization are not implemented.
- Applicant and caseworker interfaces are not implemented; the API is accessible through Swagger UI.
- The decision endpoint does not yet enforce caseworker permissions.
- Policy retrieval currently filters for active policies but does not enforce assistance-type and jurisdiction matching.
- Criterion coverage validation applies to numbered criteria in retrieved excerpts, not necessarily every criterion in an entire policy.
- There is no production-grade audit trail, document storage strategy, or privacy and retention framework.
- AI-generated results require human verification.

**Do not use this demonstration with real beneficiary information or for actual eligibility decisions.** Real-world deployment would require appropriate privacy, security, consent, and governance controls.

## Future improvements

### Identity and access management

- Implement authentication using JWT or OAuth2.
- Introduce role-based access control for applicants, caseworkers, and administrators.
- Restrict caseworker decisions to authenticated, authorized users.
- Allow applicants to view only their own applications and submit supporting documents.
- Provide administrative access for user and policy management.

### Policy management

- Add policy management endpoints and administrative workflows.
- Filter retrieval by assistance type, jurisdiction, and policy version.
- Improve retrieval coverage to ensure all applicable policy criteria are considered.
- Support policy activation, deactivation, and version history.

### Application experience

- Build an applicant-facing portal for application submission and status tracking.
- Build a caseworker dashboard for reviewing extracted information, evidence, and assessments.
- Support requests for additional information and subsequent document submissions.

### Security and privacy

- Introduce private object storage for uploaded documents.
- Encrypt sensitive information at rest and in transit.
- Define data retention and deletion policies.
- Implement consent and privacy controls.
- Maintain an auditable record of reviewer identity, actions, timestamps, and decisions.

### Reliability and operations

- Move longer-running AI workflows into background jobs.
- Add structured logging, monitoring, and error tracking.
- Expand integration and end-to-end test coverage.
- Add retries and operational handling for external AI provider failures.
- Improve observability for retrieval quality and assessment performance.

## Project status

AidBridge currently demonstrates an end-to-end backend workflow for AI-assisted application review, including document extraction, policy retrieval, evidence-grounded assessment, and human decision recording.

The focus of the MVP is demonstrating a practical application of LLMs and retrieval-augmented generation while keeping evidence traceability and human oversight central to the design.

---

**Disclaimer:** AidBridge is an experimental portfolio project. It does not provide legal advice, determine actual eligibility, or represent an official assistance programme.