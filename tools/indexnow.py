"""sitemap.xml의 주소를 IndexNow(네이버·빙 등)에 알려 새 글이 빨리 검색에 노출되게 합니다."""
import json, re, urllib.request, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
KEY = "e00a574d111b41c3659e2549489a244a"
HOST = "bloominghappy.studio"
urls = re.findall(r"<loc>([^<]+)</loc>", (ROOT / "sitemap.xml").read_text(encoding="utf-8"))
body = json.dumps({"host": HOST, "key": KEY, "keyLocation": f"https://{HOST}/{KEY}.txt", "urlList": urls}).encode()
for ep in ["https://searchadvisor.naver.com/indexnow", "https://api.indexnow.org/indexnow", "https://www.bing.com/indexnow"]:
    try:
        req = urllib.request.Request(ep, data=body, headers={"Content-Type": "application/json; charset=utf-8"})
        with urllib.request.urlopen(req, timeout=30) as r:
            print(ep, r.status)
    except Exception as e:
        print(ep, "실패", getattr(e, "code", ""), e)
