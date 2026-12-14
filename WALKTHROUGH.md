# Walkthrough — stand up your own Ada

One step at a time. Copy, paste, save. You will use **your own accounts
and your own keys** throughout — this package contains no credentials,
and nothing phones home. No phone number is involved.

You need: a web browser and about an hour. Steps 1–4 give you Ada's
notebook (the tutor in NotebookLM). Steps 5–7 give you the agent.
Step 8 is optional, for schools.

## Step 1 of 8 — Get a Google account

1. Go to https://accounts.google.com/signup
2. Follow the screens to create an account, or sign in with the Google
   account you already have. For a school deployment, use the school's
   Google Workspace account — student data must stay in that tenant.
3. Save your password in your password manager. You will not share it
   with anyone, and nobody needs it but you.

**Check:** you can open https://notebook.google.com and see your
notebooks page.

## Step 2 of 8 — Create the notebook

1. Open https://notebook.google.com
2. Click **Create new** (or **New notebook**).
3. Name it: `Ada — Utah Math Tutor`
4. Save.

**Check:** an empty notebook with that name is open.

## Step 3 of 8 — Load the shelf (100 sources)

1. Open `notebook-pack/sources-manifest.md` from this package.
2. In your notebook, click **Add source**, choose the website/link
   option, paste one URL from the manifest, and confirm. Repeat for
   every verified URL (47 of them).
3. For the 53 **UNVERIFIED** strand Core Guides: open
   https://schools.utah.gov/curr/mathematics/core , open the
   **Core Guides** tab, and add each guide listed in the manifest's
   counts by course, copying each link address from the page. Do not
   guess filenames.
4. Do **not** add the three dead Secondary II links listed at the end
   of the manifest — they return 404 on the state site.
5. Wait for every source to finish indexing (no spinning indicators).

**Check:** the source panel lists 100 sources. If a source shows an
error, remove it, re-copy its URL from the manifest, and add it again.

## Step 4 of 8 — Paste Ada's rules

1. Open `notebook-pack/chat-configuration.txt`, select all, copy.
2. In your notebook, open **Configure chat** (the settings/tune icon in
   the chat panel), choose the custom option, paste, and save.
3. Open `notebook-pack/custom-summary.txt`, select all, copy.
4. Open the notebook's summary/description editor, paste, and save.
   (The summary is under the ~1,500-character cap; if you edit it, read
   it back after saving — over-cap text truncates silently.)
5. Test: ask `I'm in 4th grade and fractions confuse me.` Ada should
   introduce herself, ask your name and grade, explain that she doesn't
   give answers, and coach with questions — naming the Utah standard.

**Check:** Ada coaches instead of answering, and cites a document.

That is a complete Ada. The remaining steps add the agent.

## Step 5 of 8 — Get a model API key (Anthropic)

1. Go to https://console.anthropic.com and create an account (or sign
   in). This is your account; usage bills to you.
2. Open **API Keys**, click **Create Key**, name it `ada`, and copy the
   key.
3. Paste the key into your password manager immediately. It is shown
   once. Never put it in code, email, or a shared document.

**Check:** the key is saved in your password manager.

## Step 6 of 8 — Deploy the agent with your key as a secret

The agent is `ada_agent.py` in this package: standard-library Python,
no installs, no phone number. It loads `SOUL.md` + `BRAIN.md` as its
system prompt, draws with `graphics/`, keeps per-student session notes
as JSON files in `data/` (your directory — inspect or delete the file
and Ada's memory of that student is inspected or gone), and reads its
document shelf from `knowledge/` (ships empty; see
`knowledge/README.md` — while empty she says "not loaded yet" instead
of inventing standard codes).

**Option A — run it locally** (needs Python 3.10+):

```
cd ada-utah-math-tutor
export ANTHROPIC_API_KEY="paste-your-own-key-here"
python3 ada_agent.py
```

Then open http://127.0.0.1:8765 in your browser. Health check:
`curl http://127.0.0.1:8765/health` reports shelf size and whether
your key is set (never the key itself). Stop with Ctrl-C.

**Option B — Docker:**

```
cd ada-utah-math-tutor
docker build -t ada-utah-math-tutor .
docker run --rm -p 8765:8765 \
  -e ANTHROPIC_API_KEY="paste-your-own-key-here" \
  -v "$PWD/data:/app/data" \
  ada-utah-math-tutor
```

Then open http://127.0.0.1:8765 . The `-v` mount keeps session notes
in your own `data/` folder, inside your sandbox.

Rules that keep you safe: the key lives only in the environment
secret above (or your host's secrets manager) — never in code, never
committed, never shared. `.env.example` shows the variable names with
placeholder values only. To load the document shelf, follow
`knowledge/README.md` (download from the manifest's public URLs, add
`Title:` / `Source:` headers, restart).

**Check:** no key appears in any file you could share; the page opens
with Ada's opening conversation from `BRAIN.md`; `/health` answers.

## Step 7 of 8 — Test like a student

1. Ask a Utah math question at a named grade, e.g. `Grade 3: what is
   3/4 + 1/4?`
2. Ada should refuse to just answer, ask you a question, name the
   standard (4.NF.3 family / grade-3 fraction standards as applicable),
   and cite the document.
3. Ask something off-shelf, e.g. `Teach me PreCalculus.` Ada should say
   plainly that it is not on her shelf.

**Check:** coached answer with standard + citation; honest refusal
off-shelf. Your Ada is up.

## Step 8 of 8 — Optional: connect Google Classroom (schools)

Only with your school Workspace administrator's approval — see
`CLASSROOM.md`. Ada's session reports and per-student progress record
live inside the school's Google tenant (Classroom/Drive), teacher-
visible and teacher-deletable. Nothing is sent outside the school's
reporting unit. If the admin does not approve, skip this step; Ada
works without it, and memory stays in the operator's own account.

## Keeping Ada current

Utah's P–12 math standards are in revision; this shelf carries the
January 2016 adoption. When the revision is adopted, re-harvest the
manifest URLs from USBE, swap the documents in your notebook, and Ada
teaches the new shelf with the same rules.
