"""Ada's deterministic drawing toolkit: exact-count SVG manipulatives.

Standard library only. Every visual is drawn by rule from the number
itself -- never AI-generated. Each function returns a self-contained SVG
string with a <desc> text description for screen readers. Color is never
the only signal: count, position, and labels carry the meaning, and no
red-on-green encoding is used.
"""
import math

INK = "#1a1a2e"
FILL = "#2e6fb7"
EMPTY = "#ffffff"
GRID = "#9aa5b1"


def _svg(width, height, desc, body):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" '
        f'height="{height}" viewBox="0 0 {width} {height}" role="img">'
        f"<desc>{desc}</desc>{body}</svg>"
    )


def ten_frame(n):
    """Ten-frame(s) showing exactly n dots (0 <= n <= 20; double frame >10)."""
    if not 0 <= n <= 20:
        raise ValueError("ten_frame supports 0..20")
    frames = 1 if n <= 10 else 2
    cell, gap = 40, 16
    width = frames * 5 * cell + (frames - 1) * gap + 8
    height = 2 * cell + 8
    parts, placed = [], 0
    for f in range(frames):
        x0 = 4 + f * (5 * cell + gap)
        for i in range(10):
            row, col = divmod(i, 5)
            x, y = x0 + col * cell, 4 + row * cell
            parts.append(
                f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" '
                f'fill="{EMPTY}" stroke="{INK}" stroke-width="2"/>'
            )
            if placed < n:
                parts.append(
                    f'<circle class="dot" cx="{x + cell // 2}" '
                    f'cy="{y + cell // 2}" r="13" fill="{FILL}" '
                    f'stroke="{INK}" stroke-width="2"/>'
                )
                placed += 1
    if n <= 10:
        desc = f"A ten-frame with {n} dot{'s' if n != 1 else ''}: {n}."
    else:
        desc = f"A full ten-frame plus {n - 10} more dots: ten and {n - 10} makes {n}."
    return _svg(width, height, desc, "".join(parts))


def dot_array(n, cols=5):
    """Exactly n dots in rows of `cols`."""
    if n < 0 or cols < 1:
        raise ValueError("n >= 0 and cols >= 1 required")
    rows = math.ceil(n / cols) if n else 0
    step, r = 44, 15
    width, height = cols * step + 8, max(rows, 1) * step + 8
    parts = []
    for i in range(n):
        row, col = divmod(i, cols)
        cx, cy = 4 + col * step + step // 2, 4 + row * step + step // 2
        parts.append(
            f'<circle class="dot" cx="{cx}" cy="{cy}" r="{r}" '
            f'fill="{FILL}" stroke="{INK}" stroke-width="2"/>'
        )
    return _svg(width, height, f"An array of exactly {n} dots.", "".join(parts))


def number_line(start, end, step=1, mark=None):
    """Number line from start to end with exact intervals; optional mark."""
    if step <= 0 or end <= start:
        raise ValueError("need end > start and step > 0")
    count = round((end - start) / step)
    if abs(start + count * step - end) > 1e-9:
        raise ValueError("step must divide the range exactly")
    margin, span, height = 30, 480, 70
    width = span + 2 * margin
    parts = [
        f'<line x1="{margin}" y1="30" x2="{margin + span}" y2="30" '
        f'stroke="{INK}" stroke-width="3"/>'
    ]
    for i in range(count + 1):
        x = margin + span * i / count
        v = start + i * step
        label = f"{v:g}"
        parts.append(
            f'<line class="tick" x1="{x:.2f}" y1="20" x2="{x:.2f}" y2="40" '
            f'stroke="{INK}" stroke-width="2"/>'
            f'<text x="{x:.2f}" y="60" font-size="15" text-anchor="middle" '
            f'fill="{INK}">{label}</text>'
        )
    desc = f"A number line from {start:g} to {end:g}, counting by {step:g}."
    if mark is not None:
        if not start <= mark <= end:
            raise ValueError("mark outside the line")
        x = margin + span * (mark - start) / (end - start)
        parts.append(
            f'<circle class="mark" cx="{x:.2f}" cy="30" r="8" '
            f'fill="{FILL}" stroke="{INK}" stroke-width="2"/>'
        )
        desc += f" A marker sits at {mark:g}."
    return _svg(width, height, desc, "".join(parts))


