#!/usr/bin/env python3
"""귀코목 알지 — 정적 페이지 생성기.

원본 데이터
  - data/diseases.json            30개 질환 목록·순서·발행일
  - data/conditions/<slug>.json    발행한 질환 한 편의 본문·구조화 데이터 (질환당 한 파일)

이 스크립트가 다시 만드는 것
  - 대문(index.html)의 탐험로 목록과 JSON-LD (build: 마커 사이)
  - 귀/코/목 허브 페이지
  - 질환 페이지 (data/conditions/<slug>.json 이 있는 발행 질환)
  - sitemap.xml, llms.txt
마지막에 tools/check.py 로 구조화 데이터를 점검한다.

새 질환 발행
  1. data/conditions/chronic-sinusitis.json 을 복사해 <slug>.json 작성
  2. data/diseases.json 해당 항목에 "published": "YYYY-MM-DD" 추가
     (질환 페이지 대신 글이 있으면 "article": "<글 slug>" 를 달면 목록에서 그 글이 열린다)
  3. python3 tools/build.py

질환 그림 바꾸기(대문 '세 갈래 탐험로', 네모난 작은 그림)
  - assets/stops/<slug>.webp (또는 .jpg, .png) 파일을 넣고 python3 tools/build.py 를 돌리면
    코드로 그린 그림(<slug>.svg) 대신 그 그림이 나옵니다. 네모(1:1), 한 변 288px 정도면 충분합니다.
  - 코드로 그린 그림은 tools/draw_stops.py 가 만듭니다.

사용: python3 tools/build.py
"""
import hashlib
import json
import re
import subprocess
import sys
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://entrg.net"
CSS_V = "20261223a"
DATA = json.loads((ROOT / "data" / "diseases.json").read_text(encoding="utf-8"))
COND_DIR = ROOT / "data" / "conditions"
ART_DIR = ROOT / "data" / "articles"

SITE_NAME = "귀코목 알지"
SITE_DESC = "귀, 코, 목 안쪽 길을 따라가며 이비인후과 질환의 증상, 검사, 치료를 이비인후과 전문의가 설명하는 의학정보 사이트."
PHYSICIAN = f"{SITE}/#physician"
WEBSITE = f"{SITE}/#website"
SPECIALTY = "https://schema.org/Otolaryngologic"
REGION_EN = {"ear": "Ear", "nose": "Nose", "throat": "Throat"}

HEAD = """<!doctype html>
<html lang="ko">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title}</title>
  <meta name="description" content="{desc}">
  <link rel="canonical" href="{url}">
  <meta property="og:type" content="{og_type}">
  <meta property="og:site_name" content="귀코목 알지">
  <meta property="og:title" content="{og_title}">
  <meta property="og:description" content="{og_desc}">
  <meta property="og:url" content="{url}">
  <meta property="og:locale" content="ko_KR">
  <meta name="theme-color" content="#fcfdfc">
  <link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin>
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">
  <link rel="stylesheet" href="/assets/site.css?v={css_v}">
  <link rel="stylesheet" href="/assets/theme.css?v=20261228s7">
  <script>try{{var a=sessionStorage.getItem("entrg-arrive");if(a){{sessionStorage.removeItem("entrg-arrive");document.documentElement.classList.add("arrive","arrive-"+a)}}}}catch(e){{}}</script>
  <script src="/assets/nav.js?v=20261228s7" defer></script>
  <link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
  <script type="application/ld+json">
{jsonld}
  </script>
</head>
<body>
  <a class="skip" href="#main">본문으로 건너뛰기</a>
  <header class="site-header">
    <a class="wordmark" href="/"><span class="dots" aria-hidden="true"><i></i><i></i><i></i></span>귀코목 알지</a>
    <nav class="site-nav" aria-label="주요 메뉴">
{nav}
    </nav>
  </header>
"""

FOOT = """
  <footer class="site-footer">
    <div class="inner">
      <p>이 사이트의 글은 일반적인 의학 정보이며 진료를 대신하지 않습니다. 증상이 있거나 오래 지속되면 이비인후과 진료를 받으세요.</p>
      <p>작성·검수 이비인후과 전문의 박종원 © 2026 귀코목 알지</p>
    </div>
  </footer>
</body>
</html>
"""

NAV = [("ear", "/ear/", "귀"), ("nose", "/nose/", "코"), ("throat", "/throat/", "목"), ("about", "/about/", "소개")]


CHEVRON = '<svg width="10" height="7" viewBox="0 0 10 7" aria-hidden="true"><path d="M1 1l4 4 4-4" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></svg>'


