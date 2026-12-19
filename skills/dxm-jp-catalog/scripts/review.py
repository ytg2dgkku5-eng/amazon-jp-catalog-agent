"""Build a local review page from a product folder. Never writes to the ERP."""
import argparse
import csv
from html import escape
from pathlib import Path
from urllib.parse import quote
from PIL import Image

parser = argparse.ArgumentParser()
parser.add_argument("folder", type=Path)
parser.add_argument("--variants", default="规格.csv")
parser.add_argument("--expected", type=int)
parser.add_argument("--data-only", action="store_true", help="只核对表格，跳过实图校验")
args = parser.parse_args()
base = args.folder.resolve()
issues = []

def read(name, required):
    with (base / name).open(encoding="utf-8-sig", newline="") as fh:
        reader = csv.DictReader(fh)
        if not set(required.split()).issubset(reader.fieldnames or []):
            raise SystemExit("缺少必要列 " + name)
        rows = [{k: (v or "").strip() for k, v in r.items() if k} for r in reader]
    if not rows:
        issues.append(name + " 无数据")
    return rows

rows = read(args.variants, "カラー サイズ 子SKU拟值 拟用主图")
facts = read("商品信息核对.csv", "核对项 状态 依据 下一步 跟进方")
if args.expected is not None and len(rows) != args.expected:
    issues.append(f"预期 {args.expected} 行，实际 {len(rows)} 行")
seen, skus, pics = set(), set(), {}
folder = base / "images"
for f in ([] if args.data_only else sorted(folder.glob("*"))):
    if f.suffix.lower() not in (".jpg", ".jpeg", ".png", ".webp") or not f.is_file():
        continue
    try:
        with Image.open(f) as im:
            w, h = im.size
            im.verify()
        pics[f.name] = f"{w} × {h}"
        if min(w, h) <= 1600:
            issues.append(f.name + " 宽高须均大于 1600")
    except (OSError, ValueError, SyntaxError):
        issues.append(f.name + " 无法读取")
for i, r in enumerate(rows, 2):
    pair = (r["カラー"], r["サイズ"], r.get("补充规格", ""))
    sku = r["子SKU拟值"].casefold()
    if not any(pair) or pair in seen:
        issues.append(f"第{i}行规格为空或重复")
    if not sku or sku in skus:
        issues.append(f"第{i}行 SKU 为空或重复")
    if not r["拟用主图"] or (not args.data_only and r["拟用主图"] not in pics):
        issues.append(f"第{i}行缺主图 {r['拟用主图']}")
    seen.add(pair)
    skus.add(sku)
for r in facts:
    if not all(r[k] for k in ("核对项","状态","依据","下一步","跟进方")):
        issues.append("核对记录不完整 " + r["核对项"])

def table(data):
    if not data:
        return "<p>暂无记录</p>"
    body = "".join("<tr>" + "".join("<td>"+escape(v)+"</td>" for v in row.values()) + "</tr>" for row in data)
    return "<div><table><tr>" + "".join("<th>"+escape(k)+"</th>" for k in data[0]) + "</tr>"+body+"</table></div>"

page = """<!doctype html><html lang="zh-CN"><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>商品资料复核</title><style>body{margin:4%;font:16px/1.7 system-ui;color:#163938}section{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:12px}img{width:100%;height:210px;object-fit:contain}div{overflow:auto}td,th{padding:9px;border-bottom:1px solid #bad3cf;min-width:105px}th{background:#154b48;color:white}pre{white-space:pre-wrap;font:inherit;background:#f1f7f6;padding:16px}li{color:#9c4103}</style>"""
page += "<h1>"+escape(base.name)+" · 内部复核</h1>"
if args.data_only:
    page += "<p><strong>仅核对表格，已跳过实图校验。</strong></p>"
page += f"<p>{len(rows)} 行规格 / {len(pics)} 张本地图 / {len(facts)} 项核对 / {len(issues)} 项文件问题</p>"
page += "<p>以下为本地资料。事实、图片内容及后台状态需单独复核。</p><ul>" + "".join("<li>"+escape(i)+"</li>" for i in issues)+"</ul>"
page += "<section>"+"".join(f'<a href="images/{quote(n)}"><img src="images/{quote(n)}" alt="{escape(n)}"><br>{escape(n)} · {s}</a>' for n,s in pics.items())+"</section>"
for name in ("日语文案.md", "日语标题和描述.txt", "日语五点与搜索词-拟稿.txt"):
    f = base / name
    if f.is_file():
        page += "<h2>"+escape(name)+"</h2><pre>"+escape(f.read_text(encoding="utf-8-sig"))+"</pre>"
page += "<h2>商品核对</h2>"+table(facts)+"<h2>规格</h2>"+table(rows)+"</html>"
with (base / "本地复核.html").open("x", encoding="utf-8") as out:
    out.write(page)
print(len(rows), len(pics), len(facts), issues)
raise SystemExit(1 if issues else 0)
