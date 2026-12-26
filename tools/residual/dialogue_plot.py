"""Render standalone learning curves and treatment comparisons from audited counts."""

from html import escape

from .dialogue_audit import audit, ARCH, ROOT

INK, SUB, GRID, BG = "#102945", "#435972", "#dfe7ed", "#f4f7fa"
TEAL, BLUE, AMBER = "#007260", "#2352ad", "#b14819"
OLIVE = "#457057"


class Page:
    def __init__(self, title, description, height):
        self.s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1160 {height}" '
                  f'width="1160" height="{height}" role="img">',
                  f'<title>{escape(title)}</title><desc>{escape(description)}</desc>',
                  '<g font-family="DejaVu Sans, sans-serif">']
        self.box(0, 0, 1160, height, BG)
        self.text(35, 36, "SSS    /    30M LANGUAGE STUDY                                      "
                  "                                              DEVELOPMENT    ·    SEED 7310", 14, SUB, 700)
        self.text(35, 83, title, 31, INK, 700)
        self.text(35, 114, description, 17, SUB)

    def text(self, x, y, s, size=15, color=INK, bold=400, anchor="start"):
        self.s.append(f'<text x="{x}" y="{y}" fill="{color}" font-weight="{bold}" '
                      f'text-anchor="{anchor}" font-size="{size}">{escape(str(s))}</text>')

    def box(self, x, y, w, h, fill, r=0):
        self.s.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}"/>')

    def line(self, coords, color=GRID, w=1, dash="none", dots=False):
        points = " ".join(f"{x:.2f},{y:.2f}" for x, y in coords)
        self.s.append(f'<polyline points="{points}" stroke-width="{w}" stroke="{color}" '
                      f'fill="none" stroke-dasharray="{dash}" stroke-linejoin="round"/>')
        if dots:
            for x, y in coords:
                self.s.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="3.2" fill="{color}" stroke="white"/>')

    def key(self, x, y, name, color, dash="none"):
        self.line([(x, y-5), (x+33, y-5)], color, 3, dash)
        self.text(x+42, y, name, 16, color, 700)

    def end(self):
        return "\n".join(self.s+["</g>", "</svg>", ""])


def curves(data):
    p = Page("After explanation practice stops", "Both models kept improving at finding the object. Their exact explanations fell to zero.", 913)
    p.key(44, 154, "Stop after 640", TEAL)
    p.key(299, 154, "Keep explaining", BLUE, "9 4")
    p.key(580, 154, "Answers only throughout", AMBER, "4 4")
    p.text(1109, 154, "Shading follows the switch", 14, SUB, 400, "end")
    for i, arch in enumerate(ARCH):
        x = 28+559*i
        p.box(x, 183, 543, 636, "white", 12)
        p.text(x+23, 219, ("Standard sequence model", "Sentence packet model")[i], 22, INK, 700)
        runs = data["moves"][arch]
        for j, (metric, field, name, peak) in enumerate((
            ("answer", "groups", "All eight locations correct  /  48 groups", 48),
            ("why", "items", "Exact explanations  /  384 questions", 144),
        )):
            top = 276+j*276
            left = x+57
            p.text(x+23, top-19, name, 16, INK, 700)
            def X(t):
                return left+454*(t-128)/1024
            def Y(m):
                return top+186-(m*186/peak)
            p.box(X(640), top, X(1152)-X(640), 186, "#edf7f3")
            for v in range(0, peak+1, peak//4):
                p.line([(left, Y(v)), (X(1152), Y(v))])
                p.text(left-10, Y(v)+5, v, 13, SUB, 400, "end")
            for t in (128, 384, 640, 896, 1152):
                p.text(X(t), top+22+186, f"{t:,}", 13, TEAL if t == 640 else SUB,
                       700 if t == 640 else 400, "middle")
            p.line([(X(640), top), (X(640), Y(0))], TEAL, 1.5, "4 4")
            for arm, color, dash in (("never", AMBER, "4 4"), ("always", BLUE, "9 4"), ("early", TEAL, "none")):
                pts = [(X(r["step"]), Y(r[metric][field])) for r in runs[arm] if r["step"] >= 128]
                if any(y < top for _, y in pts):
                    raise ValueError("Plot range")
                p.line(pts, color, 3, dash, True)
        p.text(x+271, 801, "Controlled training updates", 14, SUB, 400, "middle")
    p.text(36, 852, "The location comes first. The model then gets the same follow-up question and its own previous reply.", 16)
    p.text(36, 882, "The lower charts show the observed range up to 144. A correct explanation must match through the stop token.", 15, SUB)
    return p.end()


def comparison(data):
    p = Page("When should a model practice explaining?", "Location groups require eight correct replies. Explanation counts score individual follow-up replies.", 804)
    p.box(25, 145, 1110, 537, "white", 12)
    p.text(49, 182, "Practice schedule", 17, INK, 700)
    p.text(340, 182, "Weight over time", 16, INK, 700, "middle")
    p.text(707, 182, "Location groups  /  48", 17, INK, 700, "middle")
    p.text(1023, 182, "Reasons  /  384", 17, INK, 700, "middle")
    p.text(241, 208, "129", 13, SUB)
    p.text(340, 208, "640", 13, SUB, 400, "middle")
    p.text(440, 208, "1,152", 13, SUB, 400, "end")
    p.key(504, 208, "Sequence", BLUE)
    p.key(704, 208, "Packet", TEAL)
    p.text(1023, 208, "Sequence     Packet", 14, SUB, 400, "middle")
    for i, (arm, name) in enumerate((
        ("never", "Never"), ("always", "Throughout"), ("early", "Early only"),
        ("late", "Late only"), ("fade", "Fade out"), ("alternate", "Alternate"),
        ("return", "Stop and return"), ("reset", "Early + reset"),
    )):
        y = 245+55*i
        if arm == "early":
            p.box(34, y-26, 1091, 52, "#edf7f3", 5)
        p.text(49, y+5, name, 16, INK, 700 if arm in ("early", "late") else 400)
        from sss.suites.ascii_school.move_dialogue import weight
        p.box(241, y-11, 198, 22, "#e7edf1", 2)
        for k in range(64):
            c = weight(arm, 137+k*16)
            if c:
                p.box(241+198*k/64, y+11-22*c, 3.15, 22*c, "#465e77")
        p.line([(340, y-13), (340, y+13)], "#a5b6c4", 1.4)
        for a, (model, color) in enumerate(zip(ARCH, (BLUE, TEAL))):
            r = data["moves"][model][arm][-1]
            value = r["answer"]["groups"]
            mid = y-10+20*a
            p.box(505, mid-6, 384, 12, "#edf0f5", 2)
            p.box(505, mid-6, value*8, 12, color, 2)
            p.text(515+value*8, mid+5, value, 14, color, 700)
            p.text(976+a*90, y+6, r["why"]["items"], 18, color, 700, "middle")
    p.text(38, 716, "Every model had 128 answer-only warmup updates. The last six schedules use equal total explanation weight.", 16)
    p.text(38, 746, "Reset clears optimizer history at 640. All scores use the final update at 1,152 without selecting the best checkpoint.", 15, SUB)
    p.text(38, 775, "The same 48 development scenes are reused. Differences across initializations still need replication.", 15, SUB)
    return p.end()


if __name__ == "__main__":
    results = audit()
    (ROOT/"retention.svg").write_text(curves(results))
    (ROOT/"schedules.svg").write_text(comparison(results))