def nav_sub(region):
    """머리글에서 귀·코·목 아래로 펼쳐지는 세부 항목. 여는 동작은 assets/nav.js."""
    rid, name = region["id"], region["name"]
    out = [f'        <div class="nav-sub" id="nav-{rid}" hidden>', '          <div class="nav-sub-in">',
           f'            <p class="nav-go"><a href="/{rid}/">{name} 탐험하기</a><span>{escape(region["route"])}</span></p>',
           '            <div class="nav-groups">']
    for seg in region["segments"]:
        lis = []
        for st in seg["stops"]:
            href = stop_href(region, seg, st)
            nm = escape(st["name"])
            lis.append(f'<li><a href="{href}">{nm}</a></li>' if href
                       else f'<li><span>{nm}<span class="sr-only"> (준비 중)</span></span></li>')
        out.append(f'              <div><p>{escape(seg["name"])}</p><ul>{"".join(lis)}</ul></div>')
    out += ['            </div>', '            <p class="nav-note">밑줄이 없는 항목은 준비 중입니다.</p>', '          </div>', '        </div>']
    return "\n".join(out)


def nav(current=None):
    regions = {r["id"]: r for r in DATA["regions"]}
    out = []
    for key, href, label in NAV:
        cur = ' aria-current="page"' if key == current else ""
        if key not in regions:
            out.append(f'      <a href="{href}"{cur}>{label}</a>')
            continue
        out.append(f'      <div class="nav-item">')
        out.append(f'        <span class="nav-top"><a href="{href}"{cur}>{label}</a>'
                   f'<button type="button" hidden aria-expanded="false" aria-controls="nav-{key}" aria-label="{label} 세부 항목">{CHEVRON}</button></span>')
        out.append(nav_sub(regions[key]))
        out.append('      </div>')
    return "\n".join(out)


# 손으로 쓴 페이지의 머리글 메뉴도 같은 것으로 맞춥니다.
HAND_PAGES = [("index.html", None), ("about/index.html", "about"), ("404.html", None)]


def sync_nav():
    for rel, cur in HAND_PAGES:
        p = ROOT / rel
        s = p.read_text(encoding="utf-8")
        s = re.sub(r'(<nav class="site-nav"[^>]*>\n).*?(\n    </nav>)', lambda m: m.group(1) + nav(cur) + m.group(2), s, count=1, flags=re.S)
        p.write_text(s, encoding="utf-8")


def ld(graph, indent="  "):
    obj = {"@context": "https://schema.org", "@graph": graph}
    return "\n".join(indent + l for l in json.dumps(obj, ensure_ascii=False, indent=2).splitlines())


def head(*, title, desc, url, jsonld, nav_current, og_type="website", og_title=None, og_desc=None):
    return HEAD.format(title=escape(title), desc=escape(desc), url=url, og_type=og_type,
                       og_title=escape(og_title or title), og_desc=escape(og_desc or desc),
                       css_v=CSS_V, jsonld=jsonld, nav=nav(nav_current))


def strip_tags(s):
    return re.sub(r"<[^>]+>", "", s)


def ko_date(iso):
    y, m, d = iso.split("-")
    return f"{int(y)}년 {int(m)}월 {int(d)}일"


def stop_path(region, seg, stop):
    base = seg.get("base", region["id"])
    return f"/{base}/{stop['slug']}/"


def stop_href(region, seg, stop):
    """목록에서 이 질환을 여는 주소. 질환 페이지가 있으면 그것, 없고 글이 연결돼 있으면 글."""
    if stop.get("published"):
        return stop_path(region, seg, stop)
    if stop.get("article"):
        return f"/{region['id']}/{stop['article']}/"
    return None


def published_stops():
    for r in DATA["regions"]:
        for s in r["segments"]:
            for st in s["stops"]:
                if st.get("published"):
                    yield r, s, st


def load_condition(slug):
    p = COND_DIR / f"{slug}.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


# ---------- 공용 노드 ----------
def website_node():
    return {"@type": "WebSite", "@id": WEBSITE, "url": f"{SITE}/", "name": SITE_NAME,
            "alternateName": "ENTRG", "description": SITE_DESC, "inLanguage": "ko-KR",
            "publisher": {"@id": PHYSICIAN}}


def person_stub():
    return {"@type": "Person", "@id": PHYSICIAN, "name": "박종원", "jobTitle": "이비인후과 전문의",
            "url": f"{SITE}/about/"}


def anatomy_node(r):
    return {"@type": "AnatomicalStructure", "name": r["name"], "alternateName": REGION_EN[r["id"]]}


def breadcrumb(url, items):
    return {"@type": "BreadcrumbList", "@id": url + "#breadcrumb",
            "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": u}
                                for i, (n, u) in enumerate(items)]}


