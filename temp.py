def is_valid_position(x, y, w, h, M, N):
    # M = height (rows), N = width (columns)
    # rectangle must be fully inside the grid [0..M]×[0..N]
    return 0 <= x and 0 <= y and x + h <= M and y + w <= N


def is_overlapping(x, y, w, h, rects):
    for rx, ry, rw, rh in rects:
        # if one rectangle is completely to the left/right/above/below → no overlap
        if x + h <= rx or rx + rh <= x or y + w <= ry or ry + rw <= y:
            continue
        return True  # otherwise overlaps or touches
    return False


def find_rect_exact(x, y, w, h, rects):
    for i, (rx, ry, rw, rh) in enumerate(rects):
        if rx == x and ry == y and rw == w and rh == h:
            return i
    return -1


def find_rect_top_left(x, y, rects):
    for i, (rx, ry, rw, rh) in enumerate(rects):
        if rx == x and ry == y:
            return i
    return -1


def process(M, N, cmds):
    rects = []
    invalid = []

    for cmd in cmds:
        p = cmd.split()
        op = p[0]
        x, y, w, h = map(int, p[1:])

        if op == "draw":
            if not is_valid_position(x, y, w, h, M, N) or is_overlapping(x, y, w, h, rects):
                invalid.append(cmd)
            else:
                rects.append((x, y, w, h))

        elif op == "remove":
            i = find_rect_exact(x, y, w, h, rects)
            if i == -1:
                invalid.append(cmd)
            else:
                rects.pop(i)

        elif op == "shrink":
            i = find_rect_top_left(x, y, rects)
            if i == -1:
                invalid.append(cmd)
                continue
            rx, ry, rw, rh = rects[i]
            if w >= rw or h >= rh:
                invalid.append(cmd)
                continue
            # shrinking never creates new overlap, so just replace
            rects[i] = (x, y, w, h)

        elif op == "extend":
            i = find_rect_top_left(x, y, rects)
            if i == -1:
                invalid.append(cmd)
                continue
            rx, ry, rw, rh = rects[i]
            if w <= rw or h <= rh:
                invalid.append(cmd)
                continue
            if (not is_valid_position(x, y, w, h, M, N) or
                is_overlapping(x, y, w, h, rects[:i] + rects[i + 1:])):
                invalid.append(cmd)
                continue
            rects[i] = (x, y, w, h)

        else:
            invalid.append(cmd)

    return invalid, len(rects)


# -------- main ----------
if __name__ == "__main__":
    M, N = map(int, input().split())  # M=height, N=width
    C = int(input())
    cmds = [input().strip() for _ in range(C)]

    bad, count = process(M, N, cmds)
    for c in bad:
        print(c)
    print(count)
