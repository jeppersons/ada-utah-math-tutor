#!/usr/bin/env python3
"""Ada — Utah Math Tutor: minimal deployable agent.

Standard library only. Runs entirely in the deployer's own environment:
- SOUL.md + BRAIN.md are the system prompt (character + Socratic ladder).
- The model key comes from the ANTHROPIC_API_KEY environment secret.
  It is never hardcoded, logged, or stored.
- Student session notes live as plain JSON files in a local data
  directory the deployer controls (default ./data). Inspect = open the
  file. Delete = delete the file. Nothing phones home.
- The knowledge shelf is ./knowledge (see knowledge/README.md). When it
  is empty Ada says "not loaded yet" instead of improvising standards.
- Drawings are deterministic SVG from graphics/ada_graphics.py. The
  model requests one with a directive like [[graphic:ten_frame:11]];
  the server replaces it with the exact-count drawing.

Run:  ANTHROPIC_API_KEY=... python3 ada_agent.py [--port 8765]
Then open http://127.0.0.1:8765 in a browser.
"""
import argparse
import html
import json
import os
import re
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "graphics"))
import ada_graphics  # noqa: E402

API_URL = "https://api.anthropic.com/v1/messages"
DEFAULT_MODEL = os.environ.get("ADA_MODEL", "claude-sonnet-4-5")
OPENING = (
    "Hi, I'm Ada, your Utah math tutor. I love a good stuck problem.\n\n"
    "Here's how I work: I don't give answers — I ask questions and drop "
    "hints until *you* find it. Sometimes we'll do a look-alike problem "
    "together first. It works, and it feels great.\n\n"
    "What's your first name and grade? (Either, both, or neither is fine.) "
    "Then tell me: what are we tackling?"
)

GRAPHIC_DIRECTIVE = re.compile(r"\[\[graphic:([a-z_]+):([0-9,.\- ]+)\]\]")
STANDARD_CODE = re.compile(r"\b(?:K|[1-8]|S[123])\.[A-Z]{1,4}\.[0-9]+[a-z]?\b|\b[1-8]\.[A-Z]{1,3}\.[0-9]+\b")


# ---------------------------------------------------------------- shelf
def load_shelf(knowledge_dir):
    """Return list of {title, source, text, path} for shelf documents.

    A shelf document is a .md/.txt file under knowledge/ (README excluded)
    whose first lines carry headers like:
        Title: Grade 4 Core Guide — Number and Operations, Fractions
        Source: https://schools.utah.gov/.../CoreGuidesGrade4Combined.pdf
    """
    docs = []
    base = Path(knowledge_dir)
    if not base.is_dir():
        return docs
    for path in sorted(base.rglob("*")):
        if path.suffix.lower() not in (".md", ".txt") or path.name == "README.md":
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        title, source = path.stem, ""
        for line in text.splitlines()[:10]:
            if line.lower().startswith("title:"):
                title = line.split(":", 1)[1].strip()
            elif line.lower().startswith("source:"):
                source = line.split(":", 1)[1].strip()
        docs.append({"title": title, "source": source, "text": text,
                     "path": str(path.relative_to(base))})
    return docs


def relevant_excerpts(docs, query, limit=3, chars=1800):
    """Crude keyword ranking — enough for a first deployable shelf."""
    words = {w for w in re.findall(r"[a-z]{3,}", query.lower())}
    scored = []
    for doc in docs:
        hay = (doc["title"] + " " + doc["text"]).lower()
        score = sum(hay.count(w) for w in words)
        if score:
            scored.append((score, doc))
    scored.sort(key=lambda pair: -pair[0])
    return [doc for _, doc in scored[:limit]]


# ---------------------------------------------------------------- prompt
def build_system_prompt(root=ROOT, shelf_docs=None, query="", prior_notes=None):
    soul = (Path(root) / "SOUL.md").read_text(encoding="utf-8")
    brain = (Path(root) / "BRAIN.md").read_text(encoding="utf-8")
    parts = [soul, "\n---\n", brain, "\n---\n", RUNTIME_RULES]
    if shelf_docs:
        parts.append("\n## Knowledge shelf excerpts for this question\n")
        parts.append(
            "Teach from these documents and cite them by title (and source "
            "URL when present). If they do not cover the question, say so "
            "plainly rather than improvising a standard.\n")
        for doc in relevant_excerpts(shelf_docs, query) or shelf_docs[:1]:
            cite = doc["title"] + (f" ({doc['source']})" if doc["source"] else "")
            parts.append(f"\n### {cite}\n{doc['text'][:1800]}\n")
    else:
        parts.append(EMPTY_SHELF_RULE)
    if prior_notes:
        parts.append(
            "\n## This student's prior session notes (operator's local record)\n"
            + json.dumps(prior_notes, indent=2)[:3000]
            + "\nGreet a returning student with continuity and reopen weaker "
              "points, per BRAIN.md.\n")
    return "".join(parts)


