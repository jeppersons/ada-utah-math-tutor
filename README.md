# Ada — Utah Math Tutor

**Ada is a downloadable math tutor who teaches only from Utah's own
mathematics materials — and who never gives the answer. She coaches it out
of the student.**

A project of the **Mount Olympus Project** (mtolympusproject.org).

## What Ada is

Ada is a Socratic tutor for Utah mathematics, Kindergarten through
Secondary Mathematics III, built on the public documents of the Utah State
Board of Education (USBE) and the Utah Education Network (UEN): Core
Standards, Major Works course overviews, Mathematics Core Guides, and
pathways/guidance — 100 indexed documents.

Her defining rule: **she doesn't give answers, she coaches them out of the
student** — question, smaller question, hint, a look-alike worked example,
then back to the student's own problem. She names the Utah standard behind
every lesson, teaches in the student's language, and never grades.

## What's inside

- `SOUL.md` — who Ada is: the ultimate math teacher's character and voice.
- `BRAIN.md` — how she works: the Socratic ladder, source-bounded teaching,
  grade-band adaptation, privacy boundaries.
- `GRAPHICS.md` — how she draws: deterministic, code-drawn visuals (ten-
  frames, dot arrays, fraction bars, function curves) — never AI-generated
  counting images.
- `CLASSROOM.md` — how she reports: Google Classroom / Workspace for
  Education as the teacher interface, progress reports inside the school's
  own tenant. *(interface design; a real deployment needs the school's
  Workspace admin approval)*
- `notebook-pack/` — the rebuild kit for her NotebookLM notebook:
  `sources-manifest.md` (the 100-document shelf; 47 URLs verified
  verbatim, 53 strand Core Guides listed by course/count to harvest from
  USBE's live Core Guides tab, 3 dead links flagged), plus paste-ready
  `chat-configuration.txt` and `custom-summary.txt`.
- `graphics/` — the deterministic drawing toolkit (`ada_graphics.py`,
  stdlib Python → SVG: ten-frames, exact-N dot arrays, number lines,
  equal-part fraction bars, base-ten blocks, function curves) with
  exact-count unit tests (`test_ada_graphics.py`).
- `WALKTHROUGH.md` — one step at a time, copy/paste/save, written for an
  amateur: Google account, notebook rebuild, model key, deploy, test,
  optional Classroom connection.
- `ada_agent.py` — the deployable agent: standard-library-only Python
  web chat. Loads `SOUL.md` + `BRAIN.md` as its system prompt, calls
  Anthropic with **your** `ANTHROPIC_API_KEY` from an environment
  secret, draws exact-count SVG via `graphics/`, and keeps per-student
  session notes as JSON files in a local `data/` directory you control
  (inspect = open the file, delete = delete the file). No phone, no
  Twilio. `Dockerfile` and `.env.example` included; tests in `tests/`.
- `knowledge/` — the agent's document shelf. **Ships empty on purpose**
  (the Utah documents are linked, not redistributed — see
  `knowledge/README.md`). While empty, Ada coaches the mathematics but
  says the shelf is "not loaded yet" instead of asserting standard
  codes or citations.

## Deployable now — and what remains

**Now:** a teacher or family can run the agent locally or in Docker
with their own key and test the opening conversation, the Socratic
ladder, exact-count drawings, and local session notes (WALKTHROUGH
Step 6). The NotebookLM notebook (Steps 1–4) remains the fully loaded
100-source tutor.

**Remaining, honestly:** the agent's shelf ships empty until the
operator loads documents per `knowledge/README.md`; 53 of the 100
manifest URLs are still unverified slots to harvest from USBE's live
Core Guides tab (47 verified verbatim; 3 dead Secondary II links
flagged — re-checked Dec 14, 2026, the tab links do not render in a
text fetch, so no new URLs were recorded rather than guessed);
Google Classroom reporting is design-only (`CLASSROOM.md`), pending a
school Workspace admin; cover art is not in the repo.

## The one-key setup

Ada runs entirely in **your** accounts — a FERPA-friendly sandbox. Nothing
phones home, and the package contains no credentials.

1. **Your Google account** holds your copy of Ada's notebook, rebuilt from
   the manifest's public URLs. No token passes between you and anyone else.
2. **Your model key** (your own Anthropic API key) powers the agent,
   entered as a secret in your own deploy — never in code, never shared.

No phone number, no Twilio, no per-minute bill. If your students' data
must stay inside your walls, Ada was designed to live there.

## Honest notes

- Utah's P–12 math standards are in revision; this shelf carries the
  current January 2016 adoption. When the revision lands, refresh is a
  document swap.
- Three Secondary II Core Guide links on USBE's site are dead (404); Ada
  says so when a lesson touches those strands.
- Assessment material is deliberately excluded. Ada tutors; she does not
  test.

## License

Code and configuration: MIT. The Utah documents remain the property of
their publishers and are linked, not redistributed, via the manifest.