# ---------- 대문 ----------
# 대문 '지금 읽을 수 있는 글'의 카드 그림. 글이 새로 열리면 여기에 그림을 더합니다(그림이 없으면 카드에 나오지 않음).
READ_CARDS = [("preauricular-fistula", "/assets/figures/card-fistula.svg", 800, 600),
              ("tinnitus", "/assets/figures/tinnitus-high-frequency-trt/hero.webp", 1200, 675),
              ("chronic-sinusitis", "/assets/figures/card-sinusitis.svg", 800, 600)]


def read_cards():
    stops = {st["slug"]: (r, s, st) for r in DATA["regions"] for s in r["segments"] for st in s["stops"]}
    titles = {a["slug"]: a["title"] for a in load_articles()}
    out = ['      <ul class="read-grid">']
    for slug, src, w, h in READ_CARDS:
        r, s, st = stops[slug]
        href = stop_href(r, s, st)
        if not href:
            continue
        title = titles.get(st.get("article"), st["name"])
        out.append(f'        <li><img src="{src}" width="{w}" height="{h}" alt="" loading="lazy">'
                   f'<h3><a href="{href}">{escape(title)}</a></h3><p>{escape(st["symptom"])}</p></li>')
    out.append("      </ul>")
    return "\n".join(out)


STOP_DIR = ROOT / "assets" / "stops"
STOP_FALLBACK = {"chronic-sinusitis": "/assets/figures/card-sinusitis.svg"}


def stop_pic(slug):
    """질환의 작은 그림. 사진 파일(webp·jpg·png)이 있으면 그것, 없으면 코드로 그린 svg."""
    for ext in ("webp", "jpg", "png", "svg"):
        f = STOP_DIR / f"{slug}.{ext}"
        if f.exists():
            v = hashlib.md5(f.read_bytes()).hexdigest()[:6]
            return f"/assets/stops/{slug}.{ext}?v={v}"
    if slug in STOP_FALLBACK:
        return STOP_FALLBACK[slug]
    raise SystemExit(f"그림이 없습니다: assets/stops/{slug}.webp")


def route_list(region, with_symptom=False, indent="        "):
    lines = [f'{indent}<ol class="line {region["id"]}">']
    soon = 0
    for seg in region["segments"]:
        has_open = any(stop_href(region, seg, st) for st in seg["stops"])
        seg_cls = "seg has-open" if has_open else "seg"
        lines.append(f'{indent}  <li class="{seg_cls}" aria-hidden="true">{escape(seg["name"])}</li>')
        for st in seg["stops"]:
            name = escape(st["name"])
            sym = f'<span class="sym">{escape(st["symptom"])}</span>' if with_symptom else ""
            pic = "" if with_symptom else f'<img src="{stop_pic(st["slug"])}" width="72" height="72" alt="" loading="lazy">'
            href = stop_href(region, seg, st)
            if href:
                lines.append(f'{indent}  <li class="stop open">{pic}<a href="{href}">{name}</a>{sym}</li>')
            else:
                lines.append(f'{indent}  <li class="stop">{pic}<span class="soon">{name}<span class="sr-only"> (준비 중)</span></span>{sym}</li>')
                soon += 1
    lines.append(f"{indent}</ol>")
    if soon and not with_symptom:
        # 대문 휴대폰 화면: 글이 있는 질환만 먼저 보이고, 준비 중인 질환은 이 단추로 펼칩니다(guide.js).
        lines.append(f'{indent}<button type="button" class="more-soon" hidden aria-expanded="false">준비 중인 질환 {soon}개 더 보기</button>')
    return "\n".join(lines)


def home_jsonld(page_title, page_desc):
    url = f"{SITE}/"
    hubs = [(f"{r['name']}: {r['route']}", f"{SITE}/{r['id']}/") for r in DATA["regions"]]
    webpage = {
        "@type": "WebPage", "@id": url + "#webpage", "url": url, "name": page_title,
        "description": page_desc, "inLanguage": "ko-KR", "isPartOf": {"@id": WEBSITE},
        "about": [anatomy_node(r) for r in DATA["regions"]],
        "author": {"@id": PHYSICIAN},
        "hasPart": [{"@id": u + "#webpage"} for _, u in hubs],
        "mainEntity": {"@type": "ItemList", "name": "귀코목 탐험로", "numberOfItems": len(hubs),
                       "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "url": u}
                                           for i, (n, u) in enumerate(hubs)]},
    }
    return [website_node(), person_stub(), webpage]


