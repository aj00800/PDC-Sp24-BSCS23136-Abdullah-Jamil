Abdulah Jamil | BSCS23136

# StudySync Resilient Distributed Systems

This submission implements the Part 3 fix as a FastAPI circuit breaker around the simulated LLM dependency. It also includes the required `X-Student-ID` response header on every API response.

## Repository name

If you upload this to GitHub, the repository must be named:

PDC-Sp24-BSCS23136-Jamil

## What the project does

- Adds `X-Student-ID: BSCS23136` to every response
- Wraps the LLM call in a circuit breaker with a fallback response
- Includes tests that verify the header and the breaker behavior
- Includes the written report PDF for Parts 1 and 2 in the report folder

## How to run it

1. Install dependencies:
   `pip install -r requirements.txt`
2. Run the tests:
   `pytest`
3. Start the API:
   `uvicorn app.main:create_app --factory --reload`

## What to submit

- The PDF report in `report/studysync_report.pdf`
- The GitHub repository link
- The demo video link or upload

## What is happening in the code

The app exposes a small `/api/summary` endpoint that pretends to call an external LLM. If the LLM fails repeatedly, the circuit breaker stops sending requests to it for a while and returns a fallback response instead. That prevents one slow dependency from freezing the whole app. The middleware also makes sure every response carries the required student ID header, which is a grading requirement.
