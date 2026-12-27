#!/usr/bin/env python3
"""검색 노출용 개별 페이지를 생성합니다.

- 배경화면: wallpaper/<slug>/index.html
- 캐릭터:   characters/<slug>/index.html
- 새소식:   news/<posts.json의 id>/index.html (posts.json을 읽어 자동 생성)
- 목록:     wallpaper/, characters/, news/ 의 index.html
- sitemap.xml 을 함께 갱신합니다.

위 폴더들은 이 스크립트가 생성하는 전용 폴더입니다. 직접 파일을 넣지 마세요.
새 배경화면·캐릭터를 추가할 때는 아래 WALLPAPERS / CHARACTERS 목록에 항목을 추가하세요.
"""
import html
import json
import re
import shutil
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = "https://bloominghappy.studio"
SITE = "피어나는기쁨.STUDIO"

CHARACTERS = [
    dict(slug="jjondeok", name="쫀떡 대소동", sub="Jjondeok", img="wpt_jj12",
         desc=["몰려오는 쫀떡을 막는 귀여운 액션 게임 '쫀떡 대소동'입니다.",
               "피어나는기쁨.STUDIO 섬 친구들이 펼치는 쫀득한 소동을 만나보세요."],
         links=[("앱스토어에서 받기", "https://apps.apple.com/kr/app/id6824554933"),
                ("설치 없이 바로 하기", "https://playgama.ai/play/54vludtvflzfkv")],
         keywords=["쫀떡", "jjondeok"]),
    dict(slug="tinofamille", name="티노네 방앗간", sub="Tinofamille", img="wpt_tn12",
         desc=["공룡 친구들이 꾸려 가는 힐링 떡집 '티노네 방앗간'입니다.",
               "인스타그램 2D 애니메이션과 게임으로 만나실 수 있습니다."],
         links=[("앱스토어에서 받기", "https://apps.apple.com/kr/app/id6836724430"),
                ("인스타그램", "https://www.instagram.com/tinofamille_/")],
         keywords=["티노", "tino"]),
    dict(slug="badanyang", name="받아냥", sub="Badanyang", img="wpt_bn12",
         desc=["말하면 받아 적는 고양이 노트 '받아냥'입니다.",
               "쿠키·라떼·쪼꼬·모찌 고양이 네 마리가 녹음을 받아 적고 일기를 꾸며 줍니다."],
         links=[("앱스토어에서 받기", "https://apps.apple.com/kr/app/id6829224958")],
         keywords=["받아냥", "badanyang"]),
    dict(slug="myosungjae", name="묘성재", sub="Myosungjae", img="wpt_my12",
         desc=["웹툰으로 읽는 사주와 타로, '묘성재'입니다.",
               "운세와 타로를 포근한 이야기로 전해 드립니다."],
         links=[("묘성재 바로가기", "https://myosungjae.bloominghappy.studio")],
         keywords=["묘성재", "myosung"]),
    dict(slug="happyfit", name="해피핏", sub="HappyFit", img="wpt_pn12",
         desc=["피니와 함께하는 PT 회원관리 앱 '해피핏'입니다.",
               "회원 기록을 쉽고 따뜻하게 관리해 보세요."],
         links=[("해피핏 둘러보기", "https://bloominghappyfit.co.kr/start")],
         keywords=["해피핏", "피니", "happyfit", "pini"]),
    dict(slug="chorang", name="거북이 초초랑 랑랑 애니메이션", sub="Chorang & Happy", img="wpt_cr12",
         desc=["거북이 초초·랑랑의 '초랑이야기'와 버추얼 아티스트 Happy의 애니메이션입니다.",
               "피어나는기쁨.STUDIO가 만드는 짧고 따뜻한 애니메이션을 만나보세요."],
         links=[("유튜브 「초랑이야기」", "https://youtu.be/69q-SIJFRCI")],
         keywords=["초랑", "애니메이션", "anim", "chorang"]),
    dict(slug="hati-roji", name="스티커", sub="OGQ", img="wpt_hp12",
         desc=["섬 친구들 이모티콘 '스티커'입니다.",
               "네이버 OGQ 마켓에서 만나실 수 있습니다."],
         links=[("OGQ 스티커 보러가기", "https://ogqmarket.naver.com/creators/bloomhappy_studio")],
         keywords=["스티커", "하티", "로지", "sticker", "hati", "ogq"]),
]