def build_home():
    parts = ['      <div class="route-grid">']
    for r in DATA["regions"]:
        parts.append(f'        <div class="route-col">')
        parts.append(f'          <h3><a href="/{r["id"]}/">{r["name"]}</a><small>{escape(r["route"])}</small></h3>')
        parts.append(f'          <p>{escape(r["intro"])}</p>')
        parts.append(route_list(r, indent="          "))
        parts.append("        </div>")
    parts.append("      </div>")
    parts.append('      <p class="route-note">그림 일부는 이해를 돕기 위해 AI로 만든 의학 일러스트입니다.</p>')
    block = "\n".join(parts)
    p = ROOT / "index.html"
    s = p.read_text(encoding="utf-8")
    s = re.sub(r"(<!-- build:routes -->)(.*?)(\s*<!-- /build:routes -->)",
               lambda m: m.group(1) + "\n" + block + m.group(3), s, flags=re.S)
    s = re.sub(r"(<!-- build:reads -->)(.*?)(\s*<!-- /build:reads -->)",
               lambda m: m.group(1) + "\n" + read_cards() + m.group(3), s, flags=re.S)
    title = re.search(r"<title>(.*?)</title>", s).group(1)
    desc = re.search(r'<meta name="description" content="(.*?)">', s).group(1)
    js = "  <script type=\"application/ld+json\">\n" + ld(home_jsonld(title, desc)) + "\n  </script>"
    s = re.sub(r"(<!-- build:jsonld -->\n)(.*?)(\n\s*<!-- /build:jsonld -->)",
               lambda m: m.group(1) + js + m.group(3), s, flags=re.S)
    p.write_text(s, encoding="utf-8")


# ---------- 허브 ----------
def build_hub(r):
    url = f"{SITE}/{r['id']}/"
    count = sum(len(s["stops"]) for s in r["segments"])
    names = [st["name"] for s in r["segments"] for st in s["stops"]]
    desc = f"{r['name']} 질환 {count}가지: {', '.join(names[:6])} 등. 증상, 검사, 치료를 이비인후과 전문의가 설명합니다."
    items = []
    for s in r["segments"]:
        for st in s["stops"]:
            href = stop_href(r, s, st)
            if href:
                items.append({"@type": "ListItem", "position": len(items) + 1,
                              "url": SITE + href, "name": st["name"]})
    page = {"@type": "CollectionPage", "@id": url + "#webpage", "url": url,
            "name": f"{r['name']} 질환 안내", "description": desc, "inLanguage": "ko-KR",
            "isPartOf": {"@id": WEBSITE}, "breadcrumb": {"@id": url + "#breadcrumb"},
            "about": anatomy_node(r), "specialty": SPECIALTY,
            "reviewedBy": {"@id": PHYSICIAN}}
    if items:
        page["hasPart"] = [{"@id": it["url"] + "#webpage"} for it in items]
        page["mainEntity"] = {"@type": "ItemList", "numberOfItems": len(items), "itemListElement": items}
    graph = [page, breadcrumb(url, [(SITE_NAME, f"{SITE}/"), (r["name"], url)])]
    h = head(title=f"{r['name']} 질환 안내 | 귀코목 알지", og_title=f"{r['name']}: {r['route']}",
             desc=desc, url=url, jsonld=ld(graph), nav_current=r["id"])
    body = f"""
  <main id="main" class="wrap c-{r['id']}">
    <div class="page-head">
      <p class="crumbs"><a href="/">귀코목 알지</a><span aria-hidden="true">/</span>{r['name']}</p>
      <h1><span class="dot" aria-hidden="true"></span>{r['name']}: {escape(r['route'])}</h1>
      <p class="lede">{escape(r['intro'])} 길을 따라 {count}가지 질환을 차례로 정리하고 있습니다.</p>
      <p class="legend">색이 채워진 정류장은 지금 읽을 수 있는 글이고, 빈 정류장은 차례로 열립니다.</p>
    </div>
    <div class="hub-body">
{route_list(r, with_symptom=True, indent="      ")}
{hub_side(r)}
    </div>
  </main>
"""
    out = ROOT / r["id"] / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(h + body + FOOT, encoding="utf-8")


def hub_side(r, ind="      "):
    """넓은 화면 오른쪽: 이 길에서 지금 읽을 수 있는 글과 질문창으로 가는 길(휴대폰은 질문창 링크만)."""
    cards = []
    for seg in r["segments"]:
        for st in seg["stops"]:
            href = stop_href(r, seg, st)
            if href:
                cards.append(f'{ind}    <li><a class="hs-card" href="{href}">'
                             f'<b>{escape(st["name"])}</b><span class="hs-sym">{escape(st["symptom"])}</span></a></li>')
    out = [f'{ind}<aside class="hub-side" aria-label="읽을 수 있는 글">']
    if cards:
        out.append(f'{ind}  <p class="hs-kicker">지금 읽을 수 있는 글 {len(cards)}편</p>')
        out.append(f'{ind}  <ul class="hs-list">')
        out += cards
        out.append(f'{ind}  </ul>')
    out.append(f'{ind}  <a class="hs-ask" href="/#ask-title">증상을 적어서 물어보기</a>')
    out.append(f'{ind}</aside>')
    return "\n".join(out)


