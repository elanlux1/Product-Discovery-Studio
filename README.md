# Discovery Studio
## AI product discovery → leadership demo framework

A reusable, industry-agnostic, **local-first prototype** for a Product Manager. Upload interview notes or transcripts, run specialist agents, validate each handoff through a Team Leader, approve findings and scope, and export an interactive customer-facing proof of concept.

### Quick start (Windows, macOS or Linux)

1. Extract the project ZIP into a private folder.
2. Install Python 3.11 or newer if needed. No Python dependencies are required for the app.
3. Open a terminal in the extracted `ai-product-discovery-demo-framework` folder.
4. Run:

   Windows:
   ```powershell
   py app.py
   ```

   macOS/Linux:
   ```sh
   python3 app.py
   ```

5. Open **http://127.0.0.1:8765** in your browser. Click **Start VertexCloud pilot** to learn the workflow without paying for API calls.

Click **Run to next approval** to run validated handoffs automatically until your next approval/escalation, or run one agent at a time. Review outputs, source transcript references and the audit log. Human gates follow Discovery, Business Analysis, Architecture and Solutions Consulting. Final approval enables a private Markdown report and a self-contained offline HTML demo.

### Real customer interviews (live mode)

Use only interviews you have permission to process. Obtain authorization for recording, transcription and third-party model processing. Remove unnecessary personal/confidential material first. This prototype does not establish legal compliance or production security.

Set environment variables in the terminal before starting the application. Use a valid model available to your API account that supports Structured Outputs. API billing is separate from ChatGPT subscriptions.

Windows PowerShell:
```powershell
$env:OPENAI_API_KEY = "YOUR_API_KEY"
$env:OPENAI_MODEL = "YOUR_STRUCTURED_OUTPUT_MODEL"
py app.py
```

macOS/Linux:
```sh
export OPENAI_API_KEY="YOUR_API_KEY"
export OPENAI_MODEL="YOUR_STRUCTURED_OUTPUT_MODEL"
python3 app.py
```

Use a secure secret-management approach; never save the key in this repository or share it in chat. Replace placeholders with your own values. API documentation:
- https://developers.openai.com/api/docs/guides/structured-outputs
- https://developers.openai.com/api/docs/guides/speech-to-text

On the project screen, paste interview text or load a UTF-8 .txt, .md, .srt or .vtt file. Recording upload accepts common video/audio formats, requires FFmpeg installed on PATH, and uses the audio track only (no visual or screen-share analysis). The default transcription model is `gpt-transcribe`; you can set `OPENAI_TRANSCRIBE_MODEL`. The app limits the recording to 100 MB locally and the converted audio to 24 MB. Review automatic transcripts for errors and add speaker labels/timestamps when required. Split long recordings. Only the corrected transcript is persisted, not the original recording.

Enter a customer/project name, check the permission checkbox and create a live project. Creating a text-based project does not call the API. Running an agent sends the transcript, previous artifacts and PM decisions to the configured OpenAI API. The leader is a distinct model call with a different role and review contract. It has no special access to external data. The API is explicitly requested with `store:false` for Responses calls; this does not guarantee zero retention by the provider. The service may charge for each specialist, leader and transcription call. No automatic external sending or deployment happens.

### Agent workflow

1. **Discovery Analyst**: evidence-linked pain, customer goals, unknowns. **PM gate**.
2. **Business Analyst**: workflow, metrics, requirements, economics, acceptance criteria. **PM scope gate**.
3. **UX/UI Designer**: interaction design and usability.
4. **Solutions Architect**: technical approach, risks and AI/no-AI choice. **PM build gate**.
5. **Full-Stack Engineer**: creates a safe declarative interactive prototype.
6. **AI Engineer (conditional)**: design and evaluation plan only if architecture proposes AI and PM authorizes it. No actual model is embedded in the demo.
7. **QA & Security Reviewer**: deterministic prototype checks and separate review.
8. **Solutions Consultant**: leadership narrative, demo script and proposed pilot. **PM final gate**.

**Agent Team Leader** validates every specialist output in live mode, before progression. It issues PASS, REWORK (specific feedback back to the same specialist) or ESCALATE. Deterministic validation rejects malformed outputs, unknown evidence/goal references and invalid demo specs. The leader cannot approve a PM gate. There are at most two automatic reworks after the initial attempt before escalation. A PM revision resets that bounded cycle; prior attempts remain recorded. Stop closes the project. During an automatic run, the process stops at a human gate, an escalation or an API error. PM notes accompany later prompts.

### What the prototype can and cannot build

The functional customer demo is an industry-neutral record-management prototype with search, filter, inspect/detail and status transitions. It uses synthetic records; changes are session-only. The Full-Stack Engineer generates a declarative specification rendered by trusted static JavaScript, not arbitrary executable code. Export only after final PM approval. A prototype that requires unrelated capabilities (e.g. complex AI chat, realtime integration, payment, document processing) needs further approved implementation; do not present those capabilities as built. No live API billing or provider-model quality has been tested by the included fixture.

The fixture uses synthetic, prewritten specialist artifacts and deterministic simulated leader judgments. It does not evaluate arbitrary uploaded interview material. Choose live mode for real analysis. The demo is not a production SaaS, and the QA checks are not a security certification. The leader's model assessment is fallible; the PM must confirm facts and citations.

### Local storage and governance

Projects and their transcripts are stored in `data/` as private local JSON files, including rejected drafts and an audit log. This folder is git-ignored; it is not encrypted by this app. Use a protected local account and encrypted storage; set your own retention/deletion policy. Do not expose this service publicly: it has no multi-user authentication, tenancy isolation or access-control system. Bind is loopback-only. The server blocks cross-origin mutation requests, and browser output is rendered as text rather than generated code. Reports include private evidence and are for internal review; only share after authorization. Offline demo contains synthetic prototype records and is not connected to any external system.

### Project structure

- `agents/`: nine reusable role definitions
- `skills/`: nine executable-in-context skill playbooks (application prompts, not installed ChatGPT skills)
- `workflow.py`: state machine, supervisor validation and persistence
- `providers.py`: configurable API client and transcription
- `app.py`, `web/`: local workspace, exports, interactive demo
- `governance/`: role authority and quality gates
- `templates/`: reusable input and decision forms
- `pilots/`: fictional worked example
- `tests/`: orchestration, security/validation and optional browser tests
- `docs/`: traceability and limitations

### Verification

Run the standard-library tests:
```sh
python -m unittest discover -s tests -p test_workflow.py -v
```
For the optional browser smoke test, install Playwright + Chromium in a virtual environment, set `RUN_BROWSER_TESTS=1`, and run `python -m unittest discover -s tests -p test_browser.py -v`. The application itself does not need Playwright.