WALLPAPERS = [
    dict(slug="myosungjae-2027-new-year", code="my", mm="01", title="묘성재 2027 새해 배경화면", character="myosungjae"),
    dict(slug="badanyang-2027-new-year", code="bn", mm="01", title="받아냥 2027 새해 배경화면", character="badanyang"),
    dict(slug="jjondeok-2027-new-year", code="jj", mm="01", title="쫀떡 대소동 2027 새해 배경화면", character="jjondeok"),
    dict(slug="chorang-2027-new-year", code="cr", mm="01", title="거북이 초초랑랑 2027 새해 배경화면", character="chorang"),
    dict(slug="tinofamille-2027-new-year", code="tn", mm="01", title="티노네 방앗간 2027 새해 배경화면", character="tinofamille"),
    dict(slug="happyfit-2027-new-year", code="pn", mm="01", title="피니 2027 새해 배경화면", character="happyfit"),
    dict(slug="happy-2027-new-year", code="hp", mm="01", title="해피 2027 새해 배경화면", character="hati-roji"),
    dict(slug="myosungjae-christmas", code="my", mm="12", title="묘성재의 크리스마스", character="myosungjae"),
    dict(slug="badanyang-christmas", code="bn", mm="12", title="받아냥의 크리스마스", character="badanyang"),
    dict(slug="jjondeok-christmas", code="jj", mm="12", title="쫀떡 대소동 크리스마스", character="jjondeok"),
    dict(slug="chorang-christmas", code="cr", mm="12", title="거북이 초초랑랑 크리스마스", character="chorang"),
    dict(slug="tinofamille-christmas", code="tn", mm="12", title="티노네 크리스마스", character="tinofamille"),
    dict(slug="happyfit-christmas", code="pn", mm="12", title="해피핏 크리스마스", character="happyfit"),
    dict(slug="happy-christmas", code="hp", mm="12", title="해피 크리스마스", character="hati-roji"),
]
MONTH = {"12": ("12월", "December"), "01": ("2027년 1월", "January")}

