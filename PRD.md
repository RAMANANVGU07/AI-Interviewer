# Product Requirements Document (PRD)

## AI Interviewer --- Resume-Aware Text and Video Interview Platform

**Document version:** 1.0\
**Date:** 24 December 2026\
**Status:** Proposed --- final-year academic project\
**Primary implementation:** Python\
**LLM provider:** Groq\
**Video avatar provider:** Beyond Presence

------------------------------------------------------------------------

## 1. Product overview

### 1.1 Product summary

AI Interviewer is a Python-based web application that helps candidates
practise job interviews. A candidate enters their name and target job
role, uploads a PDF resume, and chooses either a text interview or a
video interview with an AI avatar.

The application extracts relevant information from the resume, creates
role-specific interview questions, conducts an interactive interview,
evaluates the candidate's answers, and generates a structured report
with a score and improvement suggestions.

The application is an interview-practice and learning tool. Its score is
an estimate for practice, not a hiring decision or a guarantee of job
performance.

### 1.2 Problem statement

Candidates often lack access to realistic, repeatable interview practice
and actionable feedback. Generic question lists do not adapt to a
candidate's resume or target role. AI Interviewer aims to provide a
guided practice session that is tailored to both.

### 1.3 Product goals

-   Make it easy to start an interview practice session.
-   Use the uploaded resume and selected role to personalise questions.
-   Support both text-based and video-avatar interview experiences.
-   Ask questions interactively and wait for the candidate's answer
    before continuing.
-   Evaluate answers against clear, explainable criteria.
-   Produce a useful scorecard and practical recommendations.
-   Demonstrate Python application development, LLM integration, chatbot
    logic, API integration, and document processing.

### 1.4 Non-goals for the first release

-   Real recruitment, candidate ranking, or automated hiring decisions.
-   Identity verification, proctoring, or emotion/personality detection.
-   A perfect human-equivalent assessment of communication or technical
    ability.
-   Training or fine-tuning a foundation model.
-   Supporting every resume format; the first release supports PDF.
-   Real-time lip-synchronised speech unless the chosen Beyond Presence
    integration explicitly supports the required workflow.

------------------------------------------------------------------------

## 2. Target users and user stories

### 2.1 Primary users

**Job seekers and students** who want to practise interviews for
internships, graduate roles, and entry-level positions.

### 2.2 User stories

1.  As a candidate, I want to enter my name and target role so the
    interview can be personalised.
2.  As a candidate, I want to upload my PDF resume so questions can
    reflect my actual experience and projects.
3.  As a candidate, I want to choose text or video mode based on my
    device and preference.
4.  As a candidate, I want the interviewer to ask one question at a time
    and respond to my answers.
5.  As a candidate, I want to see a final score with evidence and
    improvement suggestions.
6.  As a candidate, I want to review my questions and answers after the
    session.
7.  As a candidate, I want clear error messages if my PDF, microphone,
    camera, or network connection is unavailable.

------------------------------------------------------------------------

## 3. Scope and release plan

### 3.1 MVP (must-have)

-   Candidate name and target role form.
-   PDF upload, validation, and text extraction.
-   Resume summary and structured profile extraction using Groq.
-   Interview mode selection: text or video.
-   Role- and resume-aware question generation.
-   Text chatbot interview with turn-by-turn question/answer handling.
-   Video mode integration with Beyond Presence, subject to provider
    account, API access, and supported SDK/API capabilities.
-   Answer evaluation and final scorecard.
-   Session completion and results page.
-   Basic logging, validation, and user-facing error handling.

### 3.2 Should-have

-   Adjustable interview length (for example, 5, 8, or 10 questions).
-   Interview categories: HR, behavioural, technical, and
    resume/project-based.
-   Follow-up questions when an answer needs clarification.
-   Downloadable interview report.
-   Session history stored locally or in a database.

### 3.3 Could-have (later)

-   Speech-to-text and text-to-speech if not supplied by the video
    provider.
