#!/usr/bin/env python3
"""Convert a Claude usage-diary .md file to a styled HTML page with Mermaid support."""

import re
import sys
import html as html_module
from pathlib import Path


CSS = """
:root {
  --bg: #f8f9fa;
  --surface: #ffffff;
  --border: #e1e4e8;
  --text: #24292e;
  --text-muted: #6a737d;
  --primary: #0969da;
  --success: #1a7f37;
  --warning: #9a6700;
  --code-bg: #f6f8fa;
  --table-header: #f0f3f6;
  --mermaid-bg: #fafbfc;
  --radius: 8px;
  --shadow: 0 1px 3px rgba(0,0,0,.08), 0 1px 2px rgba(0,0,0,.06);
}
* { box-sizing: border-box; margin: 0; padding: 0; }
body {
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif;
  font-size: 15px; line-height: 1.7; color: var(--text);
  background: var(--bg); padding: 24px 16px 64px;
}
.container { max-width: 860px; margin: 0 auto; }

/* ── Header banner ── */
.diary-header {
  background: linear-gradient(135deg, #1a1f2e 0%, #2d3561 100%);
  border-radius: var(--radius); padding: 32px 36px; margin-bottom: 32px;
  color: #fff; box-shadow: var(--shadow);
}
.diary-header h1 { font-size: 1.6rem; font-weight: 700; letter-spacing: -.3px; margin-bottom: 6px; }
.diary-header .meta { font-size: .85rem; opacity: .7; }

/* ── Section cards ── */
h2 {
  font-size: 1.18rem; font-weight: 700; color: var(--text);
  padding: 10px 16px; margin: 36px 0 16px;
  border-left: 4px solid var(--primary);
  background: var(--surface); border-radius: 0 var(--radius) var(--radius) 0;
  box-shadow: var(--shadow);
}
h3 { font-size: 1rem; font-weight: 600; margin: 20px 0 10px; color: var(--text); }
h4 { font-size: .95rem; font-weight: 600; margin: 14px 0 8px; color: var(--text-muted); }

p { margin: 8px 0 12px; }

/* ── Tables ── */
.table-wrap { overflow-x: auto; margin: 14px 0; border-radius: var(--radius); box-shadow: var(--shadow); }
table { width: 100%; border-collapse: collapse; background: var(--surface); font-size: .9rem; }
thead th {
  background: var(--table-header); padding: 9px 14px;
  text-align: left; font-weight: 600; font-size: .82rem;
  text-transform: uppercase; letter-spacing: .4px; color: var(--text-muted);
  border-bottom: 2px solid var(--border);
}
tbody td { padding: 9px 14px; border-bottom: 1px solid var(--border); vertical-align: top; }
tbody tr:last-child td { border-bottom: none; }
tbody tr:hover { background: #fafbfc; }

/* ── Code ── */
pre {
  background: var(--code-bg); border: 1px solid var(--border);
  border-radius: var(--radius); padding: 16px 18px; overflow-x: auto;
  font-size: .84rem; line-height: 1.6; margin: 14px 0;
}
code { font-family: "SFMono-Regular", Consolas, "Liberation Mono", Menlo, monospace; }
p code, li code, td code {
  background: var(--code-bg); border: 1px solid var(--border);
  border-radius: 4px; padding: 1px 5px; font-size: .85em;
}

/* ── Mermaid ── */
.mermaid-wrap {
  background: var(--mermaid-bg); border: 1px solid var(--border);
  border-radius: var(--radius); padding: 20px; margin: 14px 0;
  text-align: center; overflow-x: auto;
}

/* ── Lists ── */
ul, ol { padding-left: 22px; margin: 8px 0 12px; }
li { margin: 4px 0; }
ul.task-list { list-style: none; padding-left: 4px; }
ul.task-list li { display: flex; align-items: flex-start; gap: 8px; }
ul.task-list input[type=checkbox] { margin-top: 4px; flex-shrink: 0; }

/* ── Checklist status tags ── */
.tag {
  display: inline-block; font-size: .75rem; font-weight: 600;
  padding: 1px 7px; border-radius: 20px; vertical-align: middle;
}
.tag-done   { background: #dafbe1; color: var(--success); }
.tag-todo   { background: #fff3cd; color: var(--warning); }

/* ── Hr ── */
hr { border: none; border-top: 1px solid var(--border); margin: 28px 0; }

/* ── Blockquote ── */
blockquote {
  border-left: 3px solid var(--primary); margin: 12px 0;
  padding: 8px 16px; background: var(--code-bg);
  border-radius: 0 var(--radius) var(--radius) 0; color: var(--text-muted);
}

/* ── Links ── */
a { color: var(--primary); text-decoration: none; }
a:hover { text-decoration: underline; }

/* ── Footer ── */
.diary-footer {
  margin-top: 48px; padding-top: 16px; border-top: 1px solid var(--border);
  font-size: .8rem; color: var(--text-muted); text-align: center;
}

@media print {
  body { background: #fff; padding: 0; }
  .diary-header { background: #1a1f2e !important; -webkit-print-color-adjust: exact; }
  pre, .mermaid-wrap { page-break-inside: avoid; }
}
"""