# ---------- 질환 페이지 ----------
def render_blocks(blocks, ind="      "):
    out = []
    for b in blocks:
        if "h2" in b:
            out.append(f"\n{ind}<h2>{b['h2']}</h2>")
        elif "p" in b:
            cls = f' class="{b["class"]}"' if b.get("class") else ""
            out.append(f"{ind}<p{cls}>{b['p']}</p>")
            if b.get("class") == "definition":
                out.append("")
        elif "ul" in b:
            out.append(f"{ind}<ul>")
            out += [f"{ind}  <li>{li}</li>" for li in b["ul"]]
            out.append(f"{ind}</ul>")
        elif "steps" in b:
            out.append(f'{ind}<ol class="steps">')
            out += [f"{ind}  <li><strong>{s['title']}</strong>{s['text']}</li>" for s in b["steps"]]
            out.append(f"{ind}</ol>")
        elif "fig" in b:
            svg = (FIG_DIR / f"{b['fig']}.svg").read_text(encoding="utf-8").strip()
            cap = f"\n{ind}  <figcaption>{b['caption']}</figcaption>" if b.get("caption") else ""
            out.append(f'\n{ind}<figure class="fig fig-anat">\n{svg}{cap}\n{ind}</figure>\n')
        elif "alert" in b:
            a = b["alert"]
            out.append(f'\n{ind}<section class="alert" aria-labelledby="alert-title">')
            out.append(f'{ind}  <h2 id="alert-title">{a["title"]}</h2>')
            out.append(f"{ind}  <ul>")
            out += [f"{ind}    <li>{li}</li>" for li in a["ul"]]
            out.append(f"{ind}  </ul>")
            if a.get("p"):
                out.append(f"{ind}  <p>{a['p']}</p>")
            out.append(f"{ind}</section>")
        else:
            raise ValueError(f"알 수 없는 본문 블록: {b}")
    return "\n".join(out)


TOC_JS = ("(function(){var L=[].slice.call(document.querySelectorAll('.toc a'));if(!L.length||!('IntersectionObserver'in window))return;"
          "var H=L.map(function(a){return document.getElementById(a.hash.slice(1))});"
          "var io=new IntersectionObserver(function(){var y=innerHeight*.35,c=0;H.forEach(function(h,i){if(h&&h.getBoundingClientRect().top<y)c=i});"
          "L.forEach(function(a,i){a.setAttribute('aria-current',i===c?'true':'false')})},{rootMargin:'0px 0px -60% 0px'});"
          "H.forEach(function(h){h&&io.observe(h)})})();")


def with_toc(art_html, ind="    "):
    """본문 h2에 id를 달고, 넓은 화면 오른쪽에 붙는 '이 글의 차례'를 만든다(휴대폰에서는 숨김)."""
    items, n = [], 0

    def rep(m):
        nonlocal n
        hid, inner = m.group(1), m.group(2)
        if not hid:
            n += 1
            hid = f"sec-{n}"
        label = re.sub(r"<[^>]+>", "", inner).strip()
        cls = ' class="toc-alert"' if hid == "alert-title" else ""
        items.append(f'{ind}    <li{cls}><a href="#{hid}">{escape(label)}</a></li>')
        return f'<h2 id="{hid}">{inner}</h2>'

    out = re.sub(r'<h2(?: id="([^"]+)")?>(.*?)</h2>', rep, art_html)
    if len(items) < 3:
        return out
    nav = "\n".join([f'{ind}<nav class="toc" aria-label="이 글의 차례">', f'{ind}  <p class="toc-title">이 글의 차례</p>',
                     f'{ind}  <ol>'] + items + [f'{ind}  </ol>', f'{ind}</nav>', f'{ind}<script>{TOC_JS}</script>'])
    return out + "\n" + nav


def add_toc(body):
    return re.sub(r'    <article class="article prose">.*?</article>', lambda m: with_toc(m.group(0)), body, count=1, flags=re.S)


