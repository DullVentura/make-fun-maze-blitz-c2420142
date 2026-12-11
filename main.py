# 64-Maze Blitz solver: exact shortest path per maze.
# Reads the sole /input/<id>.in file, writes /output/<id>.out.
# Strategy per maze, chosen by wall density:
#  - open mazes: bidirectional BFS where each frontier is one Python
#    big-int bitmask (the newline byte of each row is the wall column,
#    so shifts never wrap); expanding a whole layer is a few C-level
#    big-int shifts/ors/ands regardless of frontier width.
#  - corridor mazes (most cells are walls, paths are long and thin):
#    bidirectional cell BFS on a flat bytearray, expanding the smaller
#    frontier, which beats paying full-grid big-int ops per layer.
from os import listdir

_TBL = bytes.maketrans(b".#SE\n", b"10110")


def cell_bfs(block, W, s, e):
    grid = bytearray(b"\n" * W + block + b"\n" * W)
    s += W
    e += W
    grid[s] = 1
    grid[e] = 2
    qa = [s]
    qb = [e]
    da = db = 0
    while qa and qb:
        if len(qa) <= len(qb):
            da += 1
            nq = []
            ap = nq.append
            for x in qa:
                n = x - 1
                v = grid[n]
                if v > 35:
                    grid[n] = 1
                    ap(n)
                elif v == 2:
                    return da + db
                n = x + 1
                v = grid[n]
                if v > 35:
                    grid[n] = 1
                    ap(n)
                elif v == 2:
                    return da + db
                n = x - W
                v = grid[n]
                if v > 35:
                    grid[n] = 1
                    ap(n)
                elif v == 2:
                    return da + db
                n = x + W
                v = grid[n]
                if v > 35:
                    grid[n] = 1
                    ap(n)
                elif v == 2:
                    return da + db
            qa = nq
        else:
            db += 1
            nq = []
            ap = nq.append
            for x in qb:
                n = x - 1
                v = grid[n]
                if v > 35:
                    grid[n] = 2
                    ap(n)
                elif v == 1:
                    return da + db
                n = x + 1
                v = grid[n]
                if v > 35:
                    grid[n] = 2
                    ap(n)
                elif v == 1:
                    return da + db
                n = x - W
                v = grid[n]
                if v > 35:
                    grid[n] = 2
                    ap(n)
                elif v == 1:
                    return da + db
                n = x + W
                v = grid[n]
                if v > 35:
                    grid[n] = 2
                    ap(n)
                elif v == 1:
                    return da + db
            qb = nq
    return -1


def bit_bfs(block, W, M, s, e):
    openm = int(block.translate(_TBL), 2)
    fa = 1 << (M - 1 - s)
    fb = 1 << (M - 1 - e)
    va = fa
    vb = fb
    ua = openm ^ fa
    ub = openm ^ fb
    da = db = 0
    while fa and fb:
        fa = ((fa << 1) | (fa >> 1) | (fa << W) | (fa >> W)) & ua
        da += 1
        if fa & vb:
            return da + db
        if not fa:
            break
        ua ^= fa
        va |= fa
        fb = ((fb << 1) | (fb >> 1) | (fb << W) | (fb >> W)) & ub
        db += 1
        if fb & va:
            return da + db
        ub ^= fb
        vb |= fb
    return -1


def main():
    name = listdir("/input")[0]
    with open("/input/" + name, "rb") as f:
        data = f.read()
    out = []
    pos = data.find(b"\n") + 1
    total = int(data[:pos - 1])
    for _ in range(total):
        sp = data.find(b" ", pos)
        nl = data.find(b"\n", sp)
        rows = int(data[pos:sp])
        cols = int(data[sp + 1:nl])
        pos = nl + 1
        width = cols + 1
        size = rows * width
        block = data[pos:pos + size]
        pos += size
        s = block.find(b"S")
        e = block.find(b"E")
        sr, sc = divmod(s, width)
        er, ec = divmod(e, width)
        if abs(sr - er) + abs(sc - ec) == 1:
            out.append("1")
        elif block.count(35) * 5 > rows * cols * 2:
            # More than 40% walls: corridor maze, cell BFS wins.
            out.append(str(cell_bfs(block, width, s, e)))
        else:
            out.append(str(bit_bfs(block, width, size, s, e)))
    with open("/output/" + name[:-3] + ".out", "w") as f:
        f.write("\n".join(out) + "\n")


main()
