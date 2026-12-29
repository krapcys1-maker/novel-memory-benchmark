# Run a memory you did not write, isolated

It needs Docker and the image `python:3.12-slim` on this computer. The one that was tested is `python@sha256:09f7da3bc104798d0afb40bc08d23ab2da20a76130cec1f2ef170848f5d85217` (linux/amd64); with another one the program prints a note. Unpack the participant's files in a folder outside this kit and look at them first.

```text
python isolated.py memory out3 press wrong ../submission
python isolated.py reader ../submission
python run.py read out3 first -- (the command printed by the line before)
python run.py mark out3 first
python isolated.py clean
```

* The memory sees the chapters and, one at a time, the wording of the questions. It never sees this folder, the network, a key, a result or the label of a question.
* The questions leave this program after the book's container has ended and its store is sealed. Every question gets a new container with its own copy of that store. Both are deleted afterwards, and the program checks that no container of the run is left. In all trials no file, process or memory of one question reached the next.
* `store.tar` is the sealed store, `traffic.jsonl` every message without the text of the chapters, `run.json` the digests of the submission, the store and the settings.
* A memory that needs a model, a service or packages cannot run here yet. Do not open the network for it: it could then send the book and the questions away.
* With the hidden book: give the participant neither `store.tar` nor `traffic.jsonl`, `messages.json` or `stderr.txt` back: they hold the book or the questions.
* What a submission may use, for the book and again for each question: one processor, 768 MB of memory in all, 64 processes. The store (256 MB, 20,000 files and folders), `/tmp` and `/dev/shm` (64 MB each) are part of that memory. More is refused at the moment of writing. A submission may have 2,000 files and 100 MB. One chapter or answer may take 900 seconds (`--wait`), the whole run 6 hours (`--total`).
* A container has no disk to write on. On this computer one run can fill about 1 GB at most: the store, the messages and 1 MiB of errors from each container. It can also need about 1 GB of memory here, outside the container, while a large store is taken out.
* One way to the disk is left. Docker Desktop on Windows saves the memory of a crashed program under `%LOCALAPPDATA%\Temp\wsl-crashes`. This is switched off for ordinary crashes, but a hostile program can switch it on again. Look there after a run you distrust: such a file can hold the book.
* Run `clean` only when nothing else of this program is running. It removes its images and any container left by a reader that was stopped.
* In Git Bash write `MSYS_NO_PATHCONV=1` before the `read` line, or it changes the paths meant for the container.
* The program gets no file of this folder, so it cannot open the key. A memory started with `run.py memory` could.
* A container is a strong fence, not a proof. For programs you have reason to distrust use a separate computer.

