"""
Makes Project_Track.pdf from Project_Track.md (a small Markdown reader: headings, tables, lists with
check boxes, code blocks, bold, code and crossed-out text), printed to PDF by Microsoft Edge.
Copies both files into the folder "The Last Cipher of Eden".

Run from the DTI413 Project folder:
    python make_track_pdf.py
"""
import base64
import html
import os
import re
import shutil
import subprocess
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "Project_Track.md")
PDF = os.path.join(HERE, "Project_Track.pdf")
COPY_TO = os.path.join(HERE, "The Last Cipher of Eden")
LOGO = os.path.join(HERE, "Logo", "eden_logo_256.png")
EDGE = [r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"]


def inline(text):
    text = html.escape(text, quote=False)
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"~~([^~]+)~~", r"<s>\1</s>", text)
    return text


def to_html(md):
    out, lines, i = [], md.splitlines(), 0
    while i < len(lines):
        line = lines[i]
        if line.startswith("```"):
            i += 1
            code = []
            while i < len(lines) and not lines[i].startswith("```"):
                code.append(html.escape(lines[i]))
                i += 1
            out.append("<pre>" + "\n".join(code) + "</pre>")
        elif line.startswith("#"):
            level = len(line) - len(line.lstrip("#"))
            out.append(f"<h{level}>{inline(line[level:].strip())}</h{level}>")
        elif line.strip() == "---":
            out.append("<hr>")
        elif line.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not all(set(c) <= {"-", ":"} for c in cells):
                    rows.append(cells)
                i += 1
            i -= 1
            head = "".join(f"<th>{inline(c)}</th>" for c in rows[0])
            body = "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in rows[1:])
            out.append(f"<table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>")
        elif re.match(r"^(\d+\.|-)\s", line):
            ordered = bool(re.match(r"^\d+\.", line))
            items = []
            while i < len(lines) and (re.match(r"^(\d+\.|-)\s", lines[i]) or lines[i].startswith("      ")):
                if lines[i].startswith("      ") and items:
                    sub = lines[i].strip()
                    if sub.startswith("- "):
                        items[-1][1].append(sub[2:])
                    else:
                        if items[-1][1]:
                            items[-1][1][-1] += " " + sub
                        else:
                            items[-1][0] += " " + sub
                else:
                    items.append([re.sub(r"^(\d+\.|-)\s", "", lines[i]), []])
                i += 1
            i -= 1
            tag = "ol" if ordered else "ul"
            parts = []
            for text, subs in items:
                box = ""
                if text.startswith("[x] "):
                    box, text = '<span class="box done">&#10003;</span>', text[4:]
                elif text.startswith("[ ] "):
                    box, text = '<span class="box"></span>', text[4:]
                sub_html = ""
                if subs:
                    sub_items = []
                    for s in subs:
                        b = ""
                        if s.startswith("[x] "):
                            b, s = '<span class="box done">&#10003;</span>', s[4:]
                        elif s.startswith("[ ] "):
                            b, s = '<span class="box"></span>', s[4:]
                        sub_items.append(f"<li>{b}{inline(s)}</li>")
                    sub_html = "<ul>" + "".join(sub_items) + "</ul>"
                cls = ' class="check"' if box else ""
                parts.append(f"<li{cls}>{box}{inline(text)}{sub_html}</li>")
            out.append(f"<{tag}>" + "".join(parts) + f"</{tag}>")
        elif line.strip():
            para = [line.strip()]
            while i + 1 < len(lines) and lines[i + 1].strip() and not re.match(r"^(#|\||-|\d+\.|```)", lines[i + 1]):
                i += 1
                para.append(lines[i].strip())
            out.append("<p>" + inline(" ".join(para)) + "</p>")
        i += 1
    return "\n".join(out)


