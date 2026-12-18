#!/usr/bin/env python3
"""Dựng sách hướng dẫn office.hasontech.vn/huong-dan/ từ nguồn tại scripts/guide-src/.

Nguồn:
  scripts/guide-src/toc.json            nhóm, thứ tự và tiêu đề ở thanh bên
  scripts/guide-src/<trang>.html        dòng đầu `<!--title: ...-->`, tuỳ chọn `<!--desc: ...-->`, rồi khối <article>
  scripts/guide-src/page-template.html  khung trang (đầu trang, chân trang do site_chrome.py chèn)

Thanh bên và nút Trang trước/sau tự sinh từ toc.json. Ảnh nằm ở huong-dan/images/<tên>.png (tự sinh .webp); trong
nguồn viết <img src="images/<tên>.png" alt="...">. Ảnh chưa có được thay bằng ảnh giữ chỗ và liệt kê ở cuối để chụp bổ sung.
Chuyển hướng 301 của các trang đã bỏ hoặc gộp nằm trong .htaccess.

    python3 scripts/build-guide.py [--version 1.1.1]
"""
import argparse, datetime, hashlib, html, io, json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from site_chrome import apply_chrome
from og_meta import apply_og

SITE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(SITE, "scripts", "guide-src")
OUT = os.path.join(SITE, "huong-dan")
BASE = "https://office.hasontech.vn"

APP_ICONS = {"van-ban": "writer", "bang-tinh": "sheets", "trinh-chieu": "slides", "pdf": "pdf"}


def asset_version(name):
    m = re.search(name + r"\?v=(\d+)", open(os.path.join(SITE, "index.html"), encoding="utf-8").read())
    return m.group(1) if m else "1"


def page_url(slug):
    return "/huong-dan/" if slug == "index" else f"/huong-dan/{slug}/"


def text_of(fragment):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", fragment))).strip()


def add_app_icons(fragment):
    """Thẻ ứng dụng ở trang mục lục: gắn biểu tượng theo trang đích."""
    def repl(m):
        key = next((k for k in APP_ICONS if m.group(2).startswith(f"/huong-dan/{k}")), None)
        if not key or not os.path.exists(os.path.join(SITE, "assets", "img", f"hst-{APP_ICONS[key]}-128.png")):
            return m.group(0)
        icon = APP_ICONS[key]
        pic = (f'<picture class="app-icon"><source srcset="/assets/img/hst-{icon}-128.webp?v=1" type="image/webp">'
               f'<img src="/assets/img/hst-{icon}-128.png?v=1" alt="" width="128" height="128" loading="lazy" decoding="async"></picture>')
        return f'<section class="app app-{icon}">{pic}{m.group(1)}'
    return re.sub(r'<section class="app">(<h2><a href="([^"]+)")', repl, fragment)