def escape(s: str) -> str:
    return html_module.escape(s)


def inline(s: str) -> str:
    """Apply inline markdown: bold, italic, code, links, checkmarks."""
    # inline code (before everything else)
    s = re.sub(r'`([^`]+)`', lambda m: f'<code>{escape(m.group(1))}</code>', s)
    # bold+italic
    s = re.sub(r'\*\*\*(.+?)\*\*\*', r'<strong><em>\1</em></strong>', s)
    # bold
    s = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', s)
    # italic
    s = re.sub(r'\*(.+?)\*', r'<em>\1</em>', s)
    # strikethrough
    s = re.sub(r'~~(.+?)~~', r'<del>\1</del>', s)
    # links
    s = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', r'<a href="\2">\1</a>', s)
    # ✅ / ⏳  status → tags
    s = re.sub(r'✅', '<span class="tag tag-done">✅ 完成</span>', s)
    s = re.sub(r'⏳', '<span class="tag tag-todo">⏳ 待完成</span>', s)
    return s


def convert(md: str, source_path: str) -> str:
    lines = md.splitlines()

    # Extract H1 title for header banner
    title = "Claude 使用日记"
    date_str = ""
    for line in lines:
        if line.startswith("# "):
            title = line[2:].strip()
            m = re.search(r'\d{4}-\d{2}-\d{2}', title)
            if m:
                date_str = m.group(0)
            break

    html_parts: list[str] = []
    i = 0
    in_list: list[str] = []   # stack: 'ul' | 'ol' | 'task'
    in_blockquote = False

    def close_lists():
        nonlocal in_list
        for tag in reversed(in_list):
            html_parts.append(f'</{tag}>')
        in_list = []

    def close_blockquote():
        nonlocal in_blockquote
        if in_blockquote:
            html_parts.append('</blockquote>')
            in_blockquote = False

    while i < len(lines):
        line = lines[i]

        # ── Fenced code block (mermaid or regular) ──
        fence_m = re.match(r'^```(\w*)', line)
        if fence_m:
            close_lists()
            close_blockquote()
            lang = fence_m.group(1).lower()
            code_lines = []
            i += 1
            while i < len(lines) and not lines[i].startswith('```'):
                code_lines.append(lines[i])
                i += 1
            code_body = '\n'.join(code_lines)
            if lang == 'mermaid':
                html_parts.append(f'<div class="mermaid-wrap"><div class="mermaid">{escape(code_body)}</div></div>')
            else:
                label = f'<span class="code-lang">{lang}</span>' if lang else ''
                html_parts.append(f'<pre>{label}<code>{escape(code_body)}</code></pre>')
            i += 1
            continue

        # ── Horizontal rule ──
        if re.match(r'^---+$', line.strip()):
            close_lists()
            close_blockquote()
            html_parts.append('<hr>')
            i += 1
            continue

        # ── Headers ──
        hm = re.match(r'^(#{1,4})\s+(.*)', line)
        if hm:
            close_lists()
            close_blockquote()
            level = len(hm.group(1))
            content = inline(escape(hm.group(2)))
            if level == 1:
                # already rendered in banner, skip
                i += 1
                continue
            html_parts.append(f'<h{level}>{content}</h{level}>')
            i += 1
            continue

        # ── Table ──
        if '|' in line and re.match(r'^\s*\|', line):
            close_lists()
            close_blockquote()
            table_lines = []
            while i < len(lines) and '|' in lines[i] and re.match(r'^\s*\|', lines[i]):
                table_lines.append(lines[i])
                i += 1
            if len(table_lines) >= 2:
                html_parts.append('<div class="table-wrap"><table>')
                # header
                headers = [c.strip() for c in table_lines[0].strip().strip('|').split('|')]
                html_parts.append('<thead><tr>' + ''.join(f'<th>{inline(escape(h))}</th>' for h in headers) + '</tr></thead>')
                html_parts.append('<tbody>')
                for tl in table_lines[2:]:  # skip separator row
                    cells = [c.strip() for c in tl.strip().strip('|').split('|')]
                    html_parts.append('<tr>' + ''.join(f'<td>{inline(escape(c))}</td>' for c in cells) + '</tr>')
                html_parts.append('</tbody></table></div>')
            continue

        # ── Task list item ──
        tm = re.match(r'^(\s*)- \[([ xX])\] (.*)', line)
        if tm:
            close_blockquote()
            checked = tm.group(2).lower() == 'x'
            content = inline(escape(tm.group(3)))
            if not in_list or in_list[-1] != 'ul':
                if in_list:
                    close_lists()
                html_parts.append('<ul class="task-list">')
                in_list.append('ul')
            chk = 'checked ' if checked else ''
            html_parts.append(f'<li><input type="checkbox" disabled {chk}/><span>{content}</span></li>')
            i += 1
            continue

        # ── Unordered list ──
        um = re.match(r'^(\s*)[-*] (.*)', line)
        if um:
            close_blockquote()
            content = inline(escape(um.group(2)))
            if not in_list or in_list[-1] != 'ul':
                if in_list:
                    close_lists()
                html_parts.append('<ul>')
                in_list.append('ul')
            html_parts.append(f'<li>{content}</li>')
            i += 1
            continue

        # ── Ordered list ──
        om = re.match(r'^(\s*)\d+\. (.*)', line)
        if om:
            close_blockquote()
            content = inline(escape(om.group(2)))
            if not in_list or in_list[-1] != 'ol':
                if in_list:
                    close_lists()
                html_parts.append('<ol>')
                in_list.append('ol')
            html_parts.append(f'<li>{content}</li>')
            i += 1
            continue

        # ── Blockquote ──
        bq = re.match(r'^> (.*)', line)
        if bq:
            close_lists()
            if not in_blockquote:
                html_parts.append('<blockquote>')
                in_blockquote = True
            html_parts.append(f'<p>{inline(escape(bq.group(1)))}</p>')
            i += 1
            continue

        # ── Empty line ──
        if line.strip() == '':
            close_lists()
            close_blockquote()
            i += 1
            continue

        # ── Plain paragraph ──
        close_lists()
        close_blockquote()
        html_parts.append(f'<p>{inline(escape(line.strip()))}</p>')
        i += 1

    close_lists()
    close_blockquote()

    body = '\n'.join(html_parts)
    fname = Path(source_path).name

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{escape(title)}</title>
<script src="https://cdn.jsdelivr.net/npm/mermaid@10/dist/mermaid.min.js"></script>
<style>
{CSS}
</style>
</head>
<body>
<div class="container">
  <div class="diary-header">
    <h1>{escape(title)}</h1>
    <div class="meta">来源文件：{escape(fname)}{' · ' + date_str if date_str else ''}</div>
  </div>
  {body}
  <div class="diary-footer">由 Claude Opus 4.8 协作生成 · usage-diary skill</div>
</div>
<script>
  mermaid.initialize({{ startOnLoad: true, theme: 'neutral', securityLevel: 'loose' }});
</script>
</body>
</html>"""


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: python3 md_to_html.py <input.md> [output.html]")
        sys.exit(1)
    src = Path(sys.argv[1])
    dst = Path(sys.argv[2]) if len(sys.argv) > 2 else src.with_suffix('.html')
    md_content = src.read_text(encoding='utf-8')
    html_out = convert(md_content, str(src))
    dst.write_text(html_out, encoding='utf-8')
    print(f"✓ {dst}")