CSS = """
*{box-sizing:border-box}body{margin:0;font-family:'Nanum Myeongjo',serif;color:#3a3230;
background:linear-gradient(180deg,#a9d7f2 0,#dff2fc 340px,#fdf6ec 100%);min-height:100vh}
a{color:inherit;text-decoration:none}img{max-width:100%;display:block}
.top{max-width:1080px;margin:0 auto;padding:22px 20px;display:flex;flex-wrap:wrap;gap:14px;
align-items:center;justify-content:space-between}
.logo{font-weight:800;font-size:20px;letter-spacing:.02em}
.logo span{font-family:Jost,sans-serif;font-weight:500}
nav{display:flex;gap:8px;flex-wrap:wrap}nav a{background:rgba(255,255,255,.75);padding:8px 16px;
border-radius:999px;font-size:15px}nav a:hover{background:#fff}
.wrap{max-width:880px;margin:10px auto 60px;padding:0 16px}
.card{background:#fff8ee;border-radius:28px;padding:34px 30px 40px;
box-shadow:0 18px 40px rgba(90,130,160,.18)}
.crumb{font-size:14px;color:#8a7a72;margin-bottom:14px}.crumb a:hover{text-decoration:underline}
.label{font-family:Jost,sans-serif;letter-spacing:.22em;font-size:12px;color:#c98a5a;
text-transform:uppercase;margin:0 0 8px}
h1{font-size:34px;line-height:1.35;margin:0 0 10px}
.date{color:#9a8a80;font-size:15px;margin:0 0 22px}
.hero{border-radius:20px;margin:0 auto 26px;max-height:560px;width:auto;object-fit:contain}
video.hero{width:100%}
p.body{font-size:17px;line-height:1.9;margin:0 0 16px;white-space:pre-line}
p.body a{color:#d97742;text-decoration:underline;word-break:break-all}
.btns{display:flex;gap:10px;flex-wrap:wrap;margin:26px 0 6px}
.btn{background:#f4a259;color:#fff;padding:13px 24px;border-radius:999px;font-size:16px;
box-shadow:0 6px 16px rgba(244,162,89,.4)}.btn:hover{background:#ee8f3c}
.btn.sub{background:#fff;color:#3a3230;border:1px solid #ead9c8;box-shadow:none}
h2{font-size:22px;margin:42px 0 16px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(180px,1fr));gap:16px}
.item{background:#fff;border-radius:18px;overflow:hidden;box-shadow:0 8px 20px rgba(90,130,160,.12)}
.item img{width:100%;height:150px;object-fit:cover}
.item .t{padding:12px 14px;font-size:15px;line-height:1.5}
.item .d{padding:0 14px 14px;font-size:13px;color:#9a8a80}
.versions{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:18px;margin:8px 0}
.versions .btn{display:inline-block;margin:4px 2px;padding:10px 16px;font-size:14px}
.versions figure{margin:0;text-align:center}.versions img{border-radius:18px;margin:0 auto 12px}
figcaption{color:#8a7a72;font-size:14px;margin-bottom:10px}
footer{text-align:center;color:#8a7a72;font-size:14px;padding:0 16px 44px;line-height:2}
.ntab{display:flex;flex-wrap:wrap;gap:8px;margin:18px 0 4px}
.ntab button{border:1px solid #e4dccf;background:#fff;color:#55504a;border-radius:999px;padding:8px 14px;font:600 14px Pretendard,sans-serif;cursor:pointer}
.ntab button[aria-pressed="true"]{background:#2c2c2a;color:#fff;border-color:#2c2c2a}
.blog li[hidden]{display:none}
@media(max-width:560px){.ntab{flex-wrap:nowrap;overflow-x:auto;scrollbar-width:none;margin:14px -20px 4px;padding:0 20px 6px}.ntab::-webkit-scrollbar{display:none}.ntab button{white-space:nowrap;font-size:13.5px;padding:7px 12px}}
.blog{list-style:none;margin:10px 0 0;padding:0}
.blog li{border-bottom:1px solid #ece2d6}.blog li:last-child{border-bottom:0}
.blog a{display:flex;gap:24px;align-items:center;padding:22px 2px}
.blog .bt{flex:1;min-width:0}
.blog .bc{display:inline-block;background:#f6ece0;color:#8a6a52;font-size:13px;padding:3px 10px;border-radius:6px;margin-bottom:8px}
.blog h2{font-size:20px;line-height:1.45;margin:0 0 8px}
.blog a:hover h2{text-decoration:underline;text-underline-offset:4px}
.blog p{margin:0 0 8px;font-size:15px;line-height:1.7;color:#6b5f58;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.blog time{font-size:13px;color:#9a8a80}
.blog img{flex:none;width:220px;aspect-ratio:16/10;object-fit:cover;border-radius:12px}
@media(max-width:560px){h1{font-size:27px}.card{padding:26px 20px 32px}
.blog a{gap:14px;align-items:flex-start;padding:16px 0}.blog img{width:104px;aspect-ratio:1/1;border-radius:10px}
.blog h2{font-size:16px}.blog p{font-size:13.5px}}
"""


def esc(s):
    return html.escape(str(s or ""), quote=True)


