"""Cross-check local move generation against the kit env's own legal_moves."""
import json, os, random, subprocess, sys, time, urllib.request as U

KIT = "/home/opc/projects/earnmoney/makefun/tiny-checkers/tiny-checkers-01-run-20261201-kit"
PORT = "18080"
STATE = "/tmp/chk_state"
subprocess.run(["rm", "-rf", STATE])
os.makedirs(STATE, exist_ok=True)

envv = dict(os.environ)
envv.update({
    "MAKEFUN_STATE_DIR": STATE,
    "MAKEFUN_ENV_PORT": PORT,
    "MAKEFUN_ENV_HOST": "127.0.0.1",
    "MAKEFUN_ENV_DATA_DIR": os.path.join(KIT, "practice/trial-0/input/env"),
})
p = subprocess.Popen(["node", os.path.join(KIT, "program/env/server.mjs")],
                     env=envv, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
time.sleep(2)

BASE = "http://127.0.0.1:" + PORT


def post(path, body):
    req = U.Request(BASE + path, json.dumps(body).encode(), {"content-type": "application/json"})
    with U.urlopen(req) as r:
        return json.loads(r.read().decode())


src = open("/home/opc/projects/earnmoney/makefun/checkers-v2/engine.py").read()
src = src.split("PERMOVE = 120000")[0]
E = {"__name__": "eng"}
exec(compile(src, "eng", "exec"), E)
gen, NAME = E["gen"], E["NAME"]

bad = 0
checked = 0
random.seed(7)
try:
    g = post("/game", {})
    for _ in range(4000):
        if g.get("status") == "done":
            break
        legal = set(g.get("legal_moves") or [])
        parts = g["position"].split()
        b = [0] * 32
        for i, c in enumerate(parts[0][:32]):
            b[i] = {"b": 1, "B": 2, "w": -1, "W": -2}.get(c, 0)
        s = 1 if parts[1] == "b" else -1
        mine = set("".join(NAME[q] for q in mv[0]) for mv in gen(b, s))
        checked += 1
        if mine != legal:
            bad += 1
            if bad <= 5:
                print("MISMATCH at", parts)
                print("  only mine :", sorted(mine - legal))
                print("  only env  :", sorted(legal - mine))
        if not legal:
            break
        g = post("/move", {"game": g["game"], "move": random.choice(sorted(legal))})
finally:
    p.terminate()
print(f"checked {checked} positions, {bad} mismatches")
