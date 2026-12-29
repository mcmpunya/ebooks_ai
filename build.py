import os, html, urllib.parse

def format_size(size_bytes):
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024:
            return f"{size_bytes:.1f} {unit}" if unit != 'B' else f"{size_bytes} B"
        size_bytes /= 1024
    return f"{size_bytes:.1f} TB"

pdfs = []
for root, _, files in os.walk('.'):
    if '.git' in root:
        continue
    for f in files:
        if f.lower().endswith('.pdf'):
            full_path = os.path.join(root, f)
            rel_path = os.path.relpath(full_path, '.').replace('\\', '/')
            size = format_size(os.path.getsize(full_path))
            pdfs.append((rel_path, size))

pdfs.sort(key=lambda x: x[0].lower())

grouped = {}
for path, size in pdfs:
    parts = path.split('/')
    folder = '/'.join(parts[:-1]) if len(parts) > 1 else 'General'
    grouped.setdefault(folder, []).append((path, size))

sections = []
for folder, files in grouped.items():
    cards = []
    for path, size in files:
        raw_name = os.path.splitext(os.path.basename(path))[0]
        title = html.escape(raw_name.replace('_', ' ').replace('-', ' '))
        href = urllib.parse.quote(path)
        cards.append(f"""      <a class="card" href="{href}" target="_blank" data-title="{title.lower()}">
        <div class="card-icon">
          <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path>
            <polyline points="14 2 14 8 20 8"></polyline>
            <line x1="16" y1="13" x2="8" y2="13"></line>
            <line x1="16" y1="17" x2="8" y2="17"></line>
            <polyline points="10 9 9 9 8 9"></polyline>
          </svg>
        </div>
        <div class="card-body">
          <div class="card-title">{title}</div>
          <div class="card-meta">PDF &bull; {size}</div>
        </div>
        <div class="card-arrow">&rarr;</div>
      </a>""")
    sections.append(f"""    <section class="category" data-category="{html.escape(folder.lower())}">
      <div class="category-header">
        <h2>{html.escape(folder)}</h2>
        <span class="badge">{len(files)}</span>
      </div>
      <div class="grid">
{chr(10).join(cards)}
      </div>
    </section>""")

page = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Ebooks Library</title>
  <style>
    :root {{
      --bg: #f8fafc;
      --surface: #ffffff;
      --text: #0f172a;
      --text-muted: #64748b;
      --border: #e2e8f0;
      --primary: #2563eb;
      --primary-soft: #eff6ff;
      --shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05), 0 2px 4px -2px rgba(0, 0, 0, 0.05);
      --shadow-hover: 0 10px 15px -3px rgba(0, 0, 0, 0.08), 0 4px 6px -4px rgba(0, 0, 0, 0.04);
    }}

    @media (prefers-color-scheme: dark) {{
      :root {{
        --bg: #0f172a;
        --surface: #1e293b;
        --text: #f1f5f9;
        --text-muted: #94a3b8;
        --border: #334155;
        --primary: #60a5fa;
        --primary-soft: rgba(59, 130, 246, 0.15);
        --shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.3);
        --shadow-hover: 0 10px 15px -3px rgba(0, 0, 0, 0.4);
      }}
    }}

    * {{ box-sizing: border-box; margin: 0; padding: 0; }}

    body {{
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Inter, sans-serif;
      background-color: var(--bg);
      color: var(--text);
      line-height: 1.5;
      padding: 48px 20px 80px;
    }}

    .container {{
      max-width: 900px;
      margin: 0 auto;
    }}

    header {{
      text-align: center;
      margin-bottom: 40px;
    }}

    header h1 {{
      font-size: 2.25rem;
      font-weight: 800;
      letter-spacing: -0.025em;
      margin-bottom: 8px;
    }}

    header p {{
      color: var(--text-muted);
      font-size: 1.05rem;
      margin-bottom: 24px;
    }}

    .search-box {{
      max-width: 480px;
      margin: 0 auto;
      position: relative;
    }}

    .search-box input {{
      width: 100%;
      padding: 12px 18px;
      font-size: 1rem;
      border-radius: 12px;
      border: 1px solid var(--border);
      background: var(--surface);
      color: var(--text);
      box-shadow: var(--shadow);
      outline: none;
      transition: border-color 0.2s, box-shadow 0.2s;
    }}

    .search-box input:focus {{
      border-color: var(--primary);
      box-shadow: 0 0 0 3px var(--primary-soft);
    }}

    .category {{
      margin-bottom: 40px;
    }}

    .category-header {{
      display: flex;
      align-items: center;
      gap: 10px;
      margin-bottom: 16px;
      padding-bottom: 8px;
      border-bottom: 1px solid var(--border);
    }}

    .category-header h2 {{
      font-size: 1.25rem;
      font-weight: 700;
      text-transform: capitalize;
    }}

    .badge {{
      background: var(--primary-soft);
      color: var(--primary);
      font-size: 0.75rem;
      font-weight: 700;
      padding: 2px 10px;
      border-radius: 999px;
    }}

    .grid {{
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
      gap: 16px;
    }}

    .card {{
      display: flex;
      align-items: center;
      gap: 14px;
      padding: 16px;
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 14px;
      text-decoration: none;
      color: inherit;
      box-shadow: var(--shadow);
      transition: transform 0.18s ease, box-shadow 0.18s ease, border-color 0.18s ease;
    }}

    .card:hover {{
      transform: translateY(-2px);
      box-shadow: var(--shadow-hover);
      border-color: var(--primary);
    }}

    .card-icon {{
      flex-shrink: 0;
      width: 44px;
      height: 44px;
      border-radius: 10px;
      background: var(--primary-soft);
      color: var(--primary);
      display: flex;
      align-items: center;
      justify-content: center;
    }}

    .card-body {{
      flex: 1;
      min-width: 0;
    }}

    .card-title {{
      font-weight: 600;
      font-size: 0.98rem;
      margin-bottom: 4px;
      word-wrap: break-word;
    }}

    .card-meta {{
      font-size: 0.8rem;
      color: var(--text-muted);
    }}

    .card-arrow {{
      color: var(--text-muted);
      font-weight: 600;
      transition: transform 0.18s ease, color 0.18s ease;
    }}

    .card:hover .card-arrow {{
      transform: translateX(3px);
      color: var(--primary);
    }}

    .empty-state {{
      text-align: center;
      color: var(--text-muted);
      padding: 40px 0;
      display: none;
    }}
  </style>
</head>
<body>
  <div class="container">
    <header>
      <h1>Ebooks Library</h1>
      <p>{len(pdfs)} publication{"s" if len(pdfs) != 1 else ""} available to read or download</p>
      <div class="search-box">
        <input type="text" id="search" placeholder="Search ebooks by title..." autocomplete="off" />
      </div>
    </header>

    <main id="library">
{chr(10).join(sections)}
    </main>

    <div id="empty" class="empty-state">No matching ebooks found.</div>
  </div>

  <script>
    const searchInput = document.getElementById('search');
    const categories = document.querySelectorAll('.category');
    const emptyState = document.getElementById('empty');

    searchInput.addEventListener('input', (e) => {{
      const query = e.target.value.toLowerCase().trim();
      let totalVisible = 0;

      categories.forEach(cat => {{
        const cards = cat.querySelectorAll('.card');
        let visibleInCat = 0;

        cards.forEach(card => {{
          const match = card.dataset.title.includes(query);
          card.style.display = match ? 'flex' : 'none';
          if (match) visibleInCat++;
        }});

        cat.style.display = visibleInCat > 0 ? 'block' : 'none';
        totalVisible += visibleInCat;
      }});

      emptyState.style.display = totalVisible === 0 ? 'block' : 'none';
    }});
  </script>
</body>
</html>"""

with open('index.html', 'w', encoding='utf-8') as f:
    f.write(page)

print(f"Generated index.html with {len(pdfs)} PDF(s).")

