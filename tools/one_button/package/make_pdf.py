"""The cards as PDFs for a phone without a network.   python -I tools/one_button/package/make_pdf.py OUT_DIR
FLIGHT_CARD.md and BENCH_TESTS.md are the source; only what they use of markdown is read (headings, lists, tables, bold, code, paragraphs)."""
import html
import re
import subprocess
import sys
from pathlib import Path

HERE, EDGE = Path(__file__).resolve().parent, r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
CSS = """@page{size:105mm 187mm;margin:7mm}body{font:11.5pt/1.38 'Segoe UI',sans-serif;color:#111}h1{font-size:18pt;margin:0 0 6pt}h2{font-size:14pt;margin:14pt 0 4pt;border-bottom:1.5pt solid #111;break-after:avoid}
table{border-collapse:collapse;width:100%;margin:4pt 0}td,th{border:.6pt solid #777;padding:3pt 5pt;text-align:left;vertical-align:top}tr,li{break-inside:avoid}ol,ul{padding-left:18pt;margin:3pt 0}li{margin:3pt 0}
code,pre{font:9pt Consolas,monospace;background:#eee;overflow-wrap:anywhere;white-space:pre-wrap}p{margin:5pt 0}"""


def line(s):
    s = html.escape(s, quote=False)
    return re.sub(r"`([^`]+)`", r"<code>\1</code>", re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s))


def page(md):
    out, kind = [], None

    def to(k):
        nonlocal kind
        if k != kind:
            out.append({"ol": "</ol>", "ul": "</ul>", "table": "</table>", "pre": "</pre>"}.get(kind, ""))
            out.append({"ol": "<ol>", "ul": "<ul>", "table": "<table>", "pre": "<pre>"}.get(k, ""))
            kind = k
    for s in md.splitlines():
        if m := re.match(r"(#+) (.*)", s):
            to(None)
            out.append(f"<h{len(m[1])}>{line(m[2])}</h{len(m[1])}>")
        elif s.startswith("|"):
            if set(s) <= set("|- :"):
                continue
            tag = "td" if kind == "table" else "th"
            to("table")
            out.append("<tr>" + "".join(f"<{tag}>{line(c.strip())}</{tag}>" for c in s.strip("|").split("|")) + "</tr>")
        elif m := re.match(r"\d+\. (.*)", s):
            n = int(s.split(".")[0])
            to("ol")
            out.append(f'<li value="{n}">{line(m[1])}</li>')
        elif m := re.match(r"- (.*)", s):
            to("ul")
            out.append(f"<li>{line(m[1])}</li>")
        elif s.startswith("    "):
            to("pre")
            out.append(html.escape(s.strip()) + "\n")
        elif s.strip():
            to(None)
            out.append(f"<p>{line(s.strip())}</p>")
    to(None)
    return f"<!doctype html><meta charset=utf-8><style>{CSS}</style>" + "\n".join(out)


if __name__ == "__main__":
    out = Path(sys.argv[1]).resolve()
    out.mkdir(parents=True, exist_ok=True)
    for n in ("FLIGHT_CARD", "BENCH_TESTS"):
        h = out / f"{n}.html"
        h.write_text(page((HERE / f"{n}.md").read_text(encoding="utf-8")), encoding="utf-8")
        subprocess.run([EDGE, "--headless", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={out / (n + '.pdf')}", h.as_uri()], check=True, capture_output=True, timeout=90)
        print(out / f"{n}.pdf", (out / f"{n}.pdf").stat().st_size)
