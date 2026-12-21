"""Build a self-contained experiment walkthrough from aggregate SSS receipts."""

import csv
import base64
import html
import json
from pathlib import Path
import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages

root = Path("docs/benchmarks")
out = root / "explorer"
ink = "#102d44"
green = "#007769"
orange = "#b54e20"
blue = "#305caa"
mute = "#4e677c"
bg = "#f6f8fa"
purple = "#82458b"


def read(path):
    with (root / path).open() as f:
        return list(csv.DictReader(f))


def val(rows, k):
    return np.array([float(r[k]) for r in rows])


def avg(rows, k):
    return val(rows, k).mean()


def page(title, subtitle, foot, cols=2):
    fig = plt.figure(figsize=(13.4, 7.6), facecolor=bg)
    fig.text(
        0.052,
        0.93,
        f"SSS    /    ASCII SCHOOL                                    EXPERIMENT {len(pages) + 1:02d}",
        color=green,
        weight="bold",
        fontsize=12,
    )
    fig.text(0.052, 0.849, title, fontsize=25, weight="bold", color=ink)
    fig.text(0.052, 0.798, subtitle, color=mute, fontsize=13)
    fig.text(0.052, 0.053, foot, color=mute, fontsize=11.3)
    ax = fig.subplots(1, cols, squeeze=False)[0]
    fig.subplots_adjust(left=0.097, right=0.951, bottom=0.191, top=0.69, wspace=0.32)
    for a in ax:
        a.set_facecolor(bg)
        a.tick_params(length=0, pad=7, labelsize=10)
        a.grid(axis="y", color="#d6dfe7", lw=0.8)
        a.set_axisbelow(True)
        for s in a.spines.values():
            s.set_visible(False)
    pages.append((title, fig))
    return ax


def bar(a, labels, values, title, color=green, fmt=".0f"):
    a.set_title(title)
    a.bar(range(len(labels)), values, color=color, width=0.69)
    a.set_xticks(range(len(labels)), labels)
    a.set_ylim(0, max(values) * 1.14)
    for i, v in enumerate(values):
        a.text(
            i,
            v + max(values) * 0.022,
            format(v, fmt),
            ha="center",
            fontsize=10,
            weight="bold",
        )


def line(a, x, y, title, color=green):
    a.set_title(title)
    a.plot(x, y, "o-", lw=2.5, color=color)
    margin = (max(y) - min(y)) * 0.16 or 1
    a.set_ylim(min(y) - margin, max(y) + margin * 1.9)
    for i, v in enumerate(y):
        a.annotate(
            f"{v:.1f}",
            (x[i], v),
            xytext=(0, 10),
            textcoords="offset points",
            ha="center",
            fontsize=10,
            color=color,
            weight="bold",
        )


def pca(rows):
    x = np.array([[int(r[k]) for k in ("L", "D", "K", "E")] for r in rows])
    x = (x - x.mean(0)) / x.std(0)
    _, s, v = np.linalg.svd(x, full_matrices=False)
    v *= np.sign(v[np.arange(4), [3, 2, 0, 1]])[:, None]
    y = x @ v.T
    if not np.allclose(y @ v, x) or len(rows) != 11:
        raise ValueError("Invalid PCA")
    return y, 100 * s * s / (s @ s), v