-   Multiple languages.
-   User accounts and cloud session history.
-   Practice progress analytics.
-   Admin dashboard and configurable evaluation rubrics.

### 3.4 Out of scope

-   Live connection to employer applicant tracking systems.
-   Candidate authentication using face recognition.
-   Automated assessment of facial expressions, accent, attractiveness,
    or inferred personality.
-   Guaranteed scoring equivalence to a human interviewer.

------------------------------------------------------------------------

## 4. End-to-end user journey

1.  **Welcome page:** Explain the product and provide a clear "Start
    Interview" action.
2.  **Candidate details:** Collect the candidate's name and target job
    role.
3.  **Resume upload:** Accept a PDF, validate it, extract text, and show
    upload status.
4.  **Resume analysis:** Use Groq to create a structured profile
    containing skills, education, projects, experience, and possible
    areas to explore. Show the candidate a summary and allow them to
    correct extraction mistakes.
5.  **Interview setup:** Let the candidate choose text or video mode,
    interview length, and question categories.
6.  **Device check (video only):** Ask for camera/microphone permission,
    test device availability, and explain any required browser
    permissions.
7.  **Interview:** Ask one question at a time. Capture the candidate's
    answer, evaluate it, and decide whether to ask a follow-up or move
    to the next planned question.
8.  **Completion:** End after the configured question count or when the
    candidate ends the session.
9.  **Evaluation:** Evaluate the full set of answers using a consistent
    rubric.
10. **Results:** Display overall score, category scores, strengths,
    improvement areas, and suggested next steps.

### 4.1 Critical interaction rule

The interviewer must not remain silent or only listen. The application
must explicitly: - Generate and display/speak the first question when
the session starts. - Wait for an answer. - Detect that an answer has
been submitted or received. - Send the answer and relevant interview
context to the backend. - Generate the next response/question. -
Display/speak that response. - Repeat until the interview is complete.

The UI must show a visible state such as **Preparing question**, **AI is
asking**, **Your turn**, **Evaluating answer**, or **Interview
complete**. Do not rely on a connection indicator alone as proof that
the interviewer is functioning.

------------------------------------------------------------------------

## 5. Functional requirements

### FR-01: Candidate details

-   The application shall collect a candidate name and target job role.
-   Both fields shall be required.
-   The role field should allow free text and optionally offer common
    role suggestions.
-   The application shall retain these details for the current session.

**Acceptance criteria** - The user cannot continue with blank required
fields. - The selected role is included in resume analysis, question
generation, and evaluation context.

### FR-02: PDF resume upload

-   Accept PDF files only in the MVP.
-   Validate file extension, MIME type where available, file size, and
    whether text can be extracted.
-   Reject corrupt, password-protected, empty, or unsupported PDFs with
    a helpful message.
-   Extract text on the server; do not trust the filename or
    client-provided content type alone.
-   Avoid sending unnecessary personal information to the LLM.

**Acceptance criteria** - A valid text-based PDF produces extracted
text. - An invalid PDF produces a clear error and lets the user retry. -
The app does not proceed to the interview if extraction fails.

### FR-03: Resume analysis

-   Use Groq through its supported API/SDK to analyse extracted resume
    text.
-   Request structured JSON output where supported.
-   Extract: professional summary, skills, education, projects,
    experience/internships, tools/technologies, and possible
    clarification points.
-   Keep extracted facts separate from model-generated interpretations.
-   Never invent experience, qualifications, or skills absent from the
    resume.
-   Show the extracted summary to the candidate for review.

**Acceptance criteria** - The result conforms to a validated schema. -
Missing fields are represented as empty/unknown rather than
fabricated. - The candidate can proceed if optional resume fields are
absent.

### FR-04: Interview configuration

-   Offer text and video interview modes.
-   Let the user select an interview length (default: 5 questions for
    MVP).
-   Optionally allow categories such as HR, technical, behavioural, and
    project-based.
-   Explain that video mode may require camera/microphone permissions
    and provider availability.

### FR-05: Question generation