def condition_jsonld(c, r, seg, st, url):
    cond = c["condition"]
    cid = url + "#condition"
    page = {
        "@type": "MedicalWebPage", "@id": url + "#webpage", "url": url, "name": c["seoTitle"],
        "description": c["metaDescription"], "inLanguage": "ko-KR",
        "isPartOf": {"@id": WEBSITE}, "breadcrumb": {"@id": url + "#breadcrumb"},
        "about": {"@id": cid}, "mainEntity": {"@id": cid},
        "specialty": SPECIALTY,
        "audience": {"@type": "PeopleAudience", "audienceType": "환자"},
        "medicalAudience": {"@type": "MedicalAudience", "audienceType": "Patient"},
        "author": {"@id": PHYSICIAN}, "reviewedBy": {"@id": PHYSICIAN},
        "datePublished": st["published"], "lastReviewed": c["lastReviewed"], "dateModified": c["dateModified"],
    }
    cites = []
    for ref in c.get("references", []):
        node = {"@type": "ScholarlyArticle", "name": ref["name"], "description": ref["citation"]}
        if ref.get("year"):
            node["datePublished"] = str(ref["year"])
        same = []
        if ref.get("doi"):
            same.append(f"https://doi.org/{ref['doi']}")
            node["identifier"] = {"@type": "PropertyValue", "propertyID": "DOI", "value": ref["doi"]}
        if ref.get("pubmed"):
            same.append(f"https://pubmed.ncbi.nlm.nih.gov/{ref['pubmed']}/")
        if same:
            node["sameAs"] = same
        cites.append(node)
    if cites:
        page["citation"] = cites
    condition = {
        "@type": "MedicalCondition", "@id": cid, "name": cond["name"],
        "alternateName": cond["alternateName"], "url": url, "description": cond["description"],
        "code": [{"@type": "MedicalCode", "code": x["code"], "codingSystem": x["codingSystem"]} for x in cond["codes"]],
        "relevantSpecialty": SPECIALTY,
        "associatedAnatomy": {"@type": "AnatomicalStructure", **cond["anatomy"]},
        "signOrSymptom": [{"@type": "MedicalSymptom", "name": n} for n in cond["symptoms"]],
        "riskFactor": [{"@type": "MedicalRiskFactor", "name": n} for n in cond["riskFactors"]],
        "typicalTest": [{"@type": t["type"], "name": t["name"]} for t in cond["tests"]],
        "possibleTreatment": [{"@type": t["type"], "name": t["name"],
                               **({"alternateName": t["alternateName"]} if t.get("alternateName") else {})}
                              for t in cond["treatments"]],
        "possibleComplication": cond["complications"],
    }
    faq = {"@type": "FAQPage", "@id": url + "#faq", "isPartOf": {"@id": url + "#webpage"},
           "mainEntity": [{"@type": "Question", "name": strip_tags(f["q"]),
                           "acceptedAnswer": {"@type": "Answer", "text": strip_tags(f["a"])}} for f in c["faq"]]}
    crumbs = breadcrumb(url, [(SITE_NAME, f"{SITE}/"), (r["name"], f"{SITE}/{r['id']}/"), (cond["name"], url)])
    return [page, person_stub(), condition, faq, crumbs]


def build_condition(r, seg, st, c):
    path = stop_path(r, seg, st)
    url = SITE + path
    h = head(title=f"{c['seoTitle']} | 귀코목 알지", og_title=c["seoTitle"], og_type="article",
             desc=c["metaDescription"], og_desc=c.get("ogDescription"), url=url,
             jsonld=ld(condition_jsonld(c, r, seg, st, url)), nav_current=r["id"])
    faq = "\n".join(f"""        <details>
          <summary>{f['q']}</summary>
          <p>{f['a']}</p>
        </details>""" for f in c["faq"])
    refs = " · ".join(ref["short"] for ref in c.get("references", []))
    ref_line = f"<br>\n        <strong>참고</strong> {refs}" if refs else ""
    body = f"""
  <main id="main" class="wrap c-{r['id']}">
    <div class="page-head">
      <p class="crumbs"><a href="/">귀코목 알지</a><span aria-hidden="true">/</span><a href="/{r['id']}/">{r['name']}</a><span aria-hidden="true">/</span>{escape(seg['name'])}</p>
      <h1><span class="dot" aria-hidden="true"></span>{c['title']}</h1>
    </div>

    <article class="article prose">
{render_blocks(c['body'])}

      <section class="faq" aria-labelledby="faq-title">
        <h2 id="faq-title">자주 묻는 질문</h2>
{faq}
      </section>

      <div class="reviewed">
        <p><strong>작성·검수</strong> 이비인후과 전문의 <a href="/about/">박종원</a><br>
        <strong>최종 검수일</strong> <time datetime="{c['lastReviewed']}">{ko_date(c['lastReviewed'])}</time>{ref_line}</p>
      </div>
    </article>
  </main>
"""
    body = add_toc(body)
    out = ROOT / path.strip("/") / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(h + body + FOOT, encoding="utf-8")


# ---------- 글(article) 페이지 ----------
FIG_DIR = ROOT / "assets" / "figures"


def load_articles():
    if not ART_DIR.exists():
        return []
    return [json.loads(p.read_text(encoding="utf-8")) for p in sorted(ART_DIR.glob("*.json"))]


def article_path(a):
    return f"/{a['region']}/{a['slug']}/"


