import os
import subprocess
import html

target_dir = "files"       # 読み込むフォルダ
output_file = "index.html" # 出力するHTMLファイル

def format_size(bytes_size):
    for unit in ['B', 'KB', 'MB', 'GB']:
        if bytes_size < 1024:
            return f"{bytes_size:.1f} {unit}" if unit != 'B' else f"{bytes_size} B"
        bytes_size /= 1024
    return f"{bytes_size:.1f} TB"

def get_folder_size(path):
    total = 0
    for dirpath, _, filenames in os.walk(path):
        for f in filenames:
            fp = os.path.join(dirpath, f)
            if not os.path.islink(fp):
                total += os.path.getsize(fp)
    return total

def get_git_date(path):
    try:
        # Gitのコミット履歴から最終更新日を取得
        res = subprocess.check_output(
            ['git', 'log', '-1', '--format=%ad', '--date=short', '--', path],
            text=True
        ).strip()
        return res if res else "-"
    except Exception:
        return "-"

rows = []
if os.path.isdir(target_dir):
    for name in sorted(os.listdir(target_dir)):
        if name.startswith('.'):
            continue
        full_path = os.path.join(target_dir, name)
        is_dir = os.path.isdir(full_path)
        size = get_folder_size(full_path) if is_dir else os.path.getsize(full_path)
        mtime = get_git_date(full_path)
        
        icon = "📁" if is_dir else "📄"
        link_path = html.escape(f"{target_dir}/{name}")
        disp_name = html.escape(name)
        target_attr = "" if is_dir else ' target="_blank" rel="noopener noreferrer"'
        
        rows.append(f"""      <tr>
        <td>{icon} <a href="{link_path}"{target_attr}>{disp_name}</a></td>
        <td class="col-date">{mtime}</td>
        <td class="col-size">{format_size(size)}</td>
      </tr>""")

html_content = f"""<!DOCTYPE html>
<html lang="ja">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>ファイル一覧</title>
  <style>
    body {{ font-family: sans-serif; max-width: 800px; margin: 40px auto; padding: 0 20px; line-height: 1.6; color: #333; }}
    h1 {{ border-bottom: 2px solid #ccc; padding-bottom: 8px; font-size: 1.5rem; }}
    table {{ width: 100%; border-collapse: collapse; margin-top: 16px; }}
    th, td {{ border-bottom: 1px solid #ddd; padding: 10px 8px; text-align: left; }}
    th {{ background-color: #f5f5f5; font-size: 0.9rem; color: #555; }}
    .col-date {{ width: 120px; white-space: nowrap; color: #666; font-size: 0.9rem; }}
    .col-size {{ width: 100px; text-align: right; white-space: nowrap; color: #666; font-size: 0.9rem; }}
    a {{ color: #0066cc; text-decoration: none; }}
    a:hover {{ text-decoration: underline; }}
    tbody tr:hover {{ background-color: #fafafa; }}
  </style>
</head>
<body>
  <h1>資料・ファイル一覧</h1>
  <table>
    <thead>
      <tr>
        <th>名前</th>
        <th class="col-date">更新日</th>
        <th class="col-size">サイズ</th>
      </tr>
    </thead>
    <tbody>
{chr(10).join(rows)}
    </tbody>
  </table>
</body>
</html>
"""

with open(output_file, "w", encoding="utf-8") as f:
    f.write(html_content)