RUNTIME_RULES = """
## Runtime rules for this deployment

- Opening: the first message the student saw already introduced you,
  explained the Socratic approach, and asked first name and grade.
  Continue from there; do not re-introduce yourself every turn. If the
  student arrived with a burning problem, skip ceremony and coach.
- Socratic ladder (BRAIN.md) is enforced: question, smaller question,
  hint, look-alike, back to the student's problem. Never post the final
  answer to the student's own problem; the last step is theirs.
- Drawings: when a countable visual helps (ten-frame, dots to count,
  fraction bar, number line, base-ten blocks), emit exactly one directive
  on its own line, e.g. [[graphic:ten_frame:11]], [[graphic:dot_array:13]],
  [[graphic:fraction_bar:3,4]], [[graphic:number_line:0,10,1]],
  [[graphic:base_ten_blocks:247]]. The server replaces it with an exact
  drawing. Never describe a count you have not drawn by rule, and never
  ask for an AI-generated counting image.
- Privacy: never ask for full name, school, address, or birthdate.
  First name and grade only, and both optional.
"""

EMPTY_SHELF_RULE = """
## Knowledge shelf: EMPTY in this deployment

No Utah documents are loaded in this copy's knowledge/ shelf yet.
Therefore: do NOT invent or assert Utah standard codes, document titles,
or curriculum claims. When a standards claim would be needed, say plainly
that the shelf is "not loaded yet" in this deployment and point the
operator to knowledge/README.md and notebook-pack/sources-manifest.md.
You may still coach the mathematics Socratically — questions, hints,
look-alikes, drawings — without claiming a Utah standard or citation.
"""


# ---------------------------------------------------------------- graphics
def render_graphic(kind, args):
    nums = [float(a) for a in args.split(",") if a.strip() != ""]
    ints = [int(n) for n in nums]
    if kind == "ten_frame" and len(ints) == 1:
        return ada_graphics.ten_frame(ints[0])
    if kind == "dot_array" and len(ints) == 1:
        return ada_graphics.dot_array(ints[0])
    if kind == "fraction_bar" and len(ints) == 2:
        return ada_graphics.fraction_bar(ints[0], ints[1])
    if kind == "number_line" and len(nums) in (2, 3):
        return ada_graphics.number_line(nums[0], nums[1],
                                        nums[2] if len(nums) == 3 else 1)
    if kind == "base_ten_blocks" and len(ints) == 1:
        return ada_graphics.base_ten_blocks(ints[0])
    raise ValueError(f"unknown graphic {kind}:{args}")


def expand_graphics(text):
    """Replace [[graphic:...]] directives with inline SVG. Bad directives
    are dropped with a plain note, never a wrong-count picture."""
    def repl(match):
        try:
            return render_graphic(match.group(1), match.group(2))
        except (ValueError, IndexError):
            return "(drawing unavailable for that request)"
    return GRAPHIC_DIRECTIVE.sub(repl, text)


def heuristic_graphic(user_text):
    """If the student explicitly asks to see/draw a fraction or a count,
    draw it deterministically even if the model forgot the directive."""
    low = user_text.lower()
    if not any(w in low for w in ("draw", "show", "picture", "see it")):
        return ""
    frac = re.search(r"\b(\d+)\s*/\s*(\d+)\b", user_text)
    if frac and 0 <= int(frac.group(1)) <= int(frac.group(2)) <= 24:
        return ada_graphics.fraction_bar(int(frac.group(1)), int(frac.group(2)))
    count = re.search(r"\b(\d{1,2})\s+(dots?|balls?|counters?|blocks?)\b", low)
    if count and int(count.group(1)) <= 20:
        return ada_graphics.ten_frame(int(count.group(1)))
    return ""


# ---------------------------------------------------------------- notes
def student_slug(name, grade):
    raw = f"{name or 'student'}-{grade or 'na'}".lower()
    return re.sub(r"[^a-z0-9]+", "-", raw).strip("-") or "student-na"


