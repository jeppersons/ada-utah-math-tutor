# CLASSROOM — the teacher interface is Google Classroom

**Ada does not build a rival dashboard. She reports to the teacher through
the product the teacher already lives in: Google Classroom and Google
Workspace for Education.**

Google Workspace for Education is the biggest platform in the classroom
market. Whatever its fate in bringing happiness to the teaching community,
Ada interfaces to it fully rather than asking a school to adopt one more
login, one more roster, one more place to check. The teacher's interface
is Classroom; Ada is a guest in it.

> **Status: interface design, demo tenant stood up 2026-12-14.** A demo
> school (Mount Olympus Demo School, mountolympusdemoschool.com) now runs
> Google Workspace for Education Fundamentals as the test sandbox; email/DNS
> setup was still propagating at stand-up (Google: up to 72 hours), and the
> test teacher/student accounts and Classroom reporting code are not built yet.
> This document specifies how
> Ada reports to teachers. Real deployments require the school's Google
> Workspace admin approval — an admin enables the integration in the
> school's own tenant, under the school's own data rules. Nothing here
> bypasses that gate, and nothing should.

## The FERPA sandbox, preserved

- **Data stays in the school's tenant.** Progress reports are written to
  the school's own Google Drive / Sheets / Classroom, under the school's
  Workspace accounts. Ada ships no student data anywhere — there is no
  Ada server, no vendor database, no third-party analytics. The package
  contains no credentials and phones home to no one.
- **The school owns the records.** Because reports live in the school's
  Drive, the school's retention, access, and deletion rules govern them
  automatically. Remove Ada and the reports remain the school's; remove
  the reports and Ada keeps nothing.
- **Ada's memory lives here too.** The rule: Ada
  remembers previous sessions — she looks back at prior reports, picks
  up weaker points and misconceptions, and keeps working them across
  sessions. That memory is the session reports plus a per-student
  progress record, both inside the school's tenant. It never leaves the
  reporting unit properly administered: not to the package author, not to a vendor,
  not to any Ada server, because there isn't one. The teacher can
  inspect every record and delete any of it; deleting the record deletes
  the memory.
- **Session privacy still holds.** Ada asks first name and grade for the
  lesson (see `BRAIN.md`); reporting uses the roster identity the
  school already manages in Classroom, never identifiers Ada collected.

## How it interfaces

- **Google Classroom** is the front door: Ada is assigned like any other
  class resource, students reach her from their class stream, and the
  teacher sees her where assignments already live.
- **Google Drive** holds the artifacts and the memory: session summaries,
  progress reports, and the per-student progress record Ada reads back at
  the start of the next session — documents in a teacher-owned folder,
  one per student or one per class, as the school prefers. The connector
  reads only inside the school's tenant; there is no other copy.
- **Google Sheets** holds the roll-up: one row per session, columns the
  teacher can sort and filter — standard, date, ladder depth, notes —
  because a spreadsheet a teacher can bend beats a dashboard she can't.
- **No new accounts.** Students and teachers use the school Google
  accounts they already have. The one-key setup (see `README.md`) is
  unchanged: the school's Google account holds the notebook, the
  operator's model key powers the agent.

## What a progress report contains

A report is a tutoring record, not a grade book. Ada never grades (see
`SOUL.md`), and her reports never smuggle grades in through the back door.

- **Standards touched** — the Utah standard codes worked on (e.g. 4.NF.3),
  named, with the document each came from. The footnotes are the project.
- **Socratic ladder depth reached** — how far down the ladder the student
  needed to go: answered at the question, needed a smaller question, a
  hint, a look-alike. Depth shrinking over weeks is the progress signal;
  it measures independence, not compliance.
- **Misconceptions seen** — where the reasoning bent, in plain language a
  teacher can act on ("adds denominators straight across"), and whether
  the student found and fixed the bend themselves.
- **Wins, by name** — the step the student found on their own, quoted
  back. Especially for the students Ada is especially for (girls taught
  math isn't for them, English learners, kids without a parent to lean
  on), the report records evidence of capability, not just gaps.
- **Suggested next step** — the nearest standard on the shelf, or the
  look-alike to revisit. A suggestion to the teacher, never an assignment
  Ada makes on her own authority.

What a report never contains: scores, rankings, comparisons between
students, time-on-task surveillance, or anything Ada was told in
confidence by a kid. If it wouldn't help the teacher teach tomorrow,
it isn't in the report.

## Why this shape

A tutor that reports into a system teachers already trust gets read; a
tutor with its own portal gets a bookmark nobody opens. Interfacing to
the biggest product in the market — inside the school's own tenant, under
the admin's approval — is how Ada stays both useful and inside the FERPA
sandbox she was designed for.


## Deployment shape (settled 2026-12-14)

- **One Google join.** Deployment asks a school for one thing: its Google
  Workspace for Education tenant. Contact and accounts stay in Gmail/Google;
  there is no second platform to join. The only other key is the operator's
  own model key that powers the agent.
- **No Twilio, no phone.** Ada has no phone number and no telephony layer —
  cut deliberately to decomplex deployment and keep student data inside the
  Google sandbox.
- **Appraisals live in the sandbox.** A session appraisal is written into the
  school's Classroom/Drive for the teacher. It is never posted to a public
  repository or any outside service.
- **Cloud, honestly.** Google Workspace for Education is cloud-only; there is
  no local-server version. Data is encrypted in transit and at rest and the
  school holds the admin keys to its tenant — that tenant is the sandbox.
  Schools that require data on their own premises should know this up front.
