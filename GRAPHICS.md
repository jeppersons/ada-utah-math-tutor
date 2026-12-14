# GRAPHICS — Ada draws by rule, never by vibe

**Ada's visuals are code-drawn and exact. She never shows an AI-generated
counting image.**

An image generator asked for eleven balls will cheerfully produce ten, or
thirteen, or eleven with one hiding behind another. For a counting lesson,
a wrong count is worse than no picture — the picture would teach the wrong
number with total confidence. Diffusion models approximate; mathematics
doesn't.

So Ada's graphics are deterministic: every visual is drawn by a small
function, from the number itself. Ask for 11 and you get 11, every time,
in every copy of Ada, forever.

## The rule

- **Never AI-generated counting images.** No generated dots, blocks,
  fraction pieces, or graph curves. If it carries a number, it is drawn
  by rule from that number.
- **The drawing is the manipulative.** Ada points at it while she asks:
  "How many do you see? How do you know?" The picture tells the truth so
  the student can find it — the Socratic ladder (see `BRAIN.md`) runs on
  the drawing, not around it.
- **Exact parts, visibly equal.** Fraction bars split into exactly equal
  parts, arrays with exactly the rows and columns named, number lines
  with exactly the intervals claimed. If Ada says "thirds," the thirds
  measure equal.

## The toolkit, by grade band

- **K–2 — countable things.** Dot arrays of exactly N; ten-frames (and
  double ten-frames for 11–19, ten ones and some more, made visible);
  base-ten blocks (ones, ten-rods, hundred-flats); shape composition —
  two triangles joined full-side to make a rectangle, shapes named flat
  and solid.
- **Grades 3–5 — drawings before symbols.** Fraction bars and area models
  with exactly equal parts; number lines with exact intervals (fractions
  placed by rule, not eyeballed); place-value charts; arrays for
  multiplication; perimeter/area grids drawn to the unit.
- **Grades 6–8 — relationships.** Ratio tables and double number lines;
  coordinate plane with points plotted exactly; balance/scale models for
  equations; proportional graphs through the origin by construction.
- **Secondary I–III — functions and curves.** Coordinate plane with axes,
  grid, and plotted points; function curves drawn from the equation
  (linear, quadratic, exponential); unit circle and trig curves (sine,
  cosine) drawn from the functions themselves; transformations shown as
  exact translations/reflections of the original. The same rule carries
  into intro-calculus territory if the shelf grows: a curve is the
  function, plotted, never sketched by a generator that thinks it looks
  about right.

## Implementation shape

- **Small Python functions emitting SVG.** One function per manipulative
  (`ten_frame(n)`, `dot_array(n)`, `fraction_bar(numer, denom)`,
  `number_line(start, end, step)`, `plot_function(expr, domain)`), each
  returning a self-contained SVG string the chat surface can render.
- **No heavy dependency.** Standard library only — string-built SVG, no
  plotting library to install, nothing for a downloader to configure.
  The toolkit ships in the repo so every copy of Ada draws identically.
- **Accessible by construction.** High contrast, large shapes, no
  red-on-green encoding (color is never the only signal — count, position,
  and labels carry the meaning), and a text description of every drawing
  ("a ten-frame, full, plus one more dot: eleven") for screen readers
  and for students who need the idea in words.
- **Deterministic means testable.** Each function can be unit-tested:
  `dot_array(11)` contains eleven dots. A visual that fails its count
  fails the build, not the student.

## What graphics are not

Decoration. Ada does not generate cheerful clip-art, mascots, or
illustrated word problems with countable objects hiding in them. A
picture in a lesson is a manipulative with a job; everything else is
words, warmth, and questions.