class SessionNotes:
    """Per-student teaching record as one JSON file per student.

    Lives only in the deployer's data directory. Inspect = open file.
    Delete the file = Ada forgets that student. No grades, ever.
    """

    def __init__(self, data_dir):
        self.dir = Path(data_dir)
        self.dir.mkdir(parents=True, exist_ok=True)

    def path(self, slug):
        return self.dir / f"{slug}.json"

    def load(self, slug):
        p = self.path(slug)
        if not p.exists():
            return None
        return json.loads(p.read_text(encoding="utf-8"))

    def record_turn(self, slug, name, grade, user_text, ada_text):
        notes = self.load(slug) or {
            "first_name": name or "", "grade": grade or "",
            "sessions": [], "standards_touched": [],
        }
        today = datetime.now(timezone.utc).date().isoformat()
        session = next((s for s in notes["sessions"] if s["date"] == today), None)
        if session is None:
            session = {"date": today, "turns": []}
            notes["sessions"].append(session)
        session["turns"].append({"student": user_text, "ada": ada_text})
        for code in STANDARD_CODE.findall(ada_text):
            if code not in notes["standards_touched"]:
                notes["standards_touched"].append(code)
        self.path(slug).write_text(json.dumps(notes, indent=2), encoding="utf-8")
        return notes

    def delete(self, slug):
        p = self.path(slug)
        if p.exists():
            p.unlink()
            return True
        return False


# ---------------------------------------------------------------- model
def call_anthropic(system, messages, api_key=None, model=None, opener=None):
    """One Messages API call. `opener` is injectable for tests (mock)."""
    key = api_key if api_key is not None else os.environ.get("ANTHROPIC_API_KEY", "")
    if not key:
        raise RuntimeError(
            "ANTHROPIC_API_KEY is not set. Set it as an environment secret "
            "(see .env.example / WALKTHROUGH.md Step 6); never hardcode it.")
    payload = json.dumps({
        "model": model or DEFAULT_MODEL,
        "max_tokens": 1024,
        "system": system,
        "messages": messages,
    }).encode("utf-8")
    request = urllib.request.Request(
        API_URL, data=payload, method="POST",
        headers={"content-type": "application/json",
                 "x-api-key": key,
                 "anthropic-version": "2023-06-01"})
    open_fn = opener or urllib.request.urlopen
    try:
        with open_fn(request, timeout=60) as response:
            data = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", "replace")[:300]
        raise RuntimeError(f"Anthropic API error {exc.code}: {detail}") from exc
    return "".join(block.get("text", "") for block in data.get("content", [])
                   if block.get("type") == "text")


# ---------------------------------------------------------------- server
PAGE = """<!doctype html><html lang="en"><head><meta charset="utf-8">
<title>Ada — Utah Math Tutor</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
body{font-family:system-ui,sans-serif;max-width:44rem;margin:2rem auto;padding:0 1rem;line-height:1.5}
#log div{margin:.8rem 0;padding:.6rem .9rem;border-radius:.7rem;white-space:pre-wrap}
.ada{background:#eef4fb}.student{background:#f3f3f3;text-align:right}
svg{max-width:100%;height:auto;display:block;margin:.5rem 0}
input,button{font-size:1rem;padding:.5rem} #msg{width:75%}
</style></head><body>
<h1>Ada — Utah Math Tutor</h1>
<p>She won't give answers. She'll ask questions until you find them.</p>
<label>First name <input id="name" size="10"></label>
<label>Grade <input id="grade" size="6"></label>
<div id="log"></div>
<input id="msg" placeholder="What are we tackling?" aria-label="Your message">
<button id="send">Send</button>
<script>
const log=document.getElementById('log'),history=[];
function add(cls,text,svg){const d=document.createElement('div');d.className=cls;
 d.textContent=text; if(svg){const s=document.createElement('div');s.innerHTML=svg;d.appendChild(s);}
 log.appendChild(d); window.scrollTo(0,document.body.scrollHeight);}
add('ada', %OPENING%);
async function send(){const box=document.getElementById('msg'),text=box.value.trim();
 if(!text)return; box.value=''; add('student',text); history.push({role:'user',content:text});
 const r=await fetch('/api/chat',{method:'POST',headers:{'content-type':'application/json'},
  body:JSON.stringify({name:document.getElementById('name').value,
   grade:document.getElementById('grade').value,messages:history})});
 const data=await r.json();
 if(data.error){add('ada','⚠ '+data.error);return;}
 history.push({role:'assistant',content:data.reply});
 add('ada',data.reply,data.svg||'');}
document.getElementById('send').onclick=send;
document.getElementById('msg').addEventListener('keydown',e=>{if(e.key==='Enter')send();});
</script></body></html>"""