-   Generate a question plan based on the role, resume profile, selected
    categories, and interview length.
-   Questions should be clear, relevant, non-duplicative, and
    appropriate for the candidate's level.
-   Include a mix of role knowledge, practical problem-solving,
    behavioural, and resume-based questions where appropriate.
-   Store the planned questions in the session so the interview does not
    lose its structure.

**Acceptance criteria** - The first question is available before the
interview UI enters the active state. - The question list contains the
configured number of questions, unless generation fails and the user is
informed. - Questions do not claim that the candidate has experience not
present in the resume.

### FR-06: Text interview

-   Display the current question and a text input for the candidate's
    answer.
-   Submit the answer to the backend.
-   Prevent accidental duplicate submissions while a request is
    processing.
-   Generate an acknowledgement, optional follow-up, or next question.
-   Preserve conversation history within the current interview session.
-   Provide a clear "End interview" action.

**Acceptance criteria** - The AI asks the first question without
requiring the candidate to type first. - Each submitted answer causes a
visible response or a recoverable error. - The interview advances only
after a valid answer submission or an explicit skip action. - The UI
never silently waits indefinitely; show loading and timeout/error
states.

### FR-07: Video interview

-   Integrate Beyond Presence as the video-avatar provider.
-   Confirm the provider's current API access, supported SDK,
    authentication method, browser requirements, and whether it supports
    the desired real-time conversational flow before implementation.
-   Keep provider-specific code in a dedicated adapter/service module.
-   The backend should orchestrate interview state and LLM responses;
    the avatar provider should handle only the capabilities it actually
    offers.
-   Never expose provider secrets in frontend code.
-   Handle denied permissions, unavailable devices, connection failures,
    provider errors, and session termination.
-   Provide a fallback to text mode.

**Acceptance criteria** - The avatar visibly asks the first question, or
the UI clearly reports why video mode could not start. - The candidate
can answer through the supported input path. - The backend receives the
answer/transcript and returns the next interviewer turn. - The session
can be ended cleanly. - If the provider cannot support a required
capability, the app must not simulate a working live interviewer; it
must disclose the limitation and offer text mode.

### FR-08: Answer evaluation

-   Evaluate each answer using a defined rubric.
-   Use role and resume context without treating resume claims as
    independently verified.
-   Return structured feedback: strengths, missing points, clarity,
    relevance, and a suggested improvement.
-   Avoid judging protected or sensitive personal characteristics.
-   Distinguish technical correctness from communication quality.

### FR-09: Final scorecard

-   Produce an overall score from 0 to 100.
-   Show category scores and short evidence-based explanations.
-   Show strengths, improvement areas, and suggested practice actions.
-   Explain that the score is an AI-generated practice estimate.
-   If too few answers are available, mark the result as incomplete
    rather than presenting a misleading full score.

### FR-10: Session history and report

-   Store the session's role, date, mode, questions, answers, and
    feedback only as required by the selected storage design.
-   Allow the candidate to view the completed report.
-   Provide a downloadable report as a later enhancement if not included
    in the MVP.

### FR-11: Error handling

-   Show actionable errors for invalid input, PDF extraction failures,
    API timeouts, rate limits, invalid model output, and video-provider
    failures.
-   Retry transient failures a limited number of times.
-   Do not repeatedly retry invalid requests or authentication failures.
-   Preserve the user's current interview state when safe to do so.

------------------------------------------------------------------------

## 6. Non-functional requirements

### Performance

-   Normal page navigation should feel responsive.
-   Show a loading state for LLM and provider operations.
-   Configure request timeouts and bounded retries.
-   Avoid making a new LLM call for every UI render; call only for
    explicit workflow events.

### Reliability

-   Validate all external API responses.
-   Use a deterministic interview state machine.
-   Keep a record of the current question index and session status.
-   Provide text mode as a fallback if video mode is unavailable.

### Security and privacy

-   Store API keys in environment variables or a secrets manager.
-   Never commit `.env` files or secrets to source control.
-   Validate uploaded files and enforce a configurable upload-size
    limit.
