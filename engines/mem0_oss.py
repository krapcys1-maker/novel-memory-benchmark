"""Mem0, the open library (mem0ai), unchanged, all on this computer except the writing model.

A chapter goes in as blocks of whole paragraphs, about 3,000 characters each, with the date in front. For a question the 30 best memories are handed over, best first.
Embeddings: BAAI/bge-small-en-v1.5 on the processor (EMBEDDER=FOLDER for a local copy). Store: qdrant in a folder with word index; KEEP=FOLDER keeps it.
Needs: pip install mem0ai==2.0.18 sentence-transformers fastembed qdrant-client. Set LLM_MODEL, LLM_API_KEY and, unless it is OpenAI, LLM_BASE_URL."""
import logging, os, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); import _shared
base, key, name = _shared.llm(); home = Path(os.environ["KEEP"]) if os.environ.get("KEEP") else Path(tempfile.mkdtemp(prefix="mem0-")); home.mkdir(parents=True, exist_ok=not os.environ.get("KEEP"))
os.environ.update(MEM0_TELEMETRY="False", MEM0_DIR=str(home), ANONYMIZED_TELEMETRY="False"); bad = []
class Watch(logging.Handler):
    def emit(self, r): bad.append(r.getMessage())                                 # Mem0 logs a failed call to the model and goes on; here that ends the run
logging.getLogger("mem0").addHandler(Watch(logging.ERROR))
import torch; torch.set_num_threads(2)
from mem0 import Memory
db = Memory.from_config(dict(vector_store=dict(provider="qdrant", config=dict(collection_name="story", path=str(home / "q"), embedding_model_dims=384, on_disk=True)),
    embedder=dict(provider="huggingface", config=dict(model=os.environ.get("EMBEDDER", "BAAI/bge-small-en-v1.5"), embedding_dims=384, model_kwargs=dict(device="cpu"))),
    llm=dict(provider="openai", config=dict(model=name, api_key=key, openai_base_url=base)), history_db_path=str(home / "history.sqlite")))
if not db.vector_store._get_bm25_encoder(): sys.exit("Mem0 runs without its word index; is fastembed installed?")
blocks = 0

def add(number, date, text):
    global blocks; cur, parts = [], []
    for p in text.split("\n\n"):
        cur.append(p)
        if sum(map(len, cur)) >= 3000: parts.append(cur); cur = []
    for b in parts + [cur] * bool(cur):
        n = len(db.add([dict(role="user", content=f"[{date}]\n\n" + "\n\n".join(b))], user_id="u", metadata=dict(chapter=number, block=blocks))["results"]); blocks += 1; print("chapter", number, "block", blocks, n, "memories", flush=True)
        if bad: sys.exit("Mem0 reports: " + bad[0][:400])

def ask(question): return [(h["metadata"]["chapter"], h["memory"]) for h in db.search(question, top_k=30, filters=dict(user_id="u"), threshold=0.0, rerank=False)["results"]]

_shared.serve(add, lambda: print(db.vector_store.client.count("story"), "stored"), ask); db.vector_store.client.close()