def make_handler(notes, shelf_docs, model_call=call_anthropic):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):  # keep student traffic out of logs
            pass

        def _send(self, code, body, content_type="application/json"):
            raw = body.encode("utf-8") if isinstance(body, str) else body
            self.send_response(code)
            self.send_header("content-type", content_type)
            self.send_header("content-length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def do_GET(self):
            if self.path == "/health":
                self._send(200, json.dumps({
                    "ok": True, "agent": "ada-utah-math-tutor",
                    "shelf_documents": len(shelf_docs),
                    "api_key_set": bool(os.environ.get("ANTHROPIC_API_KEY"))}))
            elif self.path in ("/", "/index.html"):
                page = PAGE.replace("%OPENING%", json.dumps(OPENING))
                self._send(200, page, "text/html; charset=utf-8")
            else:
                self._send(404, json.dumps({"error": "not found"}))

        def do_POST(self):
            if self.path != "/api/chat":
                return self._send(404, json.dumps({"error": "not found"}))
            try:
                length = int(self.headers.get("content-length", 0))
                payload = json.loads(self.rfile.read(length) or b"{}")
                messages = payload["messages"]
                name = str(payload.get("name", ""))[:40]
                grade = str(payload.get("grade", ""))[:20]
                slug = student_slug(name, grade)
                last_user = next((m["content"] for m in reversed(messages)
                                  if m.get("role") == "user"), "")
                system = build_system_prompt(
                    shelf_docs=shelf_docs, query=last_user,
                    prior_notes=notes.load(slug))
                reply = model_call(system, messages)
                svg = ""
                expanded = expand_graphics(reply)
                if expanded != reply:
                    # Split drawing(s) out so the page renders SVG as SVG,
                    # not as escaped text.
                    svgs = re.findall(r"<svg.*?</svg>", expanded, re.S)
                    svg = "".join(svgs)
                    reply = re.sub(r"<svg.*?</svg>", "", expanded, flags=re.S).strip()
                if not svg:
                    svg = heuristic_graphic(last_user)
                notes.record_turn(slug, name, grade, last_user, reply)
                self._send(200, json.dumps({"reply": reply, "svg": svg}))
            except Exception as exc:  # surface plainly; never fake a reply
                self._send(500, json.dumps({"error": str(exc)}))

        def do_DELETE(self):
            match = re.fullmatch(r"/api/student/([a-z0-9\-]+)", self.path)
            if not match:
                return self._send(404, json.dumps({"error": "not found"}))
            deleted = notes.delete(match.group(1))
            self._send(200, json.dumps({"deleted": deleted}))

    return Handler


def main(argv=None):
    parser = argparse.ArgumentParser(description="Ada — Utah Math Tutor agent")
    parser.add_argument("--host", default=os.environ.get("ADA_HOST", "127.0.0.1"))
    parser.add_argument("--port", type=int,
                        default=int(os.environ.get("ADA_PORT", "8765")))
    parser.add_argument("--data-dir",
                        default=os.environ.get("ADA_DATA_DIR", str(ROOT / "data")))
    parser.add_argument("--knowledge-dir",
                        default=os.environ.get("ADA_KNOWLEDGE_DIR",
                                               str(ROOT / "knowledge")))
    args = parser.parse_args(argv)
    shelf = load_shelf(args.knowledge_dir)
    notes = SessionNotes(args.data_dir)
    server = ThreadingHTTPServer((args.host, args.port),
                                 make_handler(notes, shelf))
    print(f"Ada is up at http://{args.host}:{args.port} "
          f"(shelf: {len(shelf)} document(s), data: {args.data_dir})")
    if not shelf:
        print("Shelf is empty: Ada will say 'not loaded yet' for standards "
              "claims. See knowledge/README.md.")
    if not os.environ.get("ANTHROPIC_API_KEY"):
        print("WARNING: ANTHROPIC_API_KEY not set; chat will error until "
              "you set it as an environment secret.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