def build():
    pilot = read("geometry/pilot.csv")
    g = read("geometry/retained.csv")
    a, b = page(
        "How big can a fast model be?",
        "43 passing random-weight timings on one RTX PRO 6000. Each dot represents a tested configuration.",
        "Batch one, resident weights, 2,048-token prefill. The 160B result uses only 219M active parameters. The 144B trials failed numerical checks.",
    )
    for ax, key, label in [
        (a, "total_params", "Total model size  /  billions"),
        (b, "active_params", "Active per token  /  billions"),
    ]:
        ax.axhspan(300, 700, color="#d4eee8", alpha=0.9)
        for kind, col in [(True, orange), (False, blue)]:
            rs = [r for r in pilot if bool(int(r["experts"])) == kind]
            ax.scatter(
                val(rs, key) / 1e9,
                val(rs, "median_device_tps"),
                s=52,
                c=col,
                label="MoE" if kind else "Dense",
                alpha=0.79,
            )
        ax.set_xscale("log")
        ticks = [0.125, 0.4, 2, 10, 40, 160] if ax is a else [0.125, 0.25, 0.5, 1, 2]
        ax.set_xticks(ticks, [str(t) for t in ticks])
        ax.minorticks_off()
        ax.set_xlabel(label)
        ax.set_title("Decode tokens per second")
        ax.set_ylim(0, 2350)
        ax.legend(frameon=False, loc="upper right")
    y, pct, v = pca(g)
    a, b = page(
        "Eleven designs in four dimensions",
        f"Principal components of standardized depth, width, active experts and total experts. The first pair captures {pct[:2].sum():.1f}%.",
        "Labels are design IDs from the next page. Orange marks overlapping IDs. Teal marks training profiles. PCA describes inputs, not speed.",
    )
    for ax, t in [(a, 0), (b, 2)]:
        ax.axhline(0, color="#bfcdd7", lw=0.9)
        ax.axvline(0, color="#bfcdd7", lw=0.9)
        ax.set_title(f"Components {t + 1} and {t + 2}")
        ax.set_xlabel(f"PC{t + 1}   /   {pct[t]:.1f}%")
        ax.set_ylabel(f"PC{t + 2}   /   {pct[t + 1]:.1f}%")
        seen = {}
        for i, (x, z) in enumerate(y[:, t : t + 2]):
            key = (round(x, 4), round(z, 4))
            seen.setdefault(key, []).append(i)
        for (x, z), ix in seen.items():
            ax.scatter(
                [x],
                [z],
                s=138,
                color=orange
                if len(ix) > 1
                else green
                if g[ix[0]]["focus"] == "training pilot"
                else blue,
            )
            ax.annotate(
                ", ".join(str(i + 1) for i in ix),
                (x, z),
                xytext=(0, -23 if len(ix) > 1 else 12),
                textcoords="offset points",
                ha="center",
                weight="bold",
            )
        ax.margins(0.16, 0.24)
    with (out / "components.csv").open("w") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["design", "id", "PC1", "PC2", "PC3", "PC4"])
        for i, r in enumerate(g):
            w.writerow([i + 1, r["id"], *np.round(y[i], 7)])
    (ax,) = page(
        "Which shapes are behind the points?",
        "L = layers, D = model width, K = active experts, E = total experts. Parameter counts use the inference vocabulary.",
        "Designs 8 and 11 overlap in the first projection, despite different speeds. The six related training profiles use a smaller ASCII vocabulary.",
        1,
    )
    ax.axis("off")
    rows = [
        [
            i + 1,
            r["L"],
            r["D"],
            r["K"],
            r["E"],
            f"{float(r['total']) / 1e9:.2f}",
            f"{float(r['active']) / 1e9:.2f}",
            f"{float(r['tps']):.1f}",
            r["focus"],
        ]
        for i, r in enumerate(g)
    ]
    table = ax.table(
        cellText=rows,
        colLabels=[
            "ID",
            "L",
            "D",
            "K",
            "E",
            "Total B",
            "Active B",
            "Tokens/s",
            "Study",
        ],
        colWidths=[0.055, 0.065, 0.095, 0.07, 0.07, 0.105, 0.105, 0.13, 0.20],
        cellLoc="center",
        bbox=[-0.04, -0.08, 1.06, 1.21],
    )
    table.auto_set_font_size(False)
    table.set_fontsize(11)
    for (i, j), cell in table.get_celld().items():
        cell.set_edgecolor(bg)
        cell.set_facecolor(
            ink
            if i == 0
            else ("#def2ec" if rows[i - 1][-1] == "training pilot" else "#e8eef7")
        )
        cell.set_text_props(
            color="white" if not i else ink,
            weight="bold" if j in (0, 7) or i == 0 else "normal",
        )
    a, b = page(
        "Change one design choice at a time",
        "All other shape settings in each pair stay fixed. Repeated lines show separate pairs of designs.",
        "Values are random-weight decode medians. More active experts require more work per token. A larger pool can add capacity without activating it all.",
    )
    for ax, key, title in [(a, "K", "Active experts"), (b, "E", "Total expert pool")]:
        groups = {}
        for r in g:
            groups.setdefault(tuple(r[k] for k in "LDKE" if k != key), []).append(r)
        for idx, pair in enumerate(p for p in groups.values() if len(p) == 2):
            pair.sort(key=lambda r: int(r[key]))
            yy = val(pair, "tps")
            ax.plot(
                [0, 1],
                yy,
                "o-",
                color=[green, blue, orange, purple, ink][idx % 5],
                lw=2.4,
                label=f"IDs {g.index(pair[0]) + 1} and {g.index(pair[1]) + 1}",
            )
        ax.set_xticks([0, 1], ["8", "14"] if key == "K" else ["16", "64"])
        ax.set_ylim(260, 660)
        ax.set_xlim(-0.2, 1.2)
        ax.set_title(title + "   /   tokens per second")
        ax.legend(frameon=False, fontsize=9, loc="lower left", ncol=2)
    train = read("geometry/training.csv")
    a, b = page(
        "Six shapes in short training runs",
        "One seed, 16 optimizer steps, 84,911 tokens each. Each ID refers to the matching shape on page 3.",
        "All six scored zero complete answers at this early check. The 2.90B model later scored 85 of 675 on a separate ten-round run.",
    )
    models = [r for r in train if r["experiment"] == "shapes"]
    ids = ["2", "4", "5", "6", "8", "10"]
    bar(a, ids, val(models, "training_tps"), "Training tokens per second")
    bar(
        b,
        ids,
        val(models, "peak_bytes") / 2**30,
        "Peak allocation   /   GiB",
        blue,
        ".1f",
    )
    for ax in (a, b):
        ax.set_xlabel("Design ID")
    rows = read("dense256/rounds.csv")
    a, b = page(
        "Learning continued after the early checks",
        "30.48M dense model. Every seed starts from random weights. The left curve uses training tokens and the right uses update time.",
        "Exact matches include answer endings. Time excludes evaluation and checkpoint writes. David requested continued training beyond the first ten rounds.",
    )
    for ax, key, unit, scale in [
        (a, "tokens", "Training tokens   /   millions", 1e6),
        (b, "seconds", "Training time   /   minutes", 60),
    ]:
        for seed, col in zip(["4201", "4202", "4203"], [blue, green, orange]):
            group = [r for r in rows if r["seed"] == seed]
            ax.plot(
                val(group, key) / scale,
                val(group, "exact"),
                lw=1.5,
                color=col,
                label=seed,
            )
        ax.set_xlabel(unit)
        ax.set_title("Exact answers out of 675")
        ax.set_ylim(0, 675)
        ax.legend(frameon=False, ncol=3)
    rates = read("rates/summary.csv")
    groups = [
        [r for r in rates if r["mode"] == m]
        for m in ["double", "constant", "half", "quarter", "eighth", "sixteenth"]
    ]
    xx = ["2×", "1×", "½", "¼", "⅛", "1/16"]
    a, b = page(
        "Smaller steps improved retention",
        "Each seed branches at round 256. The starting rate is 0.00055. Lines show three-seed averages on identical practice.",
        "A small update can also suppress new learning. The lowest rate retained more answers, while one eighth scored highest in each seed at round 272.",
    )
    for ax, key, label, col in [
        (a, "last", "Final exact   /   675", green),
        (b, "always", "Correct in all 16 rounds   /   675", blue),
    ]:
        line(ax, xx, [avg(g, key) for g in groups], label, col)
        ax.set_xlabel("Rate multiplier")
    a, b = page(
        "Does the model still learn new answers?",
        "Each round includes 168 new questions. On the fixed panel we count switches from wrong to correct and back.",
        "Quarter and eighth rates differ by only 0.02 fresh answers per round. These repeated observations are correlated. The blind test is sealed.",
    )
    line(
        a,
        xx,
        [avg(g, "mean_fresh") for g in groups],
        "Mean fresh exact   /   168",
        purple,
    )
    for k, label, c in [
        ("mean_gained", "Gained", green),
        ("mean_lost", "Lost", orange),
    ]:
        b.plot(xx, [avg(g, k) for g in groups], "o-", lw=2.5, color=c, label=label)
    b.set_title("Changes per round   /   fixed panel")
    b.legend(frameon=False)
    for ax in (a, b):
        ax.set_xlabel("Rate multiplier")
    widths = read("q4-study/widths256.csv")
    labels = ["Q" + str(i) for i in range(1, 9)] + ["FP32"]
    grouped = [[r for r in widths if int(r["bits"]) == i] for i in [*range(1, 9), 32]]
    a, b = page(
        "How many bits can we remove?",
        "Post-training conversion only. All formats use the same three round-256 checkpoints and BF16-autocast evaluation.",
        "Each matrix group of 32 shares one FP32 scale, adding one bit per entry on average. Parameter payload excludes optimizer and working memory.",
    )
    bar(
        a,
        labels,
        [sum(val(g, "exact")) / 3 for g in grouped],
        "Mean exact   /   675",
        green,
    )
    bar(
        b,
        labels,
        [avg(g, "parameter_bytes") / 1e6 for g in grouped],
        "Stored parameters   /   MB",
        blue,
        ".1f",
    )
    a, b = page(
        "Equal totals can hide different errors",
        "Q4 and FP32 both averaged 408.67 correct. Q4 lost six and gained six on average compared with its FP32 parent.",
        "The two plots use different axes. A gain means one previously missed answer became correct. No tool action is executed during scoring.",
    )
    for ax, lo, hi in [(a, 0, 3), (b, 2, 8)]:
        ix = np.arange(hi - lo)
        for k, shift, col in [("lost", -0.19, orange), ("gained", 0.19, green)]:
            yy = [sum(val(g, k)) / 3 for g in grouped[lo:hi]]
            ax.bar(ix + shift, yy, 0.36, color=col, label=k.title())
        ax.set_xticks(ix, labels[lo:hi])
        ax.set_title("Mean decisions changed per checkpoint")
        ax.legend(frameon=False)
    a, b = page(
        "Which skills were sensitive to rounding?",
        "Mean exact accuracy by skill, three seeds. Read each row across from Q1 to FP32.",
        "Each skill has 32 questions, except needle retrieval with 35. Performance here reflects one curriculum and a single point in training.",
    )
    fig = a.figure
    fig.subplots_adjust(left=0.164, right=0.935, bottom=0.17, top=0.728, wspace=0.66)
    names = list(dict.fromkeys(r["skill"] for r in widths))
    for ax, ss in [(a, names[:11]), (b, names[11:])]:
        grid = np.array(
            [
                [
                    100
                    * sum(val([r for r in g if r["skill"] == s], "exact"))
                    / sum(val([r for r in g if r["skill"] == s], "total"))
                    for g in grouped
                ]
                for s in ss
            ]
        )
        ax.grid(False)
        ax.imshow(grid, vmin=0, vmax=100, cmap="GnBu", aspect="auto")
        ax.set_xticks(range(len(labels)), labels, fontsize=8)
        ax.set_yticks(range(len(ss)), [s.replace("_", " ") for s in ss])
        for (r, c), value in np.ndenumerate(grid):
            ax.text(
                c,
                r,
                f"{value:.0f}",
                va="center",
                ha="center",
                fontsize=8,
                color="white" if value > 70 else ink,
            )
    phases = read("q4-study/three-seed-phases.csv")
    a, b = page(
        "What lowers peak training memory?",
        "Direct Q4, 16 rounds per seed. Maximum allocation over all three seeds. The last three methods match on all 48 candidate hashes.",
        "Serial AdamW is shared by the four bars. Recomputing and unpacking add work. Timings under concurrent GPU load cannot isolate that cost.",
    )
    labels = ["FP32", "BF16", "Recompute", "Stream"]
    groups = [
        [r for r in phases if r["mode"] == m]
        for m in ["q4-serial", "q4-both", "q4-recompute", "q4-stream"]
    ]
    bar(
        a,
        labels,
        [max(val(g, "training_bytes")) / 1e6 for g in groups],
        "Peak training allocation   /   MB",
    )
    bar(
        b,
        labels,
        [max(val(g, "round_bytes")) / 1e6 for g in groups],
        "Peak including scoring   /   MB",
        blue,
    )
    a, b = page(
        "What helped the binary model recover?",
        "One seed, 16 rounds. Each combination swaps updated values into the original binary conversion. Signs alone changed very little.",
        "One bit stores a sign. Group magnitudes and normalization weights remain FP32. These checks measure recovery after conversion, not learning from scratch.",
    )
    for ax, mode, label in [
        (a, "q1-sum4", "Q4 gradient sums"),
        (b, "q1-bf16", "BF16 gradient sums"),
    ]:
        d = json.loads((root / "q4-study" / (mode + "-4201.json")).read_text())
        bar(
            ax,
            ["Start", "Signs", "Scales", "Scales +\nnorms", "All"],
            [d["scores"][i]["exact"] for i in [0, 4, 2, 3, 7]],
            label + "   /   675",
            green if ax == a else blue,
        )
    a, b = page(
        "Which shapes should we test next?",
        "Proposed feed-forward widths by layer. Each profile has the same total hidden width across eight layers. These are design sketches.",
        "Hold residual width, data, optimizer and tokens fixed. Test deep and narrow versus shallow and wide separately. Routing is a distinct experiment.",
    )
    for ax, patterns in [
        (
            a,
            {
                "Flat": [0] * 8,
                "Widening": [-7, -5, -3, -1, 1, 3, 5, 7],
                "Narrowing": [7, 5, 3, 1, -1, -3, -5, -7],
            },
        ),
        (
            b,
            {
                "Wave": [-4, 4, -4, 4, -4, 4, -4, 4],
                "Middle wide": [-6, -2, 2, 6, 6, 2, -2, -6],
                "Stepped": [-4, -4, -4, -4, 4, 4, 4, 4],
            },
        ),
    ]:
        for (name, pattern), col in zip(patterns.items(), [green, blue, orange]):
            ax.plot(
                range(1, 9),
                2048 + np.array(pattern) * 128,
                "o-",
                color=col,
                lw=2.3,
                label=name,
            )
        ax.legend(frameon=False, ncol=3, fontsize=9, loc="upper center")
        ax.set_ylim(900, 3650)
        ax.set_title("Hidden units in each layer")
        ax.set_xlabel("Layer")
    a, b = page(
        "Do low-bit weights recover with practice?",
        "One seed. Same round 256 parent, same balanced practice, same learning rate. Each label lists weights then gradient sums.",
        "Q2 uses three values with a shared scale. Curves show continued training. Comparing with the conversion-only scores on page 9 requires care.",
    )
    records = read("q4-study/packed4201.csv")
    for ax, settings in [
        (a, [("q1-sum4", "Q1 / Q4"), ("q2-sum4", "Q2 / Q4"), ("q4-sum4", "Q4 / Q4")]),
        (b, [("q4-both", "Q4 / BF16"), ("q4-sum8", "Q4 / Q8"), ("q4-sum4", "Q4 / Q4")]),
    ]:
        for (mode, name), col in zip(settings, [orange, blue, green]):
            group = [r for r in records if r["mode"] == mode]
            ax.plot(
                val(group, "round"),
                val(group, "exact"),
                ".-",
                color=col,
                label=name,
                lw=2,
            )
        ax.legend(loc="lower right", frameon=False, fontsize=10)
        ax.set_title("Exact answers   /   675")
        ax.set_xticks([257, 260, 263, 266, 269, 272])
        ax.set_xlabel("Training round")
    a.set_ylim(0, 525)
    b.set_ylim(394, 475)
    return pct, v