def render_article_blocks(a, ind="      "):
    fdir = FIG_DIR / a["slug"]
    out, rest = [], []

    def flush():
        if rest:
            out.append(render_blocks(rest, ind))
            rest.clear()

    first_img = True
    for b in a["body"]:
        if "svg" in b:
            flush()
            svg = (fdir / f"{b['svg']}.svg").read_text(encoding="utf-8").strip()
            cap = f"\n{ind}  <figcaption>{b['caption']}</figcaption>" if b.get("caption") else ""
            out.append(f'\n{ind}<figure class="fig">\n{svg}{cap}\n{ind}</figure>')
        elif "img" in b:
            flush()
            src = next((fdir / f"{b['img']}.{ext}" for ext in ("webp", "jpg", "png") if (fdir / f"{b['img']}.{ext}").exists()), None)
            if not src:
                print(f"  (그림 없음, 건너뜀: {a['slug']}/{b['img']})")
                continue
            rel = "/" + str(src.relative_to(ROOT)).replace("\\", "/")
            load = 'fetchpriority="high"' if first_img else 'loading="lazy"'
            first_img = False
            cap = f"\n{ind}  <figcaption>{b['caption']}</figcaption>" if b.get("caption") else ""
            dim = ""
            try:
                from PIL import Image
                with Image.open(src) as im:
                    dim = f' width="{im.width}" height="{im.height}"'
            except Exception:
                pass
            out.append(f'\n{ind}<figure class="fig">\n{ind}  <img src="{rel}" alt="{escape(b["alt"])}"{dim} {load} decoding="async">{cap}\n{ind}</figure>')
        elif "note" in b:
            flush()
            out.append(f'{ind}<p class="note">{b["note"]}</p>')
        elif "summary" in b:
            flush()
            out.append(f'{ind}<section class="summary" aria-labelledby="summary-title">')
            out.append(f'{ind}  <h2 id="summary-title">요약</h2>')
            out.append(f"{ind}  <ul>")
            out += [f"{ind}    <li>{li}</li>" for li in b["summary"]]
            out.append(f"{ind}  </ul>")
            out.append(f"{ind}</section>")
        else:
            rest.append(b)
    flush()
    return "\n".join(out)


def article_jsonld(a, r, url):
    cond = a["condition"]
    cid = url + "#condition"
    page = {
        "@type": "MedicalWebPage", "@id": url + "#webpage", "url": url, "name": a["seoTitle"],
        "description": a["metaDescription"], "inLanguage": "ko-KR",
        "isPartOf": {"@id": WEBSITE}, "breadcrumb": {"@id": url + "#breadcrumb"},
        "about": {"@id": cid}, "mainEntity": {"@id": cid},
        "specialty": SPECIALTY,
        "audience": {"@type": "PeopleAudience", "audienceType": "환자"},
        "medicalAudience": {"@type": "MedicalAudience", "audienceType": "Patient"},
        "author": {"@id": PHYSICIAN}, "reviewedBy": {"@id": PHYSICIAN},
        "datePublished": a["published"], "lastReviewed": a["lastReviewed"], "dateModified": a["dateModified"],
    }
    imgs = [b for b in a["body"] if "img" in b]
    for b in imgs:
        for ext in ("webp", "jpg", "png"):
            f = FIG_DIR / a["slug"] / f"{b['img']}.{ext}"
            if f.exists():
                page["image"] = f"{SITE}/assets/figures/{a['slug']}/{f.name}"
                break
        if "image" in page:
            break
    condition = {
        "@type": "MedicalCondition", "@id": cid, "name": cond["name"],
        "alternateName": cond["alternateName"], "url": url, "description": cond["description"],
        "code": [{"@type": "MedicalCode", "code": x["code"], "codingSystem": x["codingSystem"]} for x in cond["codes"]],
        "relevantSpecialty": SPECIALTY,
        "associatedAnatomy": {"@type": "AnatomicalStructure", **cond["anatomy"]},
        "signOrSymptom": [{"@type": "MedicalSymptom", "name": n} for n in cond["symptoms"]],
        "riskFactor": [{"@type": "MedicalRiskFactor", "name": n} for n in cond["riskFactors"]],
        "typicalTest": [{"@type": t["type"], "name": t["name"]} for t in cond["tests"]],
        "possibleTreatment": [{"@type": t["type"], "name": t["name"],
                               **({"alternateName": t["alternateName"]} if t.get("alternateName") else {})}
                              for t in cond["treatments"]],
    }
    faq = {"@type": "FAQPage", "@id": url + "#faq", "isPartOf": {"@id": url + "#webpage"},
           "mainEntity": [{"@type": "Question", "name": strip_tags(f["q"]),
                           "acceptedAnswer": {"@type": "Answer", "text": strip_tags(f["a"])}} for f in a["faq"]]}
    crumbs = breadcrumb(url, [(SITE_NAME, f"{SITE}/"), (r["name"], f"{SITE}/{r['id']}/"), (a["title"], url)])
    return [page, person_stub(), condition, faq, crumbs]