def find_img(keyword):
    files = [p.name for p in ROOT.iterdir() if p.is_file() and keyword in p.name
             and p.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp")]
    files.sort(key=lambda n: (not n.startswith("img_"), n))
    return files[0] if files else ""


def abs_url(path):
    if not path:
        return ""
    if path.startswith(("http", "mailto:", "tel:")):
        return path
    return BASE + "/" + path.lstrip("./").lstrip("/")


def normalize_posts(raw):
    """posts.json의 짧은 키(id/c/t/b/img/at/k)를 읽기 쉬운 형태로 바꿉니다."""
    if isinstance(raw, dict):
        raw = raw.get("posts") or list(raw.values())
    posts = []
    for p in raw:
        if not isinstance(p, dict):
            continue
        body = p.get("b") or p.get("body") or ""
        raw_body = body
        media = re.findall(r"\[\[(.+?)\]\]", body)
        body = re.sub(r"\[\[.+?\]\]", "", body)
        body = re.sub(r"\[([^\]]+)\]\((https?://[^)]+)\)", r"\1 (\2)", body).strip()
        img = p.get("img") or ""
        if isinstance(img, list):
            img = img[0] if img else ""
        date = ""
        at = p.get("at")
        if at:
            ts = at / 1000 if at > 1e12 else at
            date = datetime.fromtimestamp(ts, timezone(timedelta(hours=9))).strftime("%Y.%m.%d")
        posts.append(dict(
            id=p.get("id", ""), title=p.get("t") or p.get("title") or "",
            category=p.get("c") or p.get("category") or "새소식", body=body,
            img=img, date=p.get("date") or date, media=media,
            keywords=p.get("k") or [], raw=raw_body,
            url=p.get("url") or p.get("link") or p.get("u") or "",
            urlLabel=p.get("urlLabel") or ""))
    return [p for p in posts if p["id"] and p["title"]]


def page(path, title, desc, body, image="", kind="WebPage", date=""):
    url = f"{BASE}/{path}"
    ld = {"@context": "https://schema.org", "@type": kind, "name": title,
          "description": desc, "url": url,
          "publisher": {"@type": "Organization", "name": SITE, "url": BASE + "/"}}
    if image:
        ld["image"] = abs_url(image)
    if date:
        ld["datePublished"] = date
    doc = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<script async src="https://www.googletagmanager.com/gtm.js?id=GTM-M8G7DWZX"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());</script>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{esc(title)} | {SITE}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="article">
