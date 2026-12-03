import json, os, sys, urllib.request as r

ENV_URL = os.environ.get("MAKEFUN_ENV_URL")
FILES = "abcdefgh"
S = {FILES[(i % 4) * 2 + (i // 4) % 2] + str(i // 4 + 1): i for i in range(32)}
RS = {v: k for k, v in S.items()}

def post(p, b):
    req = r.Request(ENV_URL + p, json.dumps(b).encode(), {"Content-Type": "application/json"})
    return json.loads(r.urlopen(req).read())

def get_neighbors(i, color, is_king):
    r, f = i // 4, i % 4
    dirs = []
    if color == 'b' or is_king:
        if r % 2 == 0: dirs.extend([(1, 0), (1, -1)])
        else: dirs.extend([(1, 0), (1, 1)])
    if color == 'w' or is_king:
        if r % 2 == 0: dirs.extend([(-1, 0), (-1, -1)])
        else: dirs.extend([(-1, 0), (-1, 1)])
    res = [nr * 4 + nf for dr, df in dirs if (nr := r + dr) in range(8) and (nf := f + df) in range(4)]
    return res

def get_jump_neighbors(i, color, is_king):
    r, f = i // 4, i % 4
    dirs = []
    if color == 'b' or is_king: dirs.extend([(2, 1), (2, -1)])
    if color == 'w' or is_king: dirs.extend([(-2, 1), (-2, -1)])
    res = []
    for dr, df in dirs:
        nr, nf = r + dr, f + df
        if nr in range(8) and nf in range(4):
            mf = f if df > 0 else f - 1
            if r % 2: mf = f + 1 if df > 0 else f
            res.append((nr * 4 + nf, (r + dr // 2) * 4 + mf))
    return res

def evaluate(pos, color):
    score = 0
    for c in pos:
        if c == 'b': score += 10
        elif c == 'B': score += 15
        elif c == 'w': score -= 10
        elif c == 'W': score -= 15
    return score if color == 'b' else -score

def solve(pos, color, depth, alpha, beta):
    if depth == 0: return evaluate(pos, color), None
    moves = []
    def find_jumps(curr_pos, sq, c, is_k, path):
        found = False
        for next_sq, mid_sq in get_jump_neighbors(sq, c, is_k):
            if curr_pos[next_sq] == '.' and curr_pos[mid_sq].lower() == ('w' if c == 'b' else 'b'):
                found = True
                new_pos = list(curr_pos)
                new_pos[next_sq] = new_pos[sq]
                new_pos[sq] = '.'
                new_pos[mid_sq] = '.'
                if (c == 'b' and next_sq // 4 == 7 and not is_k) or (c == 'w' and next_sq // 4 == 0 and not is_k):
                    moves.append(("".join(path + [RS[next_sq]]), "".join(new_pos)))
                else:
                    if not find_jumps(new_pos, next_sq, c, is_k, path + [RS[next_sq]]):
                        moves.append(("".join(path + [RS[next_sq]]), "".join(new_pos)))
        return found
    has_jumps = False
    for i, p in enumerate(pos):
        if p.lower() == color:
            if find_jumps(list(pos), i, color, p.isupper(), [RS[i]]): has_jumps = True
    if not has_jumps:
        for i, p in enumerate(pos):
            if p.lower() == color:
                for next_sq in get_neighbors(i, color, p.isupper()):
                    if pos[next_sq] == '.':
                        new_pos = list(pos)
                        piece = new_pos[i]
                        if color == 'b' and next_sq // 4 == 7: piece = 'B'
                        if color == 'w' and next_sq // 4 == 0: piece = 'W'
                        new_pos[next_sq], new_pos[i] = piece, '.'
                        moves.append((RS[i] + RS[next_sq], "".join(new_pos)))
    if not moves: return -1000, None
    best_move = moves[0][0]
    for move_str, next_p in moves:
        val, _ = solve(next_p, 'w' if color == 'b' else 'b', depth - 1, -beta, -alpha)
        val = -val
        if val > alpha: alpha, best_move = val, move_str
        if alpha >= beta: break
    return alpha, best_move

while True:
    try:
        g = post("/game", {})
        if g["status"] == "done": break
        while g["status"] == "your_move":
            m0 = g["legal_moves"][0]
            color = g["position"][S[m0[:2]]].lower()
            _, move = solve(g["position"], color, 4, -2000, 2000)
            if move not in g["legal_moves"]: move = g["legal_moves"][0]
            g = post("/move", {"game": g["game"], "move": move})
    except: break