def placeholder(path, name):
    from PIL import Image, ImageDraw
    im = Image.new("RGB", (1000, 560), "#eef3f8")
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 999, 559], outline="#c8d5e3", width=3)
    d.text((40, 270), f"Anh minh hoa dang duoc cap nhat: {name}", fill="#52657a")
    im.save(path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--version", default=None)
    a = ap.parse_args()
    cfg = open(os.path.join(SITE, "config.js"), encoding="utf-8").read()
    version = a.version or re.search(r'version:\s*"([^"]+)"', cfg).group(1)
    toc = json.load(open(os.path.join(SRC, "toc.json"), encoding="utf-8"))
    template = open(os.path.join(SRC, "page-template.html"), encoding="utf-8").read()
    order = [slug for g in toc["groups"] for slug, _ in g["pages"]]
    titles = {slug: t for g in toc["groups"] for slug, t in g["pages"]}
    img_dir = os.path.join(OUT, "images")
    os.makedirs(img_dir, exist_ok=True)
    try:
        from PIL import Image
    except ImportError:
        Image = None
    missing, used, img_ver = [], set(), {}

    def ensure_image(base):
        png = os.path.join(img_dir, base + ".png")
        if not os.path.exists(png):
            placeholder(png, base)
            missing.append(base)
        data = open(png, "rb").read()
        img_ver[base] = hashlib.sha256(data).hexdigest()[:8]
        webp = os.path.join(img_dir, base + ".webp")
        if Image and (not os.path.exists(webp) or os.path.getmtime(webp) < os.path.getmtime(png)):
            Image.open(io.BytesIO(data)).save(webp, "WEBP", quality=82, method=6)

    def fix_images(fragment):
        def img(m):
            tag = m.group(0)
            src = re.search(r'src="images/([^"]+)\.png"', tag)
            if not src:
                return tag
            base = src.group(1)
            used.add(base)
            ensure_image(base)
            v = img_ver[base]
            tag = tag.replace(f'src="images/{base}.png"', f'src="/huong-dan/images/{base}.png?v={v}"')
            if "decoding=" not in tag:
                tag = tag.replace("<img ", '<img decoding="async" ', 1)
            return f'<picture><source type="image/webp" srcset="/huong-dan/images/{base}.webp?v={v}">{tag}</picture>'
        return re.sub(r"<img\s[^>]*>", img, fragment)

    def sidebar_for(slug, css_class):
        parts = [f'<nav class="{css_class}" aria-label="Các trang hướng dẫn">']
        for g in toc["groups"]:
            parts.append(f'<section><h2>{html.escape(g["title"])}</h2><ul>')
            for s, t in g["pages"]:
                cur = ' aria-current="page"' if s == slug else ""
                parts.append(f'<li><a href="{page_url(s)}"{cur}>{html.escape(t)}</a></li>')
            parts.append("</ul></section>")
        parts.append("</nav>")
        return "".join(parts)

    def pnav_for(slug):
        if slug == "index":
            return ""
        i = order.index(slug)
        prev = (f'<a href="{page_url(order[i-1])}" rel="prev"><strong>← Trang trước</strong>'
                f'<span>{html.escape(titles[order[i-1]])}</span></a>') if i > 0 else ""
        nxt = (f'<a href="{page_url(order[i+1])}" rel="next"><strong>Trang sau →</strong>'
               f'<span>{html.escape(titles[order[i+1]])}</span></a>') if i + 1 < len(order) else ""
        return f'<nav class="page-nav" aria-label="Chuyển trang hướng dẫn"> {prev} {nxt} </nav>'

    css_v, js_v = asset_version("style.css"), asset_version("main.js")
    template = re.sub(r"style\.css\?v=\d+", f"style.css?v={css_v}", template)
    template = re.sub(r"main\.js\?v=\d+", f"main.js?v={js_v}", template)
    today = datetime.date.today().isoformat()
    for slug in order:
        path = os.path.join(SRC, slug + ".html")
        if not os.path.exists(path):
            sys.exit(f"thiếu nguồn: {path}")
        src = open(path, encoding="utf-8").read()
        title = re.search(r"<!--title:\s*(.*?)\s*-->", src).group(1)
        article = re.search(r"<article>.*?</article>", src, re.S).group(0)
        dm = re.search(r"<!--desc:\s*(.*?)\s*-->", src, re.S)
        lead = re.search(r'<p class="lead">(.*?)</p>', article, re.S) or re.search(r"<p>(.*?)</p>", article, re.S)
        desc = html.unescape(dm.group(1)) if dm else (text_of(lead.group(1)) if lead else title)
        if len(desc) > 158:
            desc = desc[:155].rsplit(" ", 1)[0] + "…"
        url = BASE + page_url(slug)
        full_title = "Hướng dẫn sử dụng HST Office – Bộ Office miễn phí tiếng Việt" if slug == "index" else f"{title} – Hướng dẫn HST Office"
        crumbs = [{"@type": "ListItem", "position": 1, "name": "HST Office", "item": BASE + "/"},
                  {"@type": "ListItem", "position": 2, "name": "Hướng dẫn", "item": BASE + "/huong-dan/"}]
        if slug != "index":
            crumbs.append({"@type": "ListItem", "position": 3, "name": title, "item": url})
        ld = {"@context": "https://schema.org", "@graph": [
            {"@type": "TechArticle", "@id": url + "#article", "headline": title, "description": desc, "inLanguage": "vi", "url": url,
             "dateModified": today, "about": {"@id": BASE + "/#software"}, "publisher": {"@id": "https://hasontech.vn/#organization"},
             "isPartOf": {"@id": BASE + "/#website"}, "version": version},
            {"@type": "BreadcrumbList", "itemListElement": crumbs}]}
        if slug == "index":
            crumb_html = ('<nav class="guide-breadcrumb" aria-label="Đường dẫn"><a href="/">Trang chủ</a>'
                          '<span aria-hidden="true">›</span><span aria-current="page">Hướng dẫn</span></nav>')
        else:
            crumb_html = ('<nav class="guide-breadcrumb" aria-label="Đường dẫn"><a href="/">Trang chủ</a>'
                          '<span aria-hidden="true">›</span><a href="/huong-dan/">Hướng dẫn</a><span aria-hidden="true">›</span>'
                          f'<span aria-current="page">{html.escape(title)}</span></nav>')
        sidebar = sidebar_for(slug, "guide-sidebar")
        mobile_toc = ('<details class="guide-toc-mobile"><summary>Các trang hướng dẫn</summary>'
                      + sidebar_for(slug, "guide-sidebar-list").replace("<nav ", "<div ", 1).replace("</nav>", "</div>") + "</details>")
        page = template
        for key, value in {
            "FULL_TITLE": html.escape(full_title), "DESC": html.escape(desc), "URL": url,
            "LD": json.dumps(ld, ensure_ascii=False, indent=1), "CRUMB": crumb_html, "VERSION": html.escape(version),
            "SIDEBAR": sidebar, "MOBILE_TOC": mobile_toc, "ARTICLE": add_app_icons(fix_images(article)), "PNAV": pnav_for(slug),
        }.items():
            page = page.replace("{{" + key + "}}", value)
        page = apply_chrome(page, "guide")
        dest = os.path.join(OUT, "index.html") if slug == "index" else os.path.join(OUT, slug, "index.html")
        page = apply_og(page, os.path.relpath(dest, SITE))
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        open(dest, "w", encoding="utf-8").write(page)

    sm_path = os.path.join(SITE, "sitemap.xml")
    sm = open(sm_path, encoding="utf-8").read()
    block = "  <!-- huong-dan -->\n" + "".join(
        f"  <url>\n    <loc>{BASE}{page_url(s)}</loc>\n    <lastmod>{today}</lastmod>\n  </url>\n" for s in order) + "  <!-- /huong-dan -->\n"
    if "<!-- huong-dan -->" in sm:
        sm = re.sub(r"  <!-- huong-dan -->.*?<!-- /huong-dan -->\n", lambda _m: block, sm, flags=re.S)
    else:
        sm = sm.replace("</urlset>", block + "</urlset>")
    open(sm_path, "w", encoding="utf-8").write(sm)
    print(f"Dựng {len(order)} trang (phiên bản {version}), {len(used)} ảnh được dùng.")
    if missing:
        print("Ảnh còn thiếu (đang dùng ảnh giữ chỗ):", ", ".join(sorted(missing)))


if __name__ == "__main__":
    main()