def fraction_bar(numer, denom):
    """Bar split into exactly `denom` equal parts, `numer` shaded."""
    if denom < 1 or not 0 <= numer <= denom:
        raise ValueError("need 0 <= numer <= denom, denom >= 1")
    width, height = 480, 64
    part = width / denom
    parts = []
    for i in range(denom):
        fill = FILL if i < numer else EMPTY
        cls = "part shaded" if i < numer else "part"
        parts.append(
            f'<rect class="{cls}" x="{i * part:.4f}" y="4" '
            f'width="{part:.4f}" height="56" fill="{fill}" '
            f'stroke="{INK}" stroke-width="2"/>'
        )
    desc = (
        f"A bar split into {denom} exactly equal parts, "
        f"{numer} shaded: {numer}/{denom}."
    )
    return _svg(width + 2, height, desc, "".join(parts))


def base_ten_blocks(n):
    """Hundred-flats, ten-rods, and ones for 0 <= n <= 999, exact counts."""
    if not 0 <= n <= 999:
        raise ValueError("base_ten_blocks supports 0..999")
    hundreds, tens, ones = n // 100, (n % 100) // 10, n % 10
    parts, x = [], 4
    unit = 10
    for _ in range(hundreds):
        for r in range(10):
            for c in range(10):
                parts.append(
                    f'<rect class="unit" x="{x + c * unit}" y="{4 + r * unit}" '
                    f'width="{unit}" height="{unit}" fill="{FILL}" '
                    f'stroke="{INK}" stroke-width="0.5"/>'
                )
        x += 10 * unit + 16
    for _ in range(tens):
        for r in range(10):
            parts.append(
                f'<rect class="unit" x="{x}" y="{4 + r * unit}" '
                f'width="{unit}" height="{unit}" fill="{FILL}" '
                f'stroke="{INK}" stroke-width="0.5"/>'
            )
        x += unit + 8
    for i in range(ones):
        parts.append(
            f'<rect class="unit" x="{x}" y="{4 + i * unit}" '
            f'width="{unit}" height="{unit}" fill="{FILL}" '
            f'stroke="{INK}" stroke-width="0.5"/>'
        )
    width = max(x + unit + 4, 120)
    desc = (
        f"Base-ten blocks for {n}: {hundreds} hundred-flat(s), "
        f"{tens} ten-rod(s), {ones} one(s)."
    )
    return _svg(width, 112, desc, "".join(parts))


def plot_function(func, x_min=-10, x_max=10, y_min=-10, y_max=10, samples=200):
    """Coordinate plane with the curve y=func(x) plotted from the function."""
    if x_max <= x_min or y_max <= y_min or samples < 2:
        raise ValueError("bad domain/range/samples")
    size, margin = 420, 30
    width = height = size + 2 * margin

    def px(x):
        return margin + size * (x - x_min) / (x_max - x_min)

    def py(y):
        return margin + size * (y_max - y) / (y_max - y_min)

    parts = []
    for gx in range(math.ceil(x_min), math.floor(x_max) + 1):
        w = 2 if gx == 0 else 0.6
        parts.append(
            f'<line x1="{px(gx):.2f}" y1="{margin}" x2="{px(gx):.2f}" '
            f'y2="{margin + size}" stroke="{GRID if gx else INK}" '
            f'stroke-width="{w}"/>'
        )
    for gy in range(math.ceil(y_min), math.floor(y_max) + 1):
        w = 2 if gy == 0 else 0.6
        parts.append(
            f'<line x1="{margin}" y1="{py(gy):.2f}" x2="{margin + size}" '
            f'y2="{py(gy):.2f}" stroke="{GRID if gy else INK}" '
            f'stroke-width="{w}"/>'
        )
    points = []
    for i in range(samples + 1):
        x = x_min + (x_max - x_min) * i / samples
        try:
            y = func(x)
        except (ValueError, ZeroDivisionError, OverflowError):
            continue
        if y_min <= y <= y_max:
            points.append(f"{px(x):.2f},{py(y):.2f}")
    parts.append(
        f'<polyline class="curve" points="{" ".join(points)}" fill="none" '
        f'stroke="{FILL}" stroke-width="3"/>'
    )
    desc = (
        f"Coordinate plane, x from {x_min:g} to {x_max:g}, "
        f"y from {y_min:g} to {y_max:g}, with the function curve plotted "
        f"from its equation at {len(points)} points."
    )
    return _svg(width, height, desc, "".join(parts))