<meta property="og:site_name" content="{SITE}">
<meta property="og:title" content="{esc(title)} | {SITE}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{esc(abs_url(image))}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Nanum+Myeongjo:wght@400;700;800&family=Jost:wght@400;500&display=swap" rel="stylesheet">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<style>{CSS}</style>
</head>
<body>
<header class="top">
<a class="logo" href="/">피어나는기쁨<span>.STUDIO</span></a>
<nav><a href="/wallpaper/">배경화면</a><a href="/characters/">캐릭터</a><a href="/news/">새소식</a></nav>
</header>
<main class="wrap"><article class="card">
{body}
</article></main>
<footer>© 2026 {SITE}<br><a href="/">홈으로</a> · <a href="/wallpaper/">배경화면</a> · <a href="/characters/">캐릭터</a> · <a href="/news/">새소식</a></footer>
<script>(function(){{var a=[].slice.call(document.querySelectorAll('img.hero'));a.forEach(function(im,i){{im.style.scrollMarginTop='16px';if(i<a.length-1){{im.style.cursor='pointer';im.addEventListener('click',function(){{a[i+1].scrollIntoView({{behavior:'smooth',block:'start'}})}})}}}})}})();</script><script>(function(){{if(!/Instagram|FBAN|FBAV|KAKAOTALK|NAVER|Line[/]|Threads|Barcelona|; wv[)]/i.test(navigator.userAgent))return;document.addEventListener('click',function(e){{var a=e.target.closest&&e.target.closest('a[target="_blank"]');if(!a||!/^https?:/.test(a.href))return;e.preventDefault();location.href=a.href}},true)}})();</script></body>
</html>
"""
    out = ROOT / path / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(doc, encoding="utf-8")
    return url


def render_body(raw, title):
    """본문을 순서대로 그림·영상·버튼·소제목과 함께 그립니다."""
    out, n = [], 0
    for part in re.split(r"(\[\[.+?\]\])", raw or ""):
        m = re.fullmatch(r"\[\[(.+?)\]\]", part)
        if m:
            v = m.group(1).strip()
            if v.startswith("btn:"):
                label, _, href = v[4:].partition("|")
                out.append(f'<p class="btns"><a class="btn" href="{esc(abs_url(href.strip()))}">{esc(label.strip())}</a></p>')
            elif v.lower().endswith((".mp4", ".webm", ".mov")):
                out.append(f'<video class="hero" controls playsinline preload="metadata" src="{esc(abs_url(v))}"></video>')
            else:
                n += 1
                out.append(f'<img class="hero" loading="lazy" src="{esc(abs_url(v))}" alt="{esc(title)} 사진 {n}">')
            continue
        for para in re.split(r"\n\s*\n", part.strip()):
            para = para.strip()
            if not para:
                continue
            if para.startswith("■"):
                head, _, rest = para.partition("\n")
                out.append(f"<h2>{esc(head.lstrip('■ ').strip())}</h2>")
                para = rest.strip()
                if not para:
                    continue
            h = re.sub(r"(https?://[^\s<]+)", r'<a href="\1">\1</a>', esc(para)).replace("\n", "<br>")
            out.append(f'<p class="body">{h}</p>')
    return "\n".join(out)


def excerpt(raw, n=140):
    t = re.sub(r"\[\[.*?\]\]", " ", raw or "")
    t = re.sub(r"(?m)^\s*(■|👉).*$", " ", t)
    t = re.sub(r"\s+", " ", t).strip()
    return t[:n] + ("…" if len(t) > n else "")


def blog_list(posts):
    out = []
    for p in posts:
        image = f'<img src="{esc(abs_url(p["img"]))}" alt="{esc(p["title"])}" loading="lazy">' if p["img"] else ""
        out.append(f'<li data-k="{esc(" ".join(p.get("keywords") or []))}"><a href="/news/{p["id"]}/"><div class="bt"><span class="bc">{esc(p["category"])}</span>'
                   f'<h2>{esc(p["title"])}</h2><p>{esc(excerpt(p.get("raw") or p["body"]))}</p>'
                   f'<time>{esc(p["date"])}</time></div>{image}</a></li>')
    return '<ul class="blog">' + "".join(out) + "</ul>"


HF_LINKS = ('<div class="btns"><a class="btn" href="https://bloominghappyfit.co.kr/start">해피핏 둘러보기</a>'
            '<a class="btn sub" href="/health/">피니의 건강상식 보기</a></div>')


NEWS_TABS = [("", "전체"), ("anim", "초랑이야기"), ("tale", "한복 고양이 전래동화"), ("happy", "해피"), ("sticker", "스티커"), ("myo", "묘성재"), ("fit", "해피핏"),
             ("health", "피니의 건강상식"), ("tino", "티노네 방앗간"), ("jj", "쫀떡 대소동"), ("bn", "받아냥"), ("req", "작업 의뢰")]


def news_tabs():
    b = "".join(f'<button type="button" data-k="{k}" aria-pressed="{"true" if not k else "false"}">{n}</button>' for k, n in NEWS_TABS)
    js = ("<script>(function(){var T=document.getElementById('ntab');T.addEventListener('click',function(e){var b=e.target.closest('button');if(!b)return;"
          "var k=b.dataset.k;T.querySelectorAll('button').forEach(function(x){x.setAttribute('aria-pressed',x===b)});"
          "var n=0;document.querySelectorAll('.blog li').forEach(function(li){li.hidden=k&&(' '+li.dataset.k+' ').indexOf(' '+k+' ')<0;if(!li.hidden)n++});"
          "var m=document.getElementById('nomsg');if(!m){m=document.createElement('p');m.id='nomsg';m.className='body';T.after(m)}"
          "m.hidden=n>0;m.textContent=k==='tale'?'첫 이야기 「흥부와 놀부」가 곧 올라와요':'아직 올린 소식이 없어요';});"
          "document.addEventListener('DOMContentLoaded',function(){var h=location.hash.slice(1);if(h){var t=T.querySelector('[data-k=\"'+h+'\"]');if(t)t.click();}});})();</script>")
    return f'<div class="ntab" id="ntab">{b}</div>' + js


def cards(items):
    out = []
    for href, img, title, sub in items:
        image = f'<img src="{esc(abs_url(img))}" alt="{esc(title)}" loading="lazy">' if img else ""
        out.append(f'<a class="item" href="{href}">{image}<div class="t">{esc(title)}</div>'
                   f'<div class="d">{esc(sub)}</div></a>')
    return '<div class="grid">' + "".join(out) + "</div>"


def main():
    for d in ("wallpaper", "characters", "news"):
        shutil.rmtree(ROOT / d, ignore_errors=True)
    urls = [(BASE + "/", "", "1.0")]
    posts = normalize_posts(json.loads((ROOT / "posts.json").read_text(encoding="utf-8")))
    char_by_slug = {c["slug"]: c for c in CHARACTERS}
    for c in CHARACTERS:
        c["image"] = find_img(c["img"])

    # 배경화면 개별 페이지
    wp_items = []
    for w in WALLPAPERS:
        files = sorted(p.name for p in ROOT.glob(f"wpt_{w['code']}{w['mm']}*.jpg"))
        w["files"] = files
        w["image"] = files[0] if files else ""
        wp_items.append((f"/wallpaper/{w['slug']}/", w["image"], w["title"], MONTH[w["mm"]][0] + " 배경화면"))
    for w in WALLPAPERS:
        char = char_by_slug.get(w["character"], {})
        mon, mon_en = MONTH[w["mm"]]
        desc = (f"피어나는기쁨.STUDIO {mon} 배경화면 '{w['title']}'입니다. "
                "휴대폰 배경화면으로 무료로 내려받아 사용하실 수 있습니다.")
        versions = ""
        for f in w["files"]:
            wid = f[4:-4]
            last = wid[-1]
            ver = "ver. " + (last.upper() if last.isalpha() else "A")
            versions += (f'<figure><img src="/{f}" alt="{esc(w["title"])} {ver}" loading="lazy">'
                         f"<figcaption>{ver}</figcaption>"
                         f'<a class="btn" href="/{wid}_iphone.jpg" download>아이폰용 받기</a> '
                         f'<a class="btn sub" href="/{wid}_galaxy.jpg" download>갤럭시용 받기</a></figure>')
        others = [i for i in wp_items if i[0] != f"/wallpaper/{w['slug']}/"]
        body = f"""<p class="crumb"><a href="/">홈</a> › <a href="/wallpaper/">배경화면</a> › {esc(w['title'])}</p>
