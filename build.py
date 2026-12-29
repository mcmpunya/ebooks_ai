import os, html, urllib.parse

pdfs = []
for root, _, files in os.walk('.'):
    if '.git' in root:
        continue
    for f in files:
        if f.lower().endswith('.pdf'):
            rel_path = os.path.relpath(os.path.join(root, f), '.').replace('\\', '/')
            pdfs.append(rel_path)

pdfs.sort()

grouped = {}
for path in pdfs:
    parts = path.split('/')
    folder = '/'.join(parts[:-1]) if len(parts) > 1 else 'General'
    grouped.setdefault(folder, []).append(path)

sections = []
for folder, files in grouped.items():
    items = []
    for path in files:
        raw_name = os.path.splitext(os.path.basename(path))[0]
        title = html.escape(raw_name.replace('_', ' ').replace('-', ' '))
        href = urllib.parse.quote(path)
        items.append(f'    <li><a href="{href}" target="_blank">{title}</a></li>')
    sections.append(f'  <h2>{html.escape(folder)}</h2>\n  <ul>\n' + '\n'.join(items) + '\n  </ul>')

page = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Ebooks Library</title>
  <style>
    body {{
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      max-width: 720px;
      margin: 40px auto;
      padding: 0 20px;
      line-height: 1.6;
      color: #222;
    }}
    h1 {{ border-bottom: 2px solid #eee; padding-bottom: 10px; }}
    h2 {{ margin-top: 28px; color: #444; text-transform: capitalize; }}
    ul {{ list-style: none; padding: 0; }}
    li {{ margin: 10px 0; }}
    a {{
      display: block;
      padding: 12px 16px;
      background: #f6f8fa;
      border: 1px solid #d0d7de;
      border-radius: 6px;
      text-decoration: none;
      color: #0969da;
      font-weight: 500;
    }}
    a:hover {{ background: #eef2f6; }}
  </style>
</head>
<body>
  <h1>Ebooks Library</h1>
{chr(10).join(sections)}
</body>
</html>"""

with open('index.html', 'w', encoding='utf-8') as f:
    f.write(page)

print(f"Generated index.html with {len(pdfs)} PDF(s).")