def main():
    md = open(SRC, encoding="utf-8").read()
    logo = "data:image/png;base64," + base64.b64encode(open(LOGO, "rb").read()).decode() if os.path.exists(LOGO) else ""
    page = f"""<!doctype html><html><head><meta charset="utf-8"><title>Project Track</title>
<style>
  @page {{ size: A4; margin: 16mm 15mm 16mm 15mm; }}
  body {{ font-family: "Segoe UI", Arial, sans-serif; font-size: 10.5pt; color: #1b1f33; line-height: 1.45; }}
  .bg {{ position: fixed; top: 50%; left: 50%; width: 120mm; height: 120mm; margin: -60mm 0 0 -60mm;
         opacity: 0.06; background: url('{logo}') center / contain no-repeat; z-index: -1; }}
  h1 {{ color: #14182b; font-size: 21pt; margin: 0 0 4pt; border-bottom: 3px solid #c9a24b; padding-bottom: 6pt; }}
  h2 {{ color: #14182b; font-size: 14.5pt; margin: 16pt 0 6pt; border-bottom: 1.5px solid #c9a24b; padding-bottom: 3pt;
        page-break-after: avoid; }}
  h3 {{ color: #2e3763; font-size: 11.5pt; margin: 12pt 0 4pt; page-break-after: avoid; }}
  p {{ margin: 3pt 0; }}
  hr {{ border: none; border-top: 1px solid #d8d2bf; margin: 10pt 0; }}
  table {{ border-collapse: collapse; width: 100%; margin: 6pt 0 8pt; font-size: 9.5pt; page-break-inside: avoid; }}
  th {{ background: #14182b; color: #e8e2cf; text-align: left; padding: 4pt 6pt; }}
  td {{ border-bottom: 1px solid #ddd6c2; padding: 4pt 6pt; vertical-align: top; }}
  tr:nth-child(even) td {{ background: #faf7ee; }}
  ul, ol {{ margin: 3pt 0 6pt; padding-left: 20pt; }}
  li {{ margin: 2pt 0; }}
  li.check {{ list-style: none; margin-left: -16pt; }}
  li.check > ul {{ margin-left: 22pt; }}
  .box {{ display: inline-block; width: 9pt; height: 9pt; border: 1.3px solid #2e3763; border-radius: 2pt;
          margin-right: 6pt; vertical-align: -1pt; text-align: center; font-size: 7.5pt; line-height: 9pt; }}
  .box.done {{ background: #c9a24b; border-color: #a8853a; color: #14182b; font-weight: bold; }}
  code {{ font-family: Consolas, monospace; font-size: 9pt; background: #f1ecdd; padding: 0 3pt; border-radius: 2pt; }}
  pre {{ font-family: Consolas, monospace; font-size: 9pt; background: #14182b; color: #e8e2cf; padding: 6pt 8pt;
         border-radius: 4pt; }}
  s {{ color: #8a8fa8; }}
</style></head><body><div class="bg"></div>
{to_html(md)}
</body></html>"""
    edge = next((p for p in EDGE if os.path.exists(p)), None)
    if not edge:
        raise SystemExit("Microsoft Edge was not found.")
    work = tempfile.mkdtemp(prefix="eden_track_")
    try:
        page_path = os.path.join(work, "track.html")
        open(page_path, "w", encoding="utf-8").write(page)
        subprocess.run([edge, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                        f"--user-data-dir={os.path.join(work, 'profile')}", f"--print-to-pdf={PDF}",
                        "file:///" + page_path.replace("\\", "/")], capture_output=True, timeout=120)
    finally:
        shutil.rmtree(work, ignore_errors=True)
    size = os.path.getsize(PDF) if os.path.exists(PDF) else 0
    pages = open(PDF, "rb").read().count(b"/Type /Page") - open(PDF, "rb").read().count(b"/Type /Pages") if size else 0
    print(f"written Project_Track.pdf ({size // 1024} KB, about {pages} pages)")
    os.makedirs(COPY_TO, exist_ok=True)
    for f in (SRC, PDF):
        shutil.copy(f, COPY_TO)
    print("copied Project_Track.md and Project_Track.pdf to " + os.path.basename(COPY_TO))


if __name__ == "__main__":
    main()