pages = []


def main():
    out.mkdir(exist_ok=True)
    plt.rcParams.update(
        {
            "text.color": ink,
            "axes.labelcolor": mute,
            "axes.labelpad": 10,
            "axes.titleweight": "bold",
            "axes.titlepad": 17,
            "axes.titlesize": 13,
            "xtick.color": mute,
            "ytick.color": mute,
            "font.family": "DejaVu Sans",
        }
    )
    pct, v = build()
    images = []
    md = [
        "# ASCII School experiment atlas",
        "",
        "Use the [offline walkthrough](atlas.html) by saving the raw HTML file and opening it locally. Use the left and right arrows or the chapter menu. [Printable PDF](atlas.pdf)",
        "",
        "The PCA standardizes depth, residual width, active expert count and total expert count on the 11 retained configurations. No performance outcome enters the projection. Directions can flip sign without changing distances. [Projection data](components.csv)",
        "",
        "| Component | Explained | Depth | Width | Active experts | All experts |",
        "| --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    for i, r in enumerate(v):
        md.append(
            f"| PC{i + 1} | {pct[i]:.1f}% | " + " | ".join(f"{x:.3f}" for x in r) + " |"
        )
    with PdfPages(
        out / "atlas.pdf",
        metadata={
            "CreationDate": None,
            "ModDate": None,
            "Title": "ASCII School experiment atlas",
        },
    ) as pdf:
        for i, (title, fig) in enumerate(pages, 1):
            pdf.savefig(fig)
            img = out / f"page-{i:02d}.png"
            fig.savefig(img, dpi=120)
            images.append(
                f'<img alt="{html.escape(title)}" src="data:image/png;base64,{base64.b64encode(img.read_bytes()).decode()}">'
            )
            md.extend(["", f"## {i}. {title}", "", f"![{title}]({img.name})"])
            plt.close(fig)
    md.extend(
        [
            "",
            "## Data and reproduction",
            "",
            "[Geometry](../../MODEL-SIZE.md) · [Learning](../../ASCII-CEILING.md) · [Precision](../../ASCII-PRECISION.md) · [Rate tables](../rates/summary.csv) · [Phase receipts](../q4-study/three-seed-phases.csv)",
            "",
            "Run `python -m sss_integration.ascii_atlas` from the SSS repository root with NumPy and Matplotlib installed. The output is self-contained.",
        ]
    )
    (out / "README.md").write_text("\n".join(md) + "\n")
    opts = "".join(
        f'<option value="{i}">{i + 1}. {html.escape(t)}</option>'
        for i, (t, _) in enumerate(pages)
    )
    (out / "atlas.html").write_text(
        """<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>ASCII School experiment atlas</title><style>*{box-sizing:border-box}body{margin:0;background:#102d44;color:#fff;font:16px system-ui}main{max-width:1300px;margin:auto;padding:14px}nav{display:flex;gap:10px;align-items:center;flex-wrap:wrap;margin:10px 0 18px}select,button{font:inherit;border:0;border-radius:8px;padding:10px 15px;background:#eef4f7;color:#102d44;cursor:pointer}select{flex:1;max-width:100%;min-width:220px}button:disabled{opacity:.45}img{display:none;width:100%;border-radius:12px}img.on{display:block}progress{display:block;width:100%;accent-color:#41d5c1;height:8px;margin-top:15px}footer{padding:10px 0} @media(max-width:660px){select{flex-basis:100%;order:-1}figure{overflow:auto}img{min-width:820px}}figure{margin:0}@media print{nav,footer,progress{display:none}img{display:block;break-after:page}}</style>
<main><nav><button id="prev">Previous</button><select aria-label="Choose experiment">"""
        + opts
        + """</select><button id="next">Next</button><span aria-live="polite"></span></nav><figure>"""
        + "".join(images)
        + """</figure><progress></progress><footer>Choose a chapter or use the left and right arrow keys. On a phone, swipe across the chart for detail.</footer></main>
<script>const all=[...document.images],menu=document.querySelector('select'),bar=document.querySelector('progress'),back=document.querySelector('#prev'),forward=document.querySelector('#next');let n=0;function show(i){n=Math.max(0,Math.min(all.length-1,i));all.forEach((im,k)=>im.classList.toggle('on',k===n));menu.selectedIndex=n;bar.max=all.length;bar.value=n+1;back.disabled=n===0;forward.disabled=n===all.length-1;document.querySelector('span').textContent=(n+1)+' / '+all.length;document.querySelector('figure').scrollLeft=0}menu.onchange=()=>show(menu.selectedIndex);back.onclick=()=>show(n-1);forward.onclick=()=>show(n+1);onkeydown=e=>{if(e.target===menu)return;if(e.key==='ArrowRight')show(n+1);if(e.key==='ArrowLeft')show(n-1)};show(0)</script></html>"""
    )


if __name__ == "__main__":
    main()