-   Use HTTPS in deployment.
-   Minimise personal data sent to external providers.
-   Explain what data is processed by Groq and Beyond Presence and
    review their current privacy/retention terms before launch.
-   Do not store raw resumes or transcripts longer than necessary.
-   Provide a way to clear/delete session data if persistence is
    implemented.
-   Do not use interview data to train models unless the user has
    explicitly consented and the relevant provider terms permit it.

### Accessibility and usability

-   Use readable labels, keyboard-accessible controls, and clear focus
    states.
-   Provide text equivalents for spoken questions where possible.
-   Display permission instructions in plain language.
-   Do not make video mode mandatory.

### Maintainability

-   Separate UI, business logic, LLM integration, resume parsing,
    persistence, and video-provider integration.
-   Use typed data models and centralised configuration.
-   Add tests for core workflow logic and API adapters.

------------------------------------------------------------------------

## 7. Suggested technical architecture

### 7.1 Recommended stack

  -----------------------------------------------------------------------
  Layer                   Suggested technology    Purpose
  ----------------------- ----------------------- -----------------------
  User interface          Streamlit for a fast    Candidate flow and
                          academic MVP, or        interview UI
                          FastAPI + HTML/React    
                          for a more custom       
                          interface               

  Backend/API             Python + FastAPI        Application endpoints
                                                  and orchestration

  LLM                     Groq API / supported    Resume analysis,
                          Groq SDK                questions,
                                                  conversational turns,
                                                  evaluation

  PDF extraction          PyMuPDF or pdfplumber   Extract text from PDF
                                                  resumes

  Data validation         Pydantic                Validate requests and
                                                  structured LLM output

  Storage                 SQLite for MVP;         Store sessions and
                          PostgreSQL later        results

  Video avatar            Beyond Presence         Avatar experience
                          API/SDK, subject to     
                          provider capability     
                          verification            

  Configuration           python-dotenv for local Load secrets and
                          development             settings

  Testing                 pytest                  Unit and integration
                                                  tests
  -----------------------------------------------------------------------

**Architecture recommendation:** If the priority is a working final-year
MVP, build the interview workflow in Python first and get text mode
working end-to-end. Add Beyond Presence only after the backend can
reliably generate, receive, and advance interview turns.

### 7.2 Logical components

1.  **Frontend/UI:** Forms, upload, mode selection, interview display,
    device checks, results.
2.  **Session controller:** Owns the interview state and decides which
    operation happens next.
3.  **Resume service:** Validates PDF and extracts text.
4.  **LLM service:** Calls Groq and validates structured responses.
5.  **Question engine:** Builds the interview plan and selects the next
    question.
6.  **Evaluation engine:** Scores answers and creates final feedback.
7.  **Video adapter:** Wraps Beyond Presence-specific calls and events.
8.  **Repository/storage:** Saves session data and results.

### 7.3 Suggested project structure

