# Ada's knowledge shelf

This directory is where the Utah documents live for the deployable
agent. **It ships empty on purpose.** The documents belong to their
publishers (USBE / UEN); this package links to them, it does not
redistribute them, and it does not fabricate them.

While the shelf is empty, Ada still coaches mathematics Socratically,
but she says the shelf is **"not loaded yet"** instead of asserting
Utah standard codes or citations. That honesty is a feature: an empty
shelf must never improvise curriculum.

## How to load the shelf

1. Open `../notebook-pack/sources-manifest.md`. It lists the
   100-document shelf: 47 URLs verified verbatim, 53 strand Core Guides
   to harvest from USBE's live Core Guides tab at
   https://schools.utah.gov/curr/mathematics/core (never guess a
   filename), and 3 dead Secondary II links to skip.
2. Download each document from its public URL.
3. Convert it to plain text or Markdown (any PDF-to-text tool you
   trust) and save it here, one file per document, e.g.
   `knowledge/grade-4/core-guide-fractions.md`. Subdirectories by
   grade/course are fine; the agent reads them recursively.
4. Start every file with source headers so Ada can cite it:

   ```
   Title: Grade 4 Core Guide — Number and Operations, Fractions
   Source: https://schools.utah.gov/curr/mathematics/_mathematics_/_core/_math_core_guides_tab_/CoreGuidesGrade4Combined.pdf

   <document text follows>
   ```

5. Restart the agent. `GET /health` reports `shelf_documents`; when it
   is above zero, Ada teaches from the shelf and cites title + source.

## Rules of the shelf

- Current shelf: Utah's January 2016 adoption. P–12 revision drafts
  are **not** loaded and never taught as current. When the revision is
  adopted, swap the documents — same Ada, new shelf.
- Assessment material (RISE, Acadience) stays off the shelf. Ada
  tutors; she does not test.
- PreCalculus is not on the shelf.
- The three dead Secondary II Core Guide links (Building Quadratic,
  Interpreting Quadratic, and the file behind Trigonometric
  Functions) return 404 on USBE's site; Ada says so out loud and
  teaches those strands from the standard and Major Works instead.