<p class="label">Wallpaper · {mon_en}</p>
<h1>{esc(w['title'])}</h1>
<p class="date">{mon} 배경화면</p>
<p class="body">{esc(desc)}</p>
<div class="versions">{versions}</div>
<div class="btns"><a class="btn sub" href="/characters/{w['character']}/">{esc(char.get('name', ''))} 캐릭터 보기</a>
<a class="btn sub" href="/wallpaper/">다른 배경화면 보기</a></div>
<h2>다른 배경화면</h2>{cards(others)}"""
        urls.append((page(f"wallpaper/{w['slug']}/", f"{w['title']} 배경화면", desc, body,
                          w["image"], "ImageObject"), "", "0.8"))

    # 캐릭터 개별 페이지
    char_items = [(f"/characters/{c['slug']}/", c["image"], c["name"], c["sub"]) for c in CHARACTERS]
    for c in CHARACTERS:
        desc = " ".join(c["desc"])
        btns = "".join(f'<a class="btn" href="{esc(u)}" target="_blank" rel="noopener">{esc(t)}</a>'
                       for t, u in c["links"])
        related = [p for p in posts if any(
            k in p["title"] + p["category"] + " ".join(p["keywords"]) for k in c["keywords"])][:4]
        rel = ""
        if related:
            rel = "<h2>관련 새소식</h2>" + cards(
                [(f"/news/{p['id']}/", p["img"], p["title"], p["date"]) for p in related])
        wps = [i for i, w in zip(wp_items, WALLPAPERS) if w["character"] == c["slug"]]
        wp_html = ("<h2>배경화면</h2>" + cards(wps)) if wps else ""
        others = [i for i in char_items if i[0] != f"/characters/{c['slug']}/"]
        hero = f'<img class="hero" src="/{c["image"]}" alt="{esc(c["name"])}">' if c["image"] else ""
        paras = "".join(f'<p class="body">{esc(d)}</p>' for d in c["desc"])
        body = f"""<p class="crumb"><a href="/">홈</a> › <a href="/characters/">캐릭터</a> › {esc(c['name'])}</p>