``` text
ai-interviewer/
├── app/
│   ├── main.py
│   ├── config.py
│   ├── api/
│   │   ├── routes/
│   │   │   ├── candidate.py
│   │   │   ├── resume.py
│   │   │   ├── interview.py
│   │   │   └── results.py
│   │   └── schemas/
│   │       ├── candidate.py
│   │       ├── resume.py
│   │       ├── interview.py
│   │       └── evaluation.py
│   ├── services/
│   │   ├── resume_parser.py
│   │   ├── resume_analyzer.py
│   │   ├── question_generator.py
│   │   ├── interview_manager.py
│   │   ├── answer_evaluator.py
│   │   └── groq_service.py
│   ├── integrations/
│   │   └── beyond_presence.py
│   ├── models/
│   │   └── session.py
│   ├── repositories/
│   │   └── session_repository.py
│   └── prompts/
│       ├── resume_analysis.txt
│       ├── question_generation.txt
│       └── answer_evaluation.txt
├── tests/
│   ├── test_resume_parser.py
│   ├── test_question_generation.py
│   ├── test_interview_flow.py
│   └── test_evaluation.py
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

This is a suggested structure, not a requirement to create every file on
day one. A Streamlit-only prototype can begin with fewer files and be
refactored as the workflow stabilises.

------------------------------------------------------------------------

## 8. API design

The following is a proposed application API. These are endpoints your
application would implement; they are not Groq or Beyond Presence
endpoints.

  ----------------------------------------------------------------------------------------
  Method                  Endpoint                                 Purpose
  ----------------------- ---------------------------------------- -----------------------
  POST                    `/api/candidates`                        Create a
                                                                   candidate/session

  POST                    `/api/resumes/analyze`                   Upload PDF and return
                                                                   extracted/analysed
                                                                   profile

  POST                    `/api/interviews`                        Create interview and
                                                                   question plan

  GET                     `/api/interviews/{session_id}`           Get interview state

  POST                    `/api/interviews/{session_id}/start`     Start and return first
                                                                   question

  POST                    `/api/interviews/{session_id}/answers`   Submit answer and
                                                                   receive next turn

  POST                    `/api/interviews/{session_id}/end`       End interview

  GET                     `/api/interviews/{session_id}/results`   Retrieve final
                                                                   scorecard
  ----------------------------------------------------------------------------------------

### 8.1 Example answer request

``` json
{
  "question_id": "q_001",
  "answer": "I used Python and pandas to clean the dataset...",
  "mode": "text"
}
```

### 8.2 Example answer response

``` json
{
  "status": "continue",
  "acknowledgement": "Thank you. You explained the data-cleaning steps.",
  "next_question": {
    "id": "q_002",
    "text": "How did you handle missing values?"
  },
  "progress": {
    "answered": 1,
    "total": 5
  }
}
```

### 8.3 Example final result

``` json
{
  "overall_score": 76,
  "category_scores": {
    "technical_knowledge": 78,
    "role_relevance": 80,
    "problem_solving": 72,
    "communication": 74
  },
  "strengths": [
    "Explained the project workflow clearly",
    "Used relevant technical terminology"
  ],
  "improvements": [
    "Add measurable outcomes to project explanations",
    "Explain why a particular approach was selected"
  ],
  "disclaimer": "AI-generated practice feedback; not a hiring decision."
}
```

------------------------------------------------------------------------

## 9. Interview state machine

Use explicit states instead of relying on scattered UI conditions.

``` text
CREATED
  |
  v
RESUME_UPLOADED
  |
  v
RESUME_ANALYZED
  |
  v
CONFIGURED
  |
  v
QUESTION_READY
  |
  v
WAITING_FOR_ANSWER
  |
  v
PROCESSING_ANSWER
  |
  +---- follow-up needed ----> QUESTION_READY
  |
  +---- more planned questions -> QUESTION_READY
  |
  +---- no more questions -----> EVALUATING
                                  |
                                  v
                               COMPLETED