def build_article(a):
    r = next(x for x in DATA["regions"] if x["id"] == a["region"])
    path = article_path(a)
    url = SITE + path
    h = head(title=f"{a['seoTitle']} | 귀코목 알지", og_title=a["seoTitle"], og_type="article",
             desc=a["metaDescription"], og_desc=a.get("ogDescription"), url=url,
             jsonld=ld(article_jsonld(a, r, url)), nav_current=r["id"])
    faq = "\n".join(f"""        <details>
          <summary>{f['q']}</summary>
          <p>{f['a']}</p>
        </details>""" for f in a["faq"])
    cta = f'\n      <p class="cta">{a["cta"]}</p>\n' if a.get("cta") else ""
    body = f"""
  <main id="main" class="wrap c-{r['id']}">
    <div class="page-head">
      <p class="crumbs"><a href="/">귀코목 알지</a><span aria-hidden="true">/</span><a href="/{r['id']}/">{r['name']}</a><span aria-hidden="true">/</span>{escape(a['segment'])}</p>
      <h1><span class="dot" aria-hidden="true"></span>{a['title']}</h1>
    </div>

    <article class="article prose">
{render_article_blocks(a)}

      <section class="faq" aria-labelledby="faq-title">
        <h2 id="faq-title">자주 묻는 질문</h2>
{faq}
      </section>
{cta}
      <div class="reviewed">
        <p><strong>작성·검수</strong> 이비인후과 전문의 <a href="/about/">박종원</a><br>
        <strong>최종 검수일</strong> <time datetime="{a['lastReviewed']}">{ko_date(a['lastReviewed'])}</time></p>
      </div>
    </article>
  </main>
"""
    body = add_toc(body)
    out = ROOT / path.strip("/") / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(h + body + FOOT, encoding="utf-8")


# ---------- sitemap, llms.txt ----------
def build_sitemap():
    urls = [(f"{SITE}/", None), (f"{SITE}/about/", None), (f"{SITE}/explore/", None)]
    urls += [(f"{SITE}/{r['id']}/", None) for r in DATA["regions"]]
    for r, s, st in published_stops():
        c = load_condition(st["slug"])
        urls.append((SITE + stop_path(r, s, st), (c or {}).get("dateModified", st["published"])))
    urls += [(SITE + article_path(a), a["dateModified"]) for a in load_articles()]
    lines = ['<?xml version="1.0" encoding="UTF-8"?>',
             '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for loc, mod in urls:
        lm = f"<lastmod>{mod}</lastmod>" if mod else ""
        lines.append(f"  <url><loc>{loc}</loc>{lm}</url>")
    lines.append("</urlset>")
    (ROOT / "sitemap.xml").write_text("\n".join(lines) + "\n", encoding="utf-8")


def build_llms():
    out = [f"# {SITE_NAME}", "",
           f"> {SITE_DESC} 작성·검수: 이비인후과 전문의 박종원.", "",
           "모든 질환 페이지는 증상, 바로 진료가 필요한 신호, 원인, 검사, 단계별 치료, 생활 관리, 자주 묻는 질문 순서로 구성되며 "
           "MedicalWebPage·MedicalCondition·FAQPage 구조화 데이터를 함께 제공합니다.", "",
           "## 부위별 안내", ""]
    for r in DATA["regions"]:
        n = sum(len(s["stops"]) for s in r["segments"])
        out.append(f"- [{r['name']}: {r['route']}]({SITE}/{r['id']}/): {r['intro']} 질환 {n}가지.")
    out += ["", "## 질환 페이지", ""]
    for r, s, st in published_stops():
        c = load_condition(st["slug"])
        desc = c["metaDescription"] if c else st["symptom"]
        out.append(f"- [{st['name']}]({SITE}{stop_path(r, s, st)}): {desc}")
    arts = load_articles()
    if arts:
        out += ["", "## 글", ""]
        out += [f"- [{a['title']}]({SITE}{article_path(a)}): {a['metaDescription']}" for a in arts]
    out += ["", "## 작성자", "", f"- [이비인후과 전문의 박종원]({SITE}/about/): 약력과 전문 분야", ""]
    (ROOT / "llms.txt").write_text("\n".join(out), encoding="utf-8")


if __name__ == "__main__":
    sync_nav()
    build_home()
    for region in DATA["regions"]:
        build_hub(region)
    built = []
    for r, s, st in published_stops():
        c = load_condition(st["slug"])
        if c:
            build_condition(r, s, st, c)
            built.append(st["slug"])
    arts = []
    for a in load_articles():
        build_article(a)
        arts.append(a["slug"])
    build_sitemap()
    build_llms()
    print("built: index, hubs", [r["id"] for r in DATA["regions"]], "conditions", built, "articles", arts, "sitemap, llms.txt")
    sys.exit(subprocess.call([sys.executable, str(ROOT / "tools" / "check.py")]))
