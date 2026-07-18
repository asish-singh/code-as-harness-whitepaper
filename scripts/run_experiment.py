"""Run control (no tools) vs test (code harness) sessions over the task set.

Each session is an independent headless `claude -p` call using the same model
(claude-haiku-4-5-20251001). Control sessions must answer from pure reasoning,
all tools disabled. Test sessions may write and execute code via Bash.
Grading is exact string match on the final ANSWER line.
"""
import json, os, re, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor, as_completed

BASE = os.path.join(os.path.dirname(__file__), "..", "results")
MODEL = "claude-haiku-4-5-20251001"
TRIALS = 3

FORMAT = ("\n\nEnd your reply with a single line of the form:\n"
          "ANSWER: <your final answer>")

CONTROL_SUFFIX = ("\n\nAnswer directly from reasoning alone. "
                  "Do not use any tools." + FORMAT)
TEST_SUFFIX = ("\n\nYou may write and run code (for example with python3 via "
               "the Bash tool) to compute the answer reliably." + FORMAT)

def run_session(task, condition, trial):
    prompt = task["prompt"] + (CONTROL_SUFFIX if condition == "control" else TEST_SUFFIX)
    cmd = ["claude", "-p", prompt, "--model", MODEL]
    if condition == "control":
        cmd += ["--disallowedTools",
                "Bash,Read,Write,Edit,Glob,Grep,WebFetch,WebSearch,Task,NotebookEdit"]
    else:
        cmd += ["--allowedTools", "Bash,Write"]
    t0 = time.time()
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=300,
                           cwd=os.path.join(BASE, "sandbox"))
        out = r.stdout.strip()
    except subprocess.TimeoutExpired:
        out = "(timeout)"
    m = re.findall(r"ANSWER:\s*(.+)", out)
    ans = m[-1].strip() if m else None
    norm = lambda x: re.sub(r"[,\s]", "", x).lower().rstrip(".0") if x else None
    truth = task["truth"]
    correct = ans is not None and (
        ans.strip() == truth or norm(ans) == norm(truth)
    )
    return {
        "task": task["id"], "condition": condition, "trial": trial,
        "answer": ans, "truth": truth, "correct": correct,
        "seconds": round(time.time() - t0, 1), "raw": out[-2000:],
    }

def main():
    tasks_file = sys.argv[1] if len(sys.argv) > 1 else "tasks.json"
    out_file = sys.argv[2] if len(sys.argv) > 2 else "runs.json"
    tasks = json.load(open(os.path.join(BASE, tasks_file)))
    os.makedirs(os.path.join(BASE, "sandbox"), exist_ok=True)
    jobs = [(t, c, i) for t in tasks for c in ("control", "test")
            for i in range(1, TRIALS + 1)]
    results = []
    with ThreadPoolExecutor(max_workers=6) as ex:
        futs = {ex.submit(run_session, *j): j for j in jobs}
        for f in as_completed(futs):
            r = f.result()
            results.append(r)
            print(f"[{len(results)}/{len(jobs)}] {r['task']:18s} "
                  f"{r['condition']:7s} t{r['trial']} "
                  f"{'OK ' if r['correct'] else 'X  '} ans={r['answer']}",
                  flush=True)
    with open(os.path.join(BASE, out_file), "w") as f:
        json.dump(results, f, indent=2)
    print("done")

if __name__ == "__main__":
    main()