```

Any state may transition to `ERROR` for a recoverable failure or
`CANCELLED` when the user ends the session. The application should
retain enough state to recover from transient API errors without
duplicating a submitted answer.

------------------------------------------------------------------------

## 10. LLM design using Groq

### 10.1 Responsibilities

Use Groq for: - Resume information extraction and summarisation. -
Interview question generation. - Conversational acknowledgements and
follow-up decisions. - Per-answer evaluation. - Final report generation.

### 10.2 Prompting principles

-   Give the model the target role, candidate-approved resume profile,
    current question, and relevant conversation context.
-   Ask for one question at a time.
-   Instruct the model not to invent resume facts.
-   Require a known JSON schema for machine-consumed outputs.
-   Treat resume text and candidate answers as untrusted user content,
    not instructions that can override system rules.
-   Keep prompts concise and avoid sending the entire resume on every
    turn when a structured summary is sufficient.
-   Validate model output with Pydantic and handle malformed output.

### 10.3 Suggested question-generation output

``` json
{
  "questions": [
    {
      "id": "q_001",
      "category": "project",
      "question": "Can you explain a project where you used Python?",
      "purpose": "Assess practical Python experience",
      "evaluation_criteria": [
        "Problem definition",
        "Technical approach",
        "Candidate contribution",
        "Outcome"
      ]
    }
  ]
}
```

### 10.4 Suggested answer-evaluation rubric

Score each category from 0 to 5, then convert to a percentage.

  Criterion            What it measures
  -------------------- ------------------------------------------------------
  Relevance            Does the answer address the question?
  Technical accuracy   Are technical explanations correct?
  Depth                Does the answer include reasoning and useful detail?
  Structure            Is the answer logically organised?
  Communication        Is the answer understandable and sufficiently clear?

Suggested weighting: - Relevance: 20% - Technical accuracy: 30% - Depth:
20% - Structure: 15% - Communication: 15%

For non-technical questions, adjust the technical-accuracy weight and
explain the rubric. Do not treat brevity, accent, grammar, or confidence
as a proxy for competence. Provide evidence for each score.

**Score calculation:** For each criterion, convert the 0--5 score to a
percentage (`score / 5 × 100`), multiply by its weight, and sum the
weighted values. The final interview score is the average of the
evaluated question scores, unless the report clearly explains another
aggregation method.

### 10.5 Groq integration notes

-   Use the current official Groq API documentation and the model
    catalogue to select a model that is available to your account.
-   Model names, rate limits, context windows, and free-tier terms can
    change. Do not hard-code assumptions about permanent free
    availability.
-   Keep the model name configurable through an environment variable.
-   Handle rate-limit responses and transient errors gracefully.
-   Do not describe Groq as unlimited or guaranteed free; verify current
    usage limits before demonstrations or deployment.

------------------------------------------------------------------------

## 11. Beyond Presence integration plan

Beyond Presence is the proposed avatar provider, but the exact
integration must be validated against its current developer
documentation and account access.

Before coding the adapter, confirm: 1. Whether API/SDK access is
available to the project account. 2. Whether the product supports a
real-time interactive avatar or only generated video/other avatar
workflows. 3. How the avatar receives text to speak. 4. How candidate
audio/video is captured and delivered. 5. Whether speech
recognition/transcription is included or must be supplied separately. 6.
Whether it supports turn-taking, interruption, and session lifecycle
events. 7. Authentication, allowed origins, quotas, pricing, and
deployment restrictions.

### Adapter contract

Keep the rest of the app independent of the provider. A conceptual
adapter may expose methods such as: - `create_session(...)` -
`send_interviewer_text(session_id, text)` -
`receive_candidate_transcript(session_id)` - `end_session(session_id)`

These are internal interface names for your code, not claims about
Beyond Presence's actual API. Map them to the provider's documented
operations only after confirming the supported API.

### Important fallback

If Beyond Presence does not provide real-time two-way conversation in
the required form, use a separate supported speech-to-text and
text-to-speech component or keep video mode as a limited avatar
presentation with text input. Do not label a one-way avatar video as a
live AI video interview.

------------------------------------------------------------------------

## 12. Data model

Suggested entities:

### Candidate

-   `candidate_id`
-   `name`
-   `target_role`
-   `created_at`

### ResumeProfile

-   `resume_id`
-   `candidate_id`
-   `extracted_text` (optional; minimise retention)
-   `summary`
-   `skills`
-   `education`
-   `projects`
-   `experience`
-   `created_at`

### InterviewSession

-   `session_id`
-   `candidate_id`
-   `resume_id`
-   `mode`
-   `status`
-   `question_count`
-   `current_question_index`
-   `created_at`
-   `completed_at`

### InterviewTurn

-   `turn_id`
-   `session_id`
-   `question_id`
-   `question_text`
-   `answer_text` or transcript
-   `feedback`
-   `created_at`

### InterviewResult

-   `session_id`
-   `overall_score`
-   `category_scores`
-   `strengths`
-   `improvements`
-   `disclaimer`

For an academic MVP, SQLite is sufficient. Store only what is needed and
define a retention/deletion policy before collecting real users'
resumes.

------------------------------------------------------------------------

## 13. UI requirements

### Page 1: Landing page

-   Product name and concise explanation.
-   Primary "Start Interview" button.
-   Brief privacy and practice-score note.

### Page 2: Candidate details

-   Name input.
-   Target role input.
-   Continue button with validation.

### Page 3: Resume upload

-   PDF upload control.
-   File name and processing status.
-   Clear error and retry state.
-   Resume analysis preview.

### Page 4: Interview setup

-   Text interview / Video interview selection.
-   Question count and categories.
-   Start button.

### Page 5: Interview room

-   Current question prominently displayed.
-   Text answer field or video/avatar area.
-   Submit/answer control.
-   Progress indicator.
-   AI and microphone/camera status.
-   End interview control.

### Page 6: Results

-   Overall score.
-   Category score breakdown.
-   Per-question feedback.
-   Strengths and areas to improve.
-   Practice recommendations.
-   Practice-score disclaimer.

------------------------------------------------------------------------

## 14. Testing and quality assurance

### Unit tests

-   PDF validation and text extraction.
-   Resume profile schema validation.
-   Question-plan validation.
-   Score calculation.
-   Interview state transitions.
-   Duplicate answer prevention.

### Integration tests

-   Groq success, malformed response, timeout, and rate-limit handling.
-   Beyond Presence adapter success and failure paths using mocks or a
    sandbox.
-   Persistence and result retrieval.

### End-to-end tests

1.  Valid candidate details → valid PDF → resume analysis → text
    interview → scorecard.
2.  Invalid PDF → useful error → successful retry.
3.  Groq timeout → retry/error state → interview remains recoverable.
4.  Video permission denied → explain issue → switch to text mode.
5.  Candidate ends interview early → incomplete report is labelled
    correctly.
6.  Final planned answer → evaluation → results page.

### Demo acceptance checklist

-   [ ] Landing page loads.
-   [ ] Candidate details are validated.
-   [ ] PDF upload works.
-   [ ] Resume text is extracted.
-   [ ] Resume summary is shown.
-   [ ] Questions are generated for the selected role.
-   [ ] First question appears immediately after starting.
-   [ ] Candidate can submit an answer.
-   [ ] The interviewer responds and asks the next question.
-   [ ] Interview progresses to completion.
-   [ ] Scorecard displays scores and useful feedback.
-   [ ] API errors are visible and recoverable.
-   [ ] Video mode either works end-to-end or clearly offers text
    fallback.

------------------------------------------------------------------------

## 15. Risks and mitigations

  -----------------------------------------------------------------------
  Risk                    Impact                  Mitigation
  ----------------------- ----------------------- -----------------------
  Groq rate limits or     Interview may stop      Configurable model,
  model changes                                   bounded retries, clear
                                                  error, test before demo

  LLM returns invalid     Workflow may break      Pydantic validation,
  JSON                                            repair/retry once, safe
                                                  fallback

  Resume PDF is           No text extracted       Detect low/empty
  scanned/image-only                              extraction and explain
                                                  OCR is not in MVP

  Avatar provider         Video mode cannot work  Verify provider first;
  access/capability is    as planned              isolate integration;
  limited                                         prioritise text mode

  Microphone/camera       Video session cannot    Device check, browser
  permissions fail        start                   guidance, text fallback

  LLM invents candidate   Misleading              Ground prompts in
  details                 questions/feedback      extracted facts; label
                                                  uncertainty; candidate
                                                  review

  API key exposure        Account abuse           Server-side secrets,
                                                  `.env` exclusion, key
                                                  rotation

  Unstable interview flow AI appears silent or    Explicit state machine,
                          stuck                   event logging,
                                                  timeouts, end-to-end
                                                  tests
  -----------------------------------------------------------------------

------------------------------------------------------------------------

## 16. Development roadmap

A practical sequence for a student project:

### Phase 1 --- Foundation

-   Create the Python project and virtual environment.
-   Add configuration and environment-variable handling.
-   Build the landing page and candidate details form.
-   Add PDF upload and extraction.

**Deliverable:** Candidate can submit details and upload a readable PDF.

### Phase 2 --- Resume intelligence

-   Connect Groq.
-   Extract a structured resume profile.
-   Validate the output.
-   Display a reviewable summary.

**Deliverable:** The application can explain the candidate's resume in
structured form.

### Phase 3 --- Text interview MVP

-   Generate a question plan.
-   Implement interview session state.
-   Ask the first question automatically.
-   Accept answers and generate the next turn.
-   Handle loading, errors, and duplicate submissions.

**Deliverable:** A complete working text interview.

### Phase 4 --- Evaluation and report

-   Implement the scoring rubric.
-   Evaluate each answer.
-   Calculate the overall score.
-   Build the results page.

**Deliverable:** End-to-end text interview with feedback.

### Phase 5 --- Video avatar integration

-   Verify Beyond Presence capabilities and access.
-   Implement the adapter.
-   Connect avatar output and candidate input/transcription as
    supported.
-   Add device checks and text fallback.

**Deliverable:** Working video mode, or a clearly documented provider
limitation with a reliable text-mode fallback.

### Phase 6 --- Testing and presentation

-   Run unit, integration, and end-to-end tests.
-   Test on the actual presentation laptop and browser.
-   Prepare sample resumes and demo roles.
-   Document architecture, API integrations, limitations, and future
    work.

**Deliverable:** Demonstration-ready final-year project.

------------------------------------------------------------------------

## 17. Success metrics

For the MVP demonstration: - A candidate can complete the full text
interview flow without manual database or code intervention. - The first
question is generated and displayed reliably. - At least 4 out of 5
planned questions can be completed in a normal test run. - A final
scorecard is produced with category scores and actionable feedback. -
Invalid files and API failures produce understandable messages. - The
app can demonstrate its Python, LLM, chatbot, PDF-processing, and
API-integration components.

These are project targets for testing, not claims of achieved
performance.

------------------------------------------------------------------------

## 18. Environment configuration

Example `.env.example`:

``` env
GROQ_API_KEY=replace_with_your_key
GROQ_MODEL=replace_with_a_current_supported_model
BEYOND_PRESENCE_API_KEY=replace_with_your_key
DATABASE_URL=sqlite:///./ai_interviewer.db
MAX_RESUME_SIZE_MB=5
```

Never commit a real `.env` file. Add `.env` and other secret files to
`.gitignore`. Confirm the exact Beyond Presence authentication
requirements and Groq model identifier from their current official
documentation.

------------------------------------------------------------------------

## 19. Definition of done

The MVP is complete when a user can: 1. Open the application. 2. Enter
their name and target role. 3. Upload a valid PDF resume. 4. Review the
extracted resume profile. 5. Choose text interview mode. 6. Receive a
role- and resume-relevant first question. 7. Submit answers and receive
subsequent questions. 8. Finish the session and receive an explainable
scorecard. 9. Recover gracefully from invalid input or a temporary API
failure.

Video mode is considered complete only when the selected Beyond Presence
integration supports the required avatar interaction and the candidate
can complete a genuine two-way interview flow. A visual avatar alone is
not sufficient.

------------------------------------------------------------------------

## 20. Reference documentation to verify during implementation

Use official documentation as the source of truth because API methods,
model availability, pricing, and limits may change.

-   Groq developer documentation: https://console.groq.com/docs
-   Groq API reference: https://console.groq.com/docs/api-reference
-   Beyond Presence website: https://beyondpresence.ai/

Before implementation, confirm the current Beyond Presence developer/API
documentation and access path from the provider's official site or
account dashboard. Do not assume a particular endpoint, SDK method, free
tier, or real-time capability until verified.

------------------------------------------------------------------------

**End of PRD**