<p class="label">Character · {esc(c['sub'])}</p>
<h1>{esc(c['name'])}</h1>
{hero}{paras}
<div class="btns">{btns}<a class="btn sub" href="/characters/">다른 캐릭터 보기</a></div>
{wp_html}{rel}
<h2>섬 친구들</h2>{cards(others)}"""
        urls.append((page(f"characters/{c['slug']}/", c["name"], desc, body,
                          c["image"], "CreativeWork"), "", "0.8"))

    # 새소식 개별 페이지
    news_items = [(f"/news/{p['id']}/", p["img"], p["title"], p["date"]) for p in posts]
    for p in posts:
        date = p["date"].replace(".", "-")
        text = p["body"].strip()
        desc = " ".join(text.split())[:150] or p["title"]
        cta = ""
        if p["url"]:
            cta = (f'<a class="btn" href="{esc(abs_url(p["url"]))}">'
                   f"{esc(p['urlLabel'] or '자세히 보기')}</a>")
        content = render_body(p["raw"], p["title"])
        same = [i for i, q in zip(news_items, posts)
                if q["category"] == p["category"] and q["id"] != p["id"]]
        others = (same + [i for i in news_items if i[0] != f"/news/{p['id']}/" and i not in same])[:6]
        is_h = "health" in p["keywords"]
        crumb_mid = '<a href="/health/">피니의 건강상식</a>' if is_h else '<a href="/news/">새소식</a>'
        list_btn = '<a class="btn sub" href="/health/">건강상식 목록</a>' if is_h else '<a class="btn sub" href="/news/">새소식 목록</a>'
        body = f"""<p class="crumb"><a href="/">홈</a> › {crumb_mid} › {esc(p['category'])}</p>
<p class="label">{esc(p['category'])}</p>
<h1>{esc(p['title'])}</h1>
<p class="date"><time datetime="{date}">{esc(p['date'])}</time></p>
{content}
<div class="btns">{cta}{list_btn}</div>
<h2>{"다른 건강상식" if is_h else "다른 새소식"}</h2>{cards(others)}"""
        urls.append((page(f"news/{p['id']}/", p["title"], desc, body,
                          p["img"], "Article", date), date, "0.7"))

    # 목록 페이지
    latest = max((p["date"].replace(".", "-") for p in posts), default="")
    listings = [
        ("wallpaper/", "배경화면", "피어나는기쁨.STUDIO 캐릭터 배경화면을 무료로 내려받으세요.",
         "Wallpaper", "배경화면", wp_items),
        ("characters/", "캐릭터", "피어나는기쁨.STUDIO의 섬 친구들 캐릭터를 소개합니다.",
         "Characters", "캐릭터", char_items),
        ("news/", "새소식", "피어나는기쁨.STUDIO의 새로운 소식을 전해 드립니다.",
         "News", "새소식", news_items),
        ("happyfit/", "해피핏", "트레이너를 위한 PT 회원관리, 해피핏 소식을 모았어요. 회원이 떠나지 않는 관리, 그 노하우를 그대로 담았어요.",
         "Happy_fit", "해피핏", [i for i, q in zip(news_items, posts) if "fit" in q["keywords"]]),
        ("health/", "피니의 건강상식", "해피핏 피니가 한 장씩 정리한 식단·영양·운동 건강상식. 숫자는 식약처·질병관리청·영양소 섭취기준 원문으로 확인했어요.",
         "Health", "피니의 건강상식", [i for i, q in zip(news_items, posts) if "health" in q["keywords"]]),
    ]
    for path, title, desc, label, crumb, items in listings:
        body = f"""<p class="crumb"><a href="/">홈</a> › {crumb}</p>
<p class="label">{label}</p>
<h1>{title}</h1>
<p class="body">{esc(desc)}</p>
{(news_tabs() + blog_list(posts)) if path == "news/" else blog_list([q for q in posts if "health" in q["keywords"]]) if path == "health/" else (HF_LINKS + blog_list([q for q in posts if "fit" in q["keywords"]])) if path == "happyfit/" else cards(items)}"""
        urls.append((page(path, title, desc, body, items[0][1] if items else ""), latest, "0.9"))

    # sitemap.xml
    urls[0] = (BASE + "/", latest, "1.0")
    entries = "".join(
        f"  <url>\n    <loc>{u}</loc>\n"
        + (f"    <lastmod>{d}</lastmod>\n" if d else "")
        + f"    <changefreq>weekly</changefreq>\n    <priority>{pr}</priority>\n  </url>\n"
        for u, d, pr in urls)
    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + entries + "</urlset>\n", encoding="utf-8")
    print(f"생성 완료: 페이지 {len(urls) - 1}개, sitemap URL {len(urls)}개")


if __name__ == "__main__":
    main()
