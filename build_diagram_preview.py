"""Builds Eden_Design_Diagrams.html (a page that draws every diagram) from Eden_Design_Diagrams.md.
Run:  python build_diagram_preview.py
"""
import html
import re

md = open("Eden_Design_Diagrams.md", encoding="utf8").read()
parts = re.split(r"```mermaid\n(.*?)```", md, flags=re.S)
body = []
for i, part in enumerate(parts):
    if i % 2:  # mermaid code
        body.append(f'<pre class="mermaid">{html.escape(part)}</pre>')
    else:
        for line in part.splitlines():
            m = re.match(r"(#+) (.*)", line)
            if m and len(m.group(1)) > 1:
                n = len(m.group(1))
                body.append(f"<h{n}>{html.escape(m.group(2))}</h{n}>")

page = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>The Last Cipher of Eden - Design Diagrams</title>
<style>
 body {{ font-family: "Times New Roman", serif; margin: 24px; background: #fff; color: #000; }}
 h1 {{ text-align: center; }}
 h2 {{ border-bottom: 1px solid #999; margin-top: 40px; }}
 pre.mermaid {{ text-align: center; background: #fff; }}
 #errors {{ color: #b00020; white-space: pre-wrap; }}
</style></head><body>
<h1>The Last Cipher of Eden - Design Diagrams</h1>
<div id="errors"></div>
{chr(10).join(body)}
<script src="https://cdn.jsdelivr.net/npm/mermaid@10.9.1/dist/mermaid.min.js"></script>
<script>
 mermaid.initialize({{ startOnLoad: false, theme: "neutral", securityLevel: "loose" }});
 (async () => {{
   const blocks = document.querySelectorAll("pre.mermaid");
   let n = 0, bad = [];
   for (const b of blocks) {{
     n++;
     try {{ await mermaid.parse(b.textContent); }} catch (e) {{ bad.push("Diagram " + n + ": " + e.message); }}
   }}
   document.getElementById("errors").textContent = bad.join("\\n");
   document.body.dataset.checked = blocks.length + " diagrams, " + bad.length + " errors";
   await mermaid.run({{ querySelector: "pre.mermaid" }});
 }})();
</script>
</body></html>
"""
open("Eden_Design_Diagrams.html", "w", encoding="utf8").write(page)
print("written Eden_Design_Diagrams.html with", len(parts) // 2, "diagrams")
