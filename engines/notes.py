"""Rolling notes: after every chapter a language model rewrites one page of notes. The page is all that is kept, and every question gets it.
The model is asked for about 1,900 tokens and up to five times to shorten. A small model does not always manage; pages of up to about 2,600 tokens were seen. Of a page that is too long the kit shows the first 2,000 tokens.
Set LLM_MODEL, LLM_API_KEY and, unless it is OpenAI, LLM_BASE_URL. KEEP=FOLDER keeps the page after each chapter."""
import os, re, sys
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1])]
import _shared, run
count, CAP = run.counter(), 1900                                                  # a little room for the heading that the kit puts in front
WORDS = int(CAP / 1.75); SYSTEM = "You are the memory of an assistant. You return only what is asked for, without remarks about it."
page, last = "", 0; keep = os.environ.get("KEEP"); _shared.llm()
if keep: Path(keep).mkdir(parents=True)
def words(t): return sum(any(c.isalnum() for c in x) for x in t.split())
def clean(t): return re.sub(r"</?notes>", "", t).strip()

def add(number, date, text):
    global page, last; last = number
    page = clean(_shared.chat(SYSTEM, f"""Below are your notes so far about a story, and its next chapter. Return the new, complete notes, which replace the old ones.
They may not be longer than {WORDS} words; when you run out of room, decide what to drop or shorten. You will never see this chapter again, nor the earlier ones, only
these notes. Later somebody who has not read the story, and has only your notes, will be asked practical questions about the people, the things and how matters stand on
the day on which the story ends. You do not know the questions.

<notes>
{page or '(none yet)'}
</notes>

<chapter number="{number}" date="{date}">
{text}
</chapter>"""))
    for _ in range(5):
        if count(page) <= CAP: break
        n = words(page); new = clean(_shared.chat(SYSTEM, f"These notes have {n} words. Shorten them to at most {int(min(WORDS, n) * .9)} words: drop or shorten what matters least. Return only the notes.\n\n{page}"))
        if new and words(new) < n: page = new
    if not page: sys.exit("the model returned no notes")
    if keep: Path(keep, f"notes-{number:02d}.md").write_text(page, encoding="utf8", newline="\n")

_shared.serve(add, lambda: None, lambda question: [(last, page)])                 # what is still too long is cut by the kit
