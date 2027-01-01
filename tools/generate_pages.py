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
from email.utils import format_datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = "https://bloominghappy.studio"
SITE = "피어나는기쁨 스튜디오"
# 예전 글과 페이지의 제목을 키워드로 모두 고친 날. 검색엔진이 다시 읽어 가게 수정일로 씁니다.
REVISED = "2026-12-31"
SNS = [("인스타그램", "https://www.instagram.com/bloomhappy.studio"), ("유튜브", "https://www.youtube.com/@bloomhappy.studio"),
       ("스레드", "https://www.threads.com/@bloomhappy.studio"), ("네이버 블로그", "https://blog.naver.com/bloominghappy_studio")]
ORG = {"@type": "Organization", "name": SITE, "alternateName": ["피어나는기쁨", "Bloominghappy.studio"], "url": BASE + "/",
       "logo": BASE + "/og.jpg", "sameAs": [u for _, u in SNS]}

CHARACTERS = [
    dict(slug="jjondeok", name="쫀떡 대소동", sub="Jjondeok", img="wpt_jj12",
         desc=["몰려오는 쫀떡을 막는 귀여운 액션 게임 '쫀떡 대소동'입니다.",
               "피어나는기쁨 스튜디오 섬 친구들이 펼치는 쫀득한 소동을 만나보세요."],
         links=[("앱스토어에서 받기", "https://apps.apple.com/kr/app/id6824554933"),
                ("토스에서 쫀떡 대소동 하기", "https://tossminiapp.com/s/pmF2eZ4d"),
                ("설치 없이 바로 하기", "https://playgama.ai/play/54vludtvflzfkv")],
         keywords=["쫀떡", "jjondeok"]),
    dict(slug="tinofamille", name="티노네 방앗간", sub="Tinofamille", img="wpt_tn12",
         desc=["공룡 친구들이 꾸려 가는 힐링 떡집 '티노네 방앗간'입니다.",
               "인스타그램 2D 애니메이션과 게임으로 만나실 수 있습니다."],
         links=[("앱스토어에서 받기", "https://apps.apple.com/kr/app/id6836724430"),
                ("토스에서 티노네 방앗간 하기", "https://tossminiapp.com/s/JA43qePd"),
                ("Instagram", "https://www.instagram.com/tinofamille_/")],
         keywords=["티노", "tino"]),
    dict(slug="badanyang", name="받아냥", sub="Badanyang", img="wpt_bn12",
         desc=["말하면 받아 적는 고양이 노트 '받아냥'입니다.",
               "말하는 동안 글자가 바로 뜨고, AI 정리와 퀴즈까지 이어집니다."],
         links=[("앱스토어에서 받기", "https://apps.apple.com/kr/app/id6829224958")],
         keywords=["받아냥", "badanyang"]),
    dict(slug="myosungjae", name="묘성재", sub="Myosungjae", img="wpt_my12",
         desc=["웹툰으로 읽는 사주와 타로, '묘성재'입니다.",
               "운세와 타로를 포근한 이야기로 전해 드립니다."],
         links=[("묘성재 바로가기", "https://myoseongjae.kr"),
                ("토스에서 묘성재 보기", "https://tossminiapp.com/s/H21LzoEv")],
         keywords=["묘성재", "myosung"]),
    dict(slug="happyfit", name="해피핏", sub="HappyFit", img="wpt_pn12",
         desc=["피니와 함께하는 PT 회원관리 앱 '해피핏'입니다.",
               "회원 기록을 쉽고 따뜻하게 관리해 보세요."],
         links=[("해피핏 둘러보기", "https://bloominghappyfit.co.kr/start")],
         keywords=["해피핏", "피니", "happyfit", "pini"]),
    dict(slug="chorang", name="거북이 초초랑 랑랑 애니메이션", sub="Chorang & Happy", img="wpt_cr12",
         desc=["거북이 초초·랑랑의 '초랑이야기'와 버추얼 아티스트 Happy의 애니메이션입니다.",
               "피어나는기쁨 스튜디오가 만드는 짧고 따뜻한 애니메이션을 만나보세요."],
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
h1,h2{word-break:keep-all}
h1{font-size:34px;line-height:1.35;margin:0 0 10px}
.date{color:#9a8a80;font-size:15px;margin:0 0 22px}
.hero{border-radius:20px;margin:0 auto 26px;max-height:560px;width:auto;object-fit:contain}
video.hero{width:100%}
p.body{font-size:17px;line-height:1.9;margin:0 0 22px;white-space:pre-line;word-break:keep-all}
p.body a{color:#d97742;text-decoration:underline;word-break:break-all}
.btns{display:flex;gap:10px;flex-wrap:wrap;margin:26px 0 6px}
.btn{background:#f4a259;color:#fff;padding:13px 24px;border-radius:999px;font-size:16px;
box-shadow:0 6px 16px rgba(244,162,89,.4)}.btn:hover{background:#ee8f3c}
.btn.sub{background:#fff;color:#3a3230;border:1px solid #ead9c8;box-shadow:none}
h2{font-size:22px;margin:42px 0 16px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(180px,1fr));gap:16px}
.item{background:#fff;border-radius:18px;overflow:hidden;box-shadow:0 8px 20px rgba(90,130,160,.12)}
.item img{width:100%;height:150px;object-fit:cover}
.grid.wk .item img{object-fit:contain;background:#fff}
.grid.wp{grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:20px}
.grid.wp .item img,.grid.wp2 .item img{height:auto;aspect-ratio:1320/2868;object-fit:contain}
@media(max-width:560px){.grid.wp{grid-template-columns:1fr;gap:26px}.grid.wp2{grid-template-columns:1fr 1fr;gap:12px}}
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


# 이름을 몰라도 키워드로 찾아올 수 있게, 캐릭터 페이지마다 검색어·설명·자주 묻는 질문을 넣습니다.
HUB = {
    "badanyang": dict(st="녹음 텍스트 변환 앱 받아냥, 강의 녹음·AI 정리·퀴즈", h1="녹음 텍스트 변환 앱, 받아냥", og="c_bn_1100.jpg",
        text=["필기는 맡기고 듣기만 하세요. 말하는 동안 글자가 바로 뜨고, 강의·회의·인터뷰에 맞게 AI가 핵심만 정리해요.",
              "들은 내용으로 퀴즈까지 풀 수 있어요. 번역, 일정, 일기도 한곳에 있어요."],
        raw="필기는 맡기고 듣기만 하세요.\n말하면 바로 글로 적고,\n핵심 정리와 퀴즈까지 이어지는 앱이에요.\n\n[[./c_bn_1100.jpg]]\n\n[[./c_bn_1130.mp4]]\n\n■ 말하는 동안 글자가 바로 떠요\n\n[[./c_bn_1101.jpg]]\n\n녹음 버튼 하나면 시작돼요.\n지금 하는 말이 그 자리에서 글자로 보여요.\n중요한 순간엔 표시만 눌러 두세요.\n한 번에 1시간까지 녹음할 수 있어요.\n\n받아 적은 문장을 누르면\n그 부분부터 다시 들려요.\n\n■ 긴 녹음도 핵심만 남아요\n\n[[./c_bn_1102.jpg]]\n\n기본, 강의, 회의, 인터뷰, 시험 대비.\n다섯 가지 중에 고르면\n내용에 맞게 AI가 정리해요.\n\n정리본은 이미지로 바로 저장할 수 있어요.\n\n■ 들은 내용으로 퀴즈까지\n\n[[./c_bn_1111.jpg]]\n\n녹음한 내용으로 문제를 내고\n풀이까지 보여 줘요.\n암기카드로 넘기면서 외울 수도 있어요.\n\n■ 외국어는 번역까지 바로\n\n[[./c_bn_1112.jpg]]\n\n받아 적은 글 바로 밑에 번역이 나와요.\n\n■ 일정과 일기도 한곳에\n\n달력에서 날짜를 누르면\n그날 일정, 기록, 일기가 같이 보여요.",
        faq=[("이미 녹음해 둔 파일도 글로 바뀌나요?", "네. 음성, 영상, 사진, PDF 파일을 불러올 수 있어요. 받아냥 플러스나 충전으로 쓰는 기능이에요."),
             ("AI 정리랑 퀴즈는 어떻게 쓰나요?", "로그인한 뒤 받아냥 플러스나 AI 충전으로 쓸 수 있어요. 가격은 앱 안에서 볼 수 있어요."),
             ("영어 녹음도 되나요?", "네. 받아 적은 글 바로 밑에 번역이 같이 나와요.")]),
    "tinofamille": dict(st="방치형 힐링 게임 티노네 방앗간, 공룡 떡집 키우기", h1="방치형 힐링 게임, 티노네 방앗간",
        text=["공룡 셋이 떡집을 하는 모바일 게임이에요. 재료만 채워 두면 꺼 둔 동안에도 떡을 쪄서 팔아요.",
              "손님 도감을 모으고, 가게를 꾸미고, 퍼즐 미니게임도 할 수 있어요."],
        faq=[("계속 켜 둬야 하나요?", "아니에요. 재료가 있으면 꺼 둔 동안에도 떡이 만들어져요. 재료가 떨어지면 멈춰요."),
             ("미니게임도 있나요?", "세 개씩 맞추는 떡팡팡, 떡을 합치는 떡 키우기, 바구니로 받는 떡쏙쏙이 있어요."),
             ("어디서 받나요?", "아이폰은 앱스토어에서 받을 수 있어요. 앱을 설치하지 않아도 토스에서 바로 할 수 있어요.")]),
    "jjondeok": dict(st="귀여운 액션 게임 쫀떡 대소동, 한 손으로 하는 캐릭터 게임", h1="귀여운 액션 게임, 쫀떡 대소동",
        text=["몰려오는 쫀떡을 한 손가락으로 막는 액션 게임이에요. 한 판이 1분 정도라 짧게 하기 좋아요.",
              "우우와 이이 옷 입히기, 쫀떡 도감, 쌓기와 퍼즐이 있는 놀이터도 있어요."],
        faq=[("조작이 어렵나요?", "화면을 누르고 끌면 움직이고, 공격은 저절로 해요."),
             ("설치하지 않고 해 볼 수 있나요?", "앱을 설치하지 않아도 토스나 웹에서 바로 할 수 있어요. 아이폰은 앱스토어에서 받을 수도 있어요."),
             ("난이도를 고를 수 있나요?", "쉬움, 보통, 어려움, 지옥 네 가지예요.")]),
    "myosungjae": dict(st="2027년 운세·사주·타로 웹툰으로 보기, 묘성재", h1="웹툰으로 보는 사주와 타로, 묘성재",
        text=["2027년 신년운세, 연애운, 재물운을 웹툰처럼 한 장씩 읽는 사주·타로예요.",
              "태어난 날짜로 사주를 계산해서, 띠별 운세와 달리 사람마다 다르게 나와요."],
        faq=[("무료로 볼 수 있나요?", "처음 몇 장은 무료로 볼 수 있어요."),
             ("앱을 설치해야 하나요?", "앱을 설치하지 않아도 웹사이트나 토스에서 바로 볼 수 있어요."),
             ("띠별 운세와 뭐가 달라요?", "띠별 운세는 같은 띠면 내용이 같아요. 묘성재는 태어난 날짜로 계산해요."),
             ("풀이는 누가 쓰나요?", "사주 계산 결과로 AI가 써요. 재미로, 참고만 해 주세요.")]),
    "happyfit": dict(st="PT 회원관리 프로그램 해피핏, 수업일지·일정·체형분석", h1="PT 회원관리, 해피핏",
        text=["트레이너가 수업일지, 수업 일정, 회원 식단, 체형분석을 한곳에서 기록하는 PT 회원관리예요.",
              "회원이 떠나지 않는 관리, 그 노하우를 그대로 담았어요."],
        faq=[("수업일지는 어떻게 보내나요?", "수업 중에 체크한 운동이 일지로 바뀌고, 카톡이나 문자로 보낼 수 있어요."),
             ("매주 오는 회원 일정도 매번 적어야 하나요?", "요일을 고르면 반복 일정이 한 번에 들어가요."),
             ("체형 평가도 기록되나요?", "정면·옆면·뒷면 사진과 오버헤드 스쿼트 같은 동적 평가를 남길 수 있어요.")]),
    "chorang": dict(st="거북이 애니메이션 초랑이야기, 귀여운 커플 숏폼 초초랑랑", h1="거북이 애니메이션, 초초랑랑",
        text=["초록 거북이 초초와 노란 거북이 랑랑이 나오는 짧은 애니메이션이에요.",
              "섬에서 친구가 되는 「초랑이야기」와 10초 남짓한 커플 영상을 볼 수 있어요. 한국어와 영어 자막이 같이 나와요."],
        faq=[("어디서 볼 수 있나요?", "유튜브에서 시즌1 여섯 편을 한 번에 이어서 볼 수 있어요."),
             ("스티커도 있나요?", "네이버 OGQ마켓에 초초랑랑 스티커가 있어요.")]),
    "hati-roji": dict(st="블로그 스티커 추천, 네이버 OGQ 움직이는 캐릭터 스티커", h1="블로그 스티커, 네이버 OGQ",
        text=["네이버 블로그와 카페 글, 댓글에 붙이는 캐릭터 스티커예요. 움직이는 세트와 안 움직이는 세트가 따로 있어요.",
              "후기, 이웃 인사, 계절 인사처럼 글에 맞는 문구 스티커를 골라 보세요."],
        faq=[("어디서 사나요?", "네이버 OGQ마켓에서 「피어나는기쁨」 스티커를 볼 수 있어요."),
             ("어디에 쓸 수 있나요?", "네이버 블로그, 카페 글과 댓글에 붙일 수 있어요.")]),
}

# 새소식을 주제로 묶은 키워드 페이지 (news/topic-…)
TOPICS = [
    dict(slug="topic-character", k="req", name="캐릭터·이모티콘 제작", st="캐릭터 제작·이모티콘 제작 의뢰, 과정과 사례 모음",
         text="가게 캐릭터, 회사 마스코트, 움직이는 이모티콘을 어떤 순서로 만드는지 실제 작업으로 보여 드려요. 이모티콘은 네이버 OGQ마켓용으로 만들어요.",
         links=[("캐릭터 제작 문의", "https://kmong.com/gig/938041"), ("이모티콘 제작 문의", "https://kmong.com/gig/828418"),
                ("애니메이션·광고 영상 문의", "https://kmong.com/gig/916800")]),
    dict(slug="topic-folktale", k="tale", name="전래동화 애니메이션", st="한국 전래동화 애니메이션, 한복 고양이가 들려주는 옛이야기",
         text="흥부와 놀부, 콩쥐팥쥐 같은 한국 전래동화를 한복 입은 고양이들이 들려주는 애니메이션이에요. 그림과 목소리는 AI로 만들었어요.",
         links=[("유튜브에서 보기", "https://www.youtube.com/@bloomhappy.studio")]),
    dict(slug="topic-lookbook", k="happy", name="Happy, Virtual Influencer", st="여자 겨울코디 룩북, 버추얼 인플루언서 Happy",
         text="AD · LOOKBOOK · STORY\n숏패딩, 롱스커트, 니트. Happy의 겨울코디를 모았어요.\nHappy(해피)는 AI로 만든 Virtual Influencer예요.",
         links=[("Happy Instagram", "https://www.instagram.com/bloomhappy.studio_happy")]),
]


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
            id=p.get("id", ""), title=p.get("t") or p.get("title") or "", st=p.get("st") or "",
            category=p.get("c") or p.get("category") or "새소식", body=body,
            img=img, date=p.get("date") or date, media=media,
            keywords=p.get("k") or [], raw=raw_body,
            url=p.get("url") or p.get("link") or p.get("u") or "",
            urlLabel=p.get("urlLabel") or ""))
    return [p for p in posts if p["id"] and p["title"]]


def page(path, title, desc, body, image="", kind="WebPage", date="", st="", crumbs=()):
    url = f"{BASE}/{path}"
    ld = {"@context": "https://schema.org", "@type": kind, "name": title,
          "description": desc, "url": url,
          "publisher": ORG}
    if kind == "Service":
        ld["provider"] = ld.pop("publisher")
        ld["serviceType"] = title
        ld["areaServed"] = "KR"
    if image:
        ld["image"] = abs_url(image)
    if kind == "Article":
        ld["headline"] = title
        ld["inLanguage"] = "ko"
        ld["mainEntityOfPage"] = url
        ld["author"] = {"@type": "Organization", "name": SITE, "url": BASE + "/"}
    if date:
        ld["datePublished"] = date
        ld["dateModified"] = max(date, REVISED)
    if crumbs:
        ld = [ld, {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": n, "name": a, "item": BASE + b}
            for n, (a, b) in enumerate(crumbs, 1)]}]
    doc = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<script async src="https://www.googletagmanager.com/gtm.js?id=GTM-M8G7DWZX"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());</script>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{esc(st or title)} | {SITE}</title>
<meta name="description" content="{esc(" ".join(desc.split()))}">
<link rel="canonical" href="{url}">
<link rel="alternate" type="application/rss+xml" title="{SITE}" href="{BASE}/news/rss.xml">
<meta property="og:type" content="article">
<meta property="og:site_name" content="{SITE}">
<meta property="og:title" content="{esc(st or title)}">
<meta property="og:description" content="{esc(" ".join(desc.split()))}">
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
<footer>© 2026 {SITE}<br><a href="/">홈으로</a> · <a href="/wallpaper/">배경화면</a> · <a href="/characters/">캐릭터</a> · <a href="/news/">새소식</a> · <a href="/en/">English</a> · <a href="/privacy/">개인정보처리방침</a><br>{" · ".join(f'<a href="{u}" target="_blank" rel="noopener">{n}</a>' for n, u in SNS)}</footer>
<script>(function(){{var a=[].slice.call(document.querySelectorAll('img.hero'));a.forEach(function(im,i){{im.style.scrollMarginTop='16px';if(i<a.length-1){{im.style.cursor='pointer';im.addEventListener('click',function(){{a[i+1].scrollIntoView({{behavior:'smooth',block:'start'}})}})}}}})}})();</script><script>(function(){{if(!/Instagram|FBAN|FBAV|KAKAOTALK|NAVER|Line[/]|Threads|Barcelona|; wv[)]/i.test(navigator.userAgent))return;document.addEventListener('click',function(e){{var a=e.target.closest&&e.target.closest('a[target="_blank"]');if(!a||!/^https?:/.test(a.href))return;e.preventDefault();location.href=a.href}},true)}})();</script></body>
</html>
"""
    out = ROOT / path / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(doc, encoding="utf-8")
    return url


def render_body(raw, title):
    """본문을 순서대로 그림·영상·버튼·소제목과 함께 그립니다."""
    out, n, sec = [], 0, ""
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
                out.append(f'<img class="hero" loading="lazy" src="{esc(abs_url(v))}" alt="{esc((sec + ', ' if sec else '') + title)}">')
            continue
        for para in re.split(r"\n\s*\n", part.strip()):
            para = para.strip()
            if not para:
                continue
            if para.startswith("■"):
                head, _, rest = para.partition("\n")
                sec = head.lstrip('■ ').strip()
                out.append(f"<h2>{esc(sec)}</h2>")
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


NEWS_TABS = [("", "전체"), ("anim", "초랑이야기"), ("tale", "다시 쓰는 전래동화"), ("happy", "해피"), ("sticker", "스티커"), ("myo", "묘성재"), ("fit", "해피핏"),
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


def big(img):
    """배경화면 미리보기: 작은 wpt_ 대신 큰 wpb_ 그림 쓰기 (있을 때만)"""
    b = img.replace("wpt_", "wpb_").replace(".jpg", ".webp")
    return b if img.startswith("wpt_") and (ROOT / b).exists() else img


def cards(items, cls=""):
    out = []
    for href, img, title, sub in items:
        img = big(img) if cls else img
        image = f'<img src="{esc(abs_url(img))}" alt="{esc(title)}" loading="lazy">' if img else ""
        out.append(f'<a class="item" href="{href}">{image}<div class="t">{esc(title)}</div>'
                   f'<div class="d">{esc(sub)}</div></a>')
    return f'<div class="grid{" " + cls if cls else ""}">' + "".join(out) + "</div>"


# 글마다 맨 앞에 넣는 소개 문장(검색 키워드 포함). 새 글을 올릴 때 tools/leads.json 에 한 줄씩 추가하세요.
_lf = ROOT / "tools" / "leads.json"
LEADS = json.loads(_lf.read_text(encoding="utf-8")) if _lf.exists() else {}
# 글마다 소제목 하나와 마지막 문장에 제목 키워드를 반복합니다. tools/keywords.json 에 k(키워드), from, to(소제목), end(마지막 문장).
_kf = ROOT / "tools" / "keywords.json"
KEYWORDS = json.loads(_kf.read_text(encoding="utf-8")) if _kf.exists() else {}


def with_keyword(pid, raw):
    e = KEYWORDS.get(pid)
    if not e:
        return raw
    raw = re.sub(r"(?m)^■ *" + re.escape(e["from"]) + r" *$", lambda m: "■ " + e["to"], raw, count=1)
    blocks = re.split(r"\n\s*\n", raw.strip())
    i = len(blocks)
    while i > 1 and re.match(r"\s*(\[\[btn:|※|출처)", blocks[i - 1]):
        i -= 1
    return "\n\n".join(blocks[:i] + [e["end"]] + blocks[i:])


# 글 종류 -> 모아 보기 페이지 (링크에 쓰는 말도 검색 키워드)
HUBLINK = [("health", "/health/", "건강상식 더 보기"), ("tale", "/news/topic-folktale/", "전래동화 애니메이션 더 보기"),
           ("happy", "/news/topic-lookbook/", "Happy LOOKBOOK · STORY"), ("req", "/news/topic-character/", "캐릭터·이모티콘 제작 더 보기"),
           ("wall", "/wallpaper/", "2027 새해 배경화면 더 보기"), ("bn", "/characters/badanyang/", "녹음 텍스트 변환 앱 더 보기"),
           ("jj", "/characters/jjondeok/", "귀여운 액션 게임 더 보기"), ("tino", "/characters/tinofamille/", "방치형 힐링 게임 더 보기"),
           ("fit", "/characters/happyfit/", "PT 회원관리 더 보기"), ("myo", "/characters/myosungjae/", "2027년 운세·타로 더 보기"),
           ("sticker", "/characters/hati-roji/", "블로그 스티커 더 보기"), ("anim", "/characters/chorang/", "거북이 애니메이션 더 보기")]



EN_POSTS = [
    dict(slug="tweed-jacket-pleated-skirt-outfit", ko="p1231_happy", img="./c_happy_901.jpg", label="Happy · Virtual Model",
         title="Tweed jacket and pleated skirt outfit, Korean winter style",
         desc="A tweed jacket and pleated skirt outfit for cold days: striped knit, gray mini skirt, cream leg warmers and black loafers. Korean preppy style by virtual model Happy.",
         raw="""A tweed jacket and pleated skirt outfit is one of our favorite Korean winter looks.

A tweed jacket can feel a little too neat on its own. So Happy wears hers with a short gray pleated skirt and a striped knit.

[[./c_happy_901.jpg]]

Cream leg warmers keep it cozy, and black loafers make it look like a school day.

■ What she is wearing

[[./c_happy_902.jpg]]

Jacket: PLACE STUDIO
Knit: non-brand
Skirt: non-brand
Shoes: MASSIMO DUTTI
Bag: NICE GHOST CLUB
Beanie: SCULPTOR

The beanie is not on her head. It hangs on the backpack, and that little bit of red makes the whole outfit cuter.

■ Korean makeup for this look

[[./c_happy_903.jpg]]

Peach cheeks, coral pink lips and half-up hair.

Lip: AMUSE Dew Velvet 06 Lively Rose
Shadow: rom&nd Better Than Palette Dusty Fog Garden
Liner: CLIO Superproof Pen Liner Kill Brown
Mascara: ETUDE Curl Fix Mascara 02 Brown
Shading: peripera V Shading 03 Grayish Cool

[[./c_happy_904.mp4]]

The song is Black Glass of Water by Happy.

Happy is a virtual model made with AI, so real products may look a little different. This is not a sponsored post.

[[btn:Follow Happy on Instagram|https://www.instagram.com/bloomhappy.studio_happy]]

Loafers or boots with a tweed jacket? Which one would you pick?"""),
    dict(slug="cute-3d-food-commercial-bibimbap", ko="p1231_req", img="./c_req_901.jpg", label="Animation",
         title="Cute 3D food commercial: two turtles fall for bibimbap",
         desc="A cute 3D food commercial from Korea. Turtles Chocho and Rangrang try croissants, hot dogs and ramen around the world, then fall for bibimbap. Watch the 30-second video.",
         raw="""This cute 3D food commercial has no talking at all. Just two hungry turtles.

[[./c_req_901.jpg]]

We made it for a bibimbap contest in Korea. It is 30 seconds long, and the stars are Chocho and Rangrang from our animation ChoRang Story.

They travel around the world and taste everything. First, a croissant in front of the Eiffel Tower.

[[./c_req_902.jpg]]

Then a hot dog, then ramen. You can tell from their faces that ramen is not the one.

[[./c_req_903.jpg]]

And then they meet bibimbap, Korean rice mixed with vegetables and red chili paste. They love it so much that they climb right into the lunch box.

[[./c_req_904.jpg]]

Here is the full video.

[[./c_req_905.mp4]]

We make the scenes with AI, then pick and polish each one ourselves. If you need a cute 3D food commercial, send us an email and tell us about your food.

[[btn:Email us|mailto:bloominghappy.studio@gmail.com]]

Croissant, hot dog, ramen or bibimbap? What would you eat first?"""),
]


def english_posts(date):
    urls = []
    for p in EN_POSTS:
        if not (ROOT / "news" / p["ko"] / "index.html").exists():
            continue
        path = f"en/{p['slug']}/"
        others = [(f"/en/{q['slug']}/", q["img"], q["title"], "") for q in EN_POSTS if q is not p]
        body = (f"""<p class="crumb"><a href="/en/">Home</a> › {esc(p['label'])}</p>
<p class="label">{esc(p['label'])}</p>
<h1>{esc(p['title'])}</h1>
{render_body(p['raw'], p['title'])}
<div class="btns"><a class="btn sub" href="/news/{p['ko']}/">Read in Korean</a><a class="btn sub" href="/en/">More from our studio</a></div>
<h2>More posts</h2>{cards(others)}""")
        urls.append((page(path, p["title"], p["desc"], body, p["img"], "Article", date, p["title"],
                          [("Home", "/en/"), (p["title"], "/" + path)]), date, "0.9"))
        en_fix(path, f"/news/{p['ko']}/")
        f = ROOT / "news" / p["ko"] / "index.html"
        d = f.read_text(encoding="utf-8")
        f.write_text(d.replace("</head>", alt(f"/news/{p['ko']}/", "/" + path) + "</head>").replace(
            '<h2>다른 새소식</h2>', f'<div class="btns"><a class="btn sub" href="/{path}">Read in English</a></div><h2>다른 새소식</h2>'), encoding="utf-8")
    return urls


def alt(ko, en):
    return "".join(f'<link rel="alternate" hreflang="{h}" href="{BASE}{u}">\n' for h, u in (("ko", ko), ("en", en), ("x-default", en)))


def en_fix(path, ko):
    f = ROOT / path / "index.html"
    d = f.read_text(encoding="utf-8")
    for a, b in (('<html lang="ko">', '<html lang="en">'), ('"inLanguage": "ko"', '"inLanguage": "en"'),
                 ("| 피어나는기쁨</title>", "| Bloominghappy.studio</title>"),
                 (SITE, "Bloominghappy.studio"), ('피어나는기쁨<span>.STUDIO</span>', 'Bloominghappy<span>.studio</span>'),
                 ('class="logo" href="/"', 'class="logo" href="/en/"'),
                 (">배경화면<", ">Wallpapers<"), (">캐릭터<", ">Characters<"), (">새소식<", ">News<"), (">홈으로<", ">Korean home<"),
                 (' · <a href="/en/">English</a>', ""), (">인스타그램</a>", ">Instagram</a>"), (">유튜브</a>", ">YouTube</a>"), (">스레드</a>", ">Threads</a>"),
                 (' · <a href="https://blog.naver.com/bloominghappy_studio" target="_blank" rel="noopener">네이버 블로그</a>', ""), ("</head>", alt(ko, "/" + path) + "</head>")):
        d = d.replace(a, b)
    f.write_text(d, encoding="utf-8")

def english():
    """해외 검색용 영어 페이지 /en/ 을 만듭니다."""
    g = lambda im, a, t, d, u, l: (f'<h2>{t}</h2><img class="hero" loading="lazy" src="/{im}" alt="{a}">'
                                   f'<p class="body">{d}</p><p class="btns"><a class="btn" href="{u}">{l}</a></p>')
    body = f"""<p class="label">Animation studio in Seoul, Korea</p>
<h1>Cute 3D animation, Korean folktales and free phone wallpapers</h1>
<p class="body">Hi! We are Bloominghappy.studio, a small animation studio in Seoul.
We make cute characters with AI, then give them stories, songs and games.</p>
""" + g("c_req_801.jpg", "Cute 3D turtle characters Chocho and Rangrang in a car", "ChoRang Story: cute 3D turtle animation",
        "Two turtles, Chocho and Rangrang, live on a small island with two black panther friends. Season 1 is on YouTube with English subtitles.",
        "https://www.youtube.com/playlist?list=PLeVmAnDdKe4A", "Watch ChoRang Story") + g(
        "c_tale_301.jpg", "Korean folktale animation with cats in hanbok", "Korean Folktales Retold, with cats in hanbok",
        "Old Korean folktales, played by cats in hanbok. Some endings are different from the ones Koreans grew up with. English, Japanese and Chinese subtitles are available on YouTube.",
        "https://www.youtube.com/playlist?list=PLDFnv5PZsJj8", "Watch all folktales") + g(
        "c_happy_801.jpg", "Happy, a virtual artist and virtual model", "Happy: virtual artist and virtual model",
        "Happy sings and models. Her new song is Black Glass of Water, with English lyrics.",
        "https://youtu.be/diJH4YqLTCE", "Watch the music video") + g(
        "wpt_pn01b.jpg", "Free cute phone wallpaper, a flower character jumping rope", "Free cute wallpapers for iPhone and Galaxy",
        "New wallpapers every month, in two sizes: 1320 x 2868 for iPhone and 1440 x 3120 for Galaxy. Free for personal use.",
        "/wallpaper/", "Get free wallpapers") + g(
        "wpt_jj01b.jpg", "Cute couple characters flying with sheep balloons", "Cute games you can play now",
        "Jjondeok is a cute action game about bouncy rice cakes. Play it in your browser, no install needed.",
        "https://playgama.ai/play/54vludtvflzfkv", "Play in your browser") + """
<h2>From our blog</h2>""" + cards([(f"/en/{q['slug']}/", q["img"], q["title"], "") for q in EN_POSTS]) + """
<h2>Work with us</h2>
<p class="body">We make characters, animated stickers, music videos and short commercials. Tell us your idea by email.</p>
<p class="btns"><a class="btn" href="mailto:bloominghappy.studio@gmail.com">Email us</a>
<a class="btn sub" href="https://www.instagram.com/bloomhappy.studio">Instagram</a>
<a class="btn sub" href="https://www.youtube.com/@bloomhappy.studio">YouTube</a></p>"""
    url = page("en/", "Cute 3D animation, Korean folktales and free phone wallpapers",
               "Cute 3D animation, Korean folktales with cats in hanbok, and free cute wallpapers for iPhone and Galaxy. "
               "Made by Bloominghappy.studio, a small animation studio in Seoul, Korea.", body, "c_req_801.jpg",
               st="Cute 3D Animation, Korean Folktales, Free Wallpapers")
    en_fix("en/", "/")
    return url


# 작업 의뢰 키워드 페이지 (news/topic-…). 한 페이지에 한 주제만.
KAK = "https://kmong.com/gig/916800"
KCH = "https://kmong.com/gig/938041"
MAIL = "mailto:bloominghappy.studio@gmail.com"
WORKS = [
    dict(slug="topic-character-animation", name="AI 캐릭터 애니메이션 제작", img="./c_anim_601.jpg",
         st="AI 캐릭터 애니메이션 제작, 과정과 실제 작업",
         desc="15초 숏폼부터 1분 애니메이션까지, AI 캐릭터 애니메이션 제작 과정과 직접 만든 초랑이야기 장면을 보여 드려요.",
         rel=["p1228_anim", "p1230_req", "p1217_req", "p1221_anim"], btn="애니메이션 제작 문의", url=KAK,
         body='''AI 캐릭터 애니메이션 제작,
우리 캐릭터가 걷고 말하는 영상이에요.
15초 숏폼부터 1분짜리 이야기까지 돼요.

[[./c_anim_601.jpg]]

■ AI 캐릭터 애니메이션 제작, 제일 어려운 건 얼굴

AI로 영상을 뽑으면
장면마다 얼굴이 조금씩 달라져요.

그래서 앞, 옆, 뒤 모습부터 정해요.
눈 크기, 무늬 위치, 색까지요.

[[./c_anim_603.jpg]]

거북이 초초와 랑랑이 나오는 「초랑이야기」도
이렇게 시즌1 여섯 편을 만들었어요.

■ 실제로 만든 장면

[[./c_anim_605.mp4]]

「초랑이야기」 6화예요.
이야기, 장면, 한국어와 영어 자막까지
스튜디오에서 만들었어요.

■ 만드는 순서

1. 어디에 쓸 영상인지 먼저 이야기해요.
2. 캐릭터를 정해요. 이미 있으면 그 캐릭터로 해요.
3. 대본과 장면 구성표를 보여 드려요.
4. 확인받고 나서 영상을 만들어요.
5. 고칠 곳을 고치고 파일을 보내 드려요.

장면 구성표를 볼 때 많이 말씀해 주세요.
영상이 나온 뒤에 바꾸는 것보다 훨씬 빨라요.

■ 받는 것

· 15초 숏폼 : 장면 구성표, 자막, 효과음
· 30초 이야기 : 짧은 대본, 캐릭터 설정표, 배경음악까지
· 1분 애니메이션 : 노래 한 곡이나 AI 음성, 15초 홍보 영상까지

30초부터는 세로와 가로를 둘 다 드려요.

■ 자주 묻는 질문

캐릭터가 없어도 되나요?
네, 캐릭터부터 같이 만들면 돼요.

광고에 써도 되나요?
네, 완성한 영상의 저작권은 추가 비용 없이 넘겨 드려요.

유명 캐릭터처럼 만들어 주나요?
그건 하지 않아요. 새로 만든 캐릭터로만 해요.'''),
    dict(slug="topic-brand-character", name="브랜드 캐릭터 제작", img="./x_p1217_req_06.jpg",
         st="브랜드 캐릭터 제작, 시안부터 3면도까지",
         desc="회사와 가게의 얼굴이 되는 브랜드 캐릭터 제작 과정이에요. 시안, 3면도, 포즈, 표정까지 실제 작업으로 보여 드려요.",
         rel=["p1225_req", "p1221_req", "p1217_req"], btn="캐릭터 제작 문의", url=KCH,
         body='''로고는 기억 못 해도
캐릭터는 기억하는 가게가 있죠.

브랜드 캐릭터 제작은
회사, 가게, 채널의 얼굴을 만드는 일이에요.

[[./x_p1217_req_06.jpg]]

■ 브랜드 캐릭터 제작 전에 정할 것

· 어디에 쓸 건지 (간판, 상세페이지, 영상)
· 누가 볼 건지
· 우리 회사가 하는 일 한 문장

이름은 나중에 정해도 돼요.

■ 로고를 어디에 넣을까

[[./x_p1225_req_04.jpg]]

가슴에 크게 넣으면
캐릭터보다 로고가 먼저 보여요.

토키엘은 로고를 머리핀으로 꽂았어요.
옷을 갈아입혀도 로고가 안 없어져요.

AI 플랫폼 빠나나AI 공모전에 낸 캐릭터라
빠나나AI의 공식 캐릭터는 아니에요.

[[./x_p1225_req_02.jpg]]

로고가 없던 첫 시안이에요.
귀엽긴 한데 어느 회사인지 모르겠죠?

■ 캐릭터가 움직이면

[[./x_p1225_req_v.mp4]]

허공에 선을 그으면 그림이 진짜가 돼요.
회사가 하는 일을 설명 대신 행동으로 보여 준 영상이에요.

■ 만드는 순서

1. 콘셉트와 좋아하는 그림을 받아요.
2. 시안을 보고 방향을 정해요.
3. 앞, 옆, 뒤 모습을 만들어요.
4. 포즈와 표정을 늘려요.
5. 파일을 정리해서 보내 드려요.

■ 받는 것

· 캐릭터 시안
· 3면도 (앞, 옆, 뒤)
· 포즈와 표정
· 흰 배경 파일, 배경을 지운 파일

고르신 구성에 따라 받는 그림 수가 달라요.
2D와 3D 중에 고를 수 있어요.

■ 자주 묻는 질문

이미 있는 캐릭터도 다듬어 주나요?
네, 그림 파일을 보내 주시면 보고 말씀드릴게요.

상표 등록도 되나요?
AI로 만든 그림은 상표나 저작권 등록에 제한이 있을 수 있어요. 등록할 계획이면 먼저 말씀해 주세요.'''),
    dict(slug="topic-moving-emoticon", name="움직이는 이모티콘 제작", img="./c_req_701.jpg",
         st="움직이는 이모티콘 제작, 네이버 OGQ마켓용",
         desc="네이버 OGQ마켓에 올릴 움직이는 이모티콘 제작 과정이에요. 그림 여덟 장으로 움직이는 스티커를 만드는 법까지 보여 드려요.",
         rel=["p1229_req", "p1222_req", "p1218_sticker"], btn="이모티콘 제작 문의", url=KCH,
         body='''내 캐릭터가 채팅창에서 꾸벅 인사하면
글자보다 먼저 웃음이 나와요.

네이버 OGQ마켓에 올릴
움직이는 이모티콘 제작을 맡아요.

[[./c_req_703.mp4]]

■ 움직이는 이모티콘 제작, 그림은 여덟 장

[[./c_req_701.jpg]]

피니가 선물 상자를 여는 스티커예요.
그림 여덟 장을 차례로 돌린 거예요.

처음 그림과 마지막 그림이 이어져야
툭툭 끊기지 않아요.

■ 많이 움직일 필요는 없어요

[[./c_req_702.jpg]]

고개만 갸웃해도 되고
카메라 플래시만 터져도 돼요.

채팅창은 작아서
동작 하나가 더 잘 보여요.

■ 24개가 다 같은 얼굴이려면

[[./x_p1222_req_08.jpg]]

앞, 옆, 뒤 모습을 먼저 정해 두고 그려요.
그래야 울어도 웃어도 같은 고양이예요.

■ 만드는 순서

1. 캐릭터가 있는지, 어디에 쓸지 이야기해요.
2. 캐릭터 모습을 정해요.
3. 넣을 말과 동작을 골라요.
4. 그림을 먼저 보여 드려요.
5. 움직임을 넣고 크기를 맞춰 보내 드려요.

■ 받는 것

· 움직이는 이모티콘 한 개
· 멈춘 이모티콘 24개
· 움직이는 이모티콘 24개

필요한 만큼만 고르시면 돼요.
처음이면 한 개부터 해 보세요.

■ 자주 묻는 질문

카카오톡 이모티콘도 되나요?
카카오톡용은 만들지 않아요. 네이버 OGQ마켓용만 만들어요.

글자 없이도 되나요?
네, 글자가 없으면 여러 상황에 쓰기 좋아요.

등록도 대신 해 주나요?
OGQ마켓에 올리는 건 본인 계정으로 직접 하셔야 해요.'''),
    dict(slug="topic-music-video", name="AI 뮤직비디오 제작", img="./c_happy_801.jpg",
         st="AI 뮤직비디오 제작, 가사부터 영상까지",
         desc="가사와 장면 구성부터 영상까지, AI 뮤직비디오 제작 과정을 Happy와 초랑이야기 뮤직비디오로 보여 드려요.",
         rel=["p1230_happy", "p1223_happy", "p1222_happy", "p1224_anim"], btn="뮤직비디오 제작 문의", url=KAK,
         body='''AI 뮤직비디오 제작,
노래만 있어도 되고 이야기만 있어도 돼요.

가사, 장면, 영상까지
한 편으로 만들어 드려요.

[[./c_happy_801.jpg]]

■ AI 뮤직비디오 제작, 인물 편

[[./c_happy_807.mp4]]

Virtual Artist, Happy의
「Black Glass of Water」예요.

빨간 불 켜진 암실에서 시작해
문을 열고 나가는 데까지 2분.
영어 가사에 한글 자막을 같이 넣었어요.

[[btn:뮤직비디오 전체 보기|https://youtu.be/diJH4YqLTCE]]

■ 캐릭터 편

[[./c_anim_72.jpg]]

사람 대신 캐릭터가 불러도 돼요.
초랑이야기 주제가 「우리들의 섬」은
거북이와 흑표범 네 친구가 주인공이에요.

[[./c_anim_80.mp4]]

■ 만드는 순서

1. 노래가 있는지, 어떤 이야기인지 들어요.
2. 주인공의 얼굴과 옷을 정해요.
3. 가사에 맞춰 장면 구성표를 만들어요.
4. 확인받고 영상을 만들어요.
5. 노래와 자막을 맞춰 보내 드려요.

■ 받는 것

· 1분 뮤직비디오, 세로와 가로
· 노래 한 곡 (가사와 AI 작곡)
· 15초 홍보 영상 한 편

더 길게 만들고 싶으면
15초씩 늘릴 수 있어요.

■ 자주 묻는 질문

제가 가진 노래로도 되나요?
네, 직접 만든 곡이나 써도 되는 곡이면 돼요.

실제 가수 얼굴을 넣을 수 있나요?
유명인을 따라 만드는 작업은 하지 않아요. 새로 만든 인물이나 캐릭터로 해요.

AI로 만든 인물이라고 알려야 하나요?
네, AI 인물이 나오는 영상에는 AI로 만들었다고 적어 드려요.'''),
    dict(slug="topic-local-character", name="지역 캐릭터 디자인", img="./x_p1216_req_01.jpg",
         st="지역 캐릭터 디자인, 울산 고래 포포 이야기",
         desc="지역의 이야기를 담은 캐릭터 디자인 과정이에요. 2026 울산 U잼 영상 공모전 장려상을 받은 아기 고래 포포로 보여 드려요.",
         rel=["p1216_req", "p1230_req"], btn="캐릭터 디자인 문의", url=KCH,
         body='''그 동네에만 있는 이야기,
캐릭터 하나로 보여 줄 수 있어요.

지역 캐릭터 디자인부터
축제, 관광 홍보, 캠페인 영상까지 만들어요.

[[./x_p1216_req_01.jpg]]

■ 지역 캐릭터 디자인, 울산은 고래였어요

주인공은 아기 귀신고래 포포.
몸에 있는 하얀 무늬는
귀신고래의 특징을 그대로 가져왔어요.

[[./x_p1216_req_02.jpg]]

엄마는 머리에 하얀 꽃무늬를 둘렀어요.
가족은 닮으면서도 달라야 하니까요.

■ 동네 사람이 알아보는 장소

[[./x_p1216_req_06.jpg]]

간절곶 소망우체통이에요.
울산 사람이 보고 「어, 저기!」 하게
실제 장소를 넣었어요.

■ 영상으로 보기

[[./c_req_2.mp4]]

이 영상으로 2026 울산 U잼 영상 공모전
AI영상 부문 장려상을 받았어요.

■ 사람 모습의 캐릭터

[[./c_req_401.jpg]]

동물 말고 사람 모습도 돼요.
락이와 동이는 옷 색과 무늬,
어깨 위 동물로 성격을 나눴어요.

■ 만드는 순서

1. 지역 이름, 동물, 색, 이야기를 모아요.
2. 주인공을 정하고 시안을 그려요.
3. 앞, 옆, 뒤 모습을 만들어요.
4. 표정과 포즈를 늘려요.
5. 필요하면 영상까지 이어서 만들어요.

■ 받는 것

· 캐릭터 시안과 3면도
· 표정과 포즈
· 흰 배경 파일, 배경을 지운 파일
· 홍보 영상 (따로 고르기)

■ 자주 묻는 질문

공모전에 낼 캐릭터도 되나요?
공모전마다 AI 사용 규정이 달라요. 공고문을 먼저 보내 주세요.

이름도 지어 주나요?
네, 지역 이름과 이야기에서 같이 찾아요.'''),
]
# 새소식 글 아래 버튼을 주제에 맞는 페이지로 이어 줍니다.
WORK_OF = {
    "p1225_req": "topic-brand-character", "p1221_req": "topic-brand-character", "p1217_req": "topic-brand-character",
    "p1229_req": "topic-moving-emoticon", "p1222_req": "topic-moving-emoticon",
    "p1216_req": "topic-local-character", "p1226_req": "topic-local-character", "p1230_req": "topic-character-animation",
    "p1230_happy": "topic-music-video", "p1223_happy": "topic-music-video", "p1222_happy": "topic-music-video", "p1224_anim": "topic-music-video",
}


def work_cards(skip=""):
    return cards([(f"/news/{w['slug']}/", w["img"], w["name"], "작업 의뢰") for w in WORKS if w["slug"] != skip]).replace('class="grid"', 'class="grid wk"')


def page_images(url):
    """페이지 본문에 실제로 나오는 그림을 사이트맵에 넣어 이미지 검색에 걸리게 합니다."""
    f = ROOT / url[len(BASE):].lstrip("/") / "index.html"
    if not f.exists():
        return ""
    main = f.read_text(encoding="utf-8").split("<h1", 1)[-1].split("함께 보면", 1)[0]
    seen = []
    for m in re.findall(r'<img[^>]+src="([^"]+)"', main):
        u = abs_url(html.unescape(m)) if not m.startswith("data:") else ""
        if u.startswith(BASE) and u not in seen and (ROOT / u[len(BASE) + 1:]).exists():
            seen.append(u)
    return "".join(f"    <image:image><image:loc>{esc(u)}</image:loc></image:image>\n" for u in seen[:20])


def write_rss(posts):
    """네이버 서치어드바이저와 구독기에서 읽는 새 글 목록(news/rss.xml)입니다."""
    kst = timezone(timedelta(hours=9))
    out = []
    for p in posts[:50]:
        u = f"{BASE}/news/{p['id']}/"
        d = datetime.strptime(p["date"], "%Y.%m.%d").replace(hour=9, tzinfo=kst) if p["date"] else datetime.now(kst)
        img = f'<img src="{abs_url(p["img"])}"><br>' if p["img"] else ""
        text = img + esc(p["body"]).replace("\n", "<br>")
        out.append(f"<item><title>{esc(p['title'])}</title><link>{u}</link><guid>{u}</guid>"
                   f"<category>{esc(p['category'])}</category><pubDate>{format_datetime(d)}</pubDate>"
                   f"<description>{esc(text)}</description></item>\n")
    (ROOT / "news" / "rss.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel>'
        f"<title>{SITE}</title><link>{BASE}/</link>"
        "<description>캐릭터, 애니메이션, 스티커, 무료 배경화면 새소식</description><language>ko</language>\n"
        + "".join(out) + "</channel></rss>\n", encoding="utf-8")


def main():
    for d in ("wallpaper", "characters", "news", "en"):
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
        desc = (f"피어나는기쁨 스튜디오 {mon} 배경화면 '{w['title']}'입니다. "
                "아이폰용(1320×2868)과 갤럭시용(1440×3120)을 무료로 받을 수 있어요.")
        versions = ""
        for f in w["files"]:
            wid = f[4:-4]
            last = wid[-1]
            ver = "ver. " + (last.upper() if last.isalpha() else "A")
            versions += (f'<figure><img src="/{big(f)}" alt="{esc(w["title"])} {ver}" loading="lazy">'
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
<h2>다른 배경화면</h2>{cards(others, "wp2")}"""
        wt = w["title"] if "배경화면" in w["title"] else w["title"] + " 배경화면"
        urls.append((page(f"wallpaper/{w['slug']}/", wt, desc, body,
                          w["image"], "ImageObject", st=wt + " 무료, 아이폰·갤럭시"), "", "0.8"))

    # 캐릭터 개별 페이지
    char_items = [(f"/characters/{c['slug']}/", c["image"], c["name"], c["sub"]) for c in CHARACTERS]
    for c in CHARACTERS:
        hub = HUB[c["slug"]]
        desc = " ".join(hub["text"])
        btns = "".join(f'<a class="btn" href="{esc(u)}" target="_blank" rel="noopener">{esc(t)}</a>'
                       for t, u in c["links"])
        related = [p for p in posts if any(
            k in p["title"] + p["category"] + " ".join(p["keywords"]) for k in c["keywords"])][:16]
        rel = ""
        if related:
            rel = f"<h2>{esc(c['name'])} 글 모아 보기</h2>" + cards(
                [(f"/news/{p['id']}/", p["img"], p["title"], p["date"]) for p in related])
        wps = [i for i, w in zip(wp_items, WALLPAPERS) if w["character"] == c["slug"]]
        wp_html = ("<h2>배경화면</h2>" + cards(wps)) if wps else ""
        others = [i for i in char_items if i[0] != f"/characters/{c['slug']}/"]
        hero = f'<img class="hero" src="/{c["image"]}" alt="{esc(hub["h1"])}">' if c["image"] else ""
        paras = "".join(f'<p class="body">{esc(d)}</p>' for d in hub["text"])
        if hub.get("raw"):
            hero, paras = "", render_body(hub["raw"], hub["h1"])
        faq = "<h2>자주 묻는 질문</h2>" + "".join(
            f'<p class="body"><b>{esc(q)}</b><br>{esc(a)}</p>' for q, a in hub["faq"])
        body = f"""<p class="crumb"><a href="/">홈</a> › <a href="/characters/">캐릭터</a> › {esc(c['name'])}</p>
<p class="label">Character · {esc(c['sub'])}</p>
<h1>{esc(hub['h1'])}</h1>
{hero}{paras}
<div class="btns">{btns}<a class="btn sub" href="/characters/">다른 캐릭터 보기</a></div>
{faq}{rel}{wp_html}
<h2>섬 친구들</h2>{cards(others)}"""
        urls.append((page(f"characters/{c['slug']}/", c["name"], desc, body,
                          hub.get("og") or c["image"], "CreativeWork", st=hub["st"],
                          crumbs=[("홈", "/"), ("캐릭터", "/characters/"), (c["name"], f"/characters/{c['slug']}/")]),
                     "", "0.9"))

    # 새소식 개별 페이지
    news_items = [(f"/news/{p['id']}/", p["img"], p["title"], p["date"]) for p in posts]
    for p in posts:
        date = p["date"].replace(".", "-")
        text = p["body"].strip()
        lead = LEADS.get(p["id"], "")
        desc = (lead.replace("\n", " ") + " " + excerpt(p["raw"], 70)).strip() if lead else excerpt(p["raw"], 150) or p["title"]
        cta = ""
        if p["url"]:
            cta = (f'<a class="btn" href="{esc(abs_url(p["url"]))}">'
                   f"{esc(p['urlLabel'] or '자세히 보기')}</a>")
        content = render_body(with_keyword(p["id"], p["raw"]), p["title"])
        if lead:
            content = f'<p class="body"><strong>{esc(lead)}</strong></p>' + content
        tail = p["id"].split("_", 1)[-1]
        hub_btn = next((f'<a class="btn sub" href="{u}">{t}</a>' for k, u, t in HUBLINK
                        if p["id"].startswith("health_") and k == "health" or tail.startswith(k) or p["id"].endswith(k)), "")
        if p["id"] in WORK_OF:
            w = next(x for x in WORKS if x["slug"] == WORK_OF[p["id"]])
            hub_btn = f'<a class="btn sub" href="/news/{w["slug"]}/">{esc(w["name"])} 과정 보기</a>'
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
<div class="btns">{cta}{hub_btn}{list_btn if not is_h else ""}</div>
<h2>{"다른 건강상식" if is_h else "다른 새소식"}</h2>{cards(others)}"""
        urls.append((page(f"news/{p['id']}/", p["title"], desc, body,
                          p["img"], "Article", date, p["st"],
                          [("홈", "/"), ("피니의 건강상식", "/health/") if is_h else ("새소식", "/news/"),
                           (p["title"], f"/news/{p['id']}/")]), date, "0.7"))

    # 주제별 키워드 페이지
    for t in TOPICS:
        its = [q for q in posts if t["k"] in q["keywords"]]
        btns = "".join(f'<a class="btn" href="{esc(u)}">{esc(n)}</a>' for n, u in t["links"])
        body = f"""<p class="crumb"><a href="/">홈</a> › <a href="/news/">새소식</a> › {esc(t['name'])}</p>
<h1>{esc(t['name'])}</h1>
<p class="body">{esc(t['text'])}</p>
<div class="btns">{btns}</div>
{("<h2>어떤 작업을 찾으세요?</h2>" + work_cards() + "<h2>작업 이야기</h2>") if t["k"] == "req" else ""}{blog_list(its)}"""
        path = f"news/{t['slug']}/"
        urls.append((page(path, t["name"], t["text"], body, its[0]["img"] if its else "", "CollectionPage",
                          st=t["st"], crumbs=[("홈", "/"), ("새소식", "/news/"), (t["name"], "/" + path)]), "", "0.9"))

    # 작업 의뢰 키워드 페이지
    for w in WORKS:
        path = f"news/{w['slug']}/"
        rel = [q for i in w["rel"] for q in posts if q["id"] == i]
        ask = f'<div class="btns"><a class="btn" href="{w["url"]}">{esc(w["btn"])}</a><a class="btn sub" href="{MAIL}">메일로 문의</a></div>'
        body = f"""<p class="crumb"><a href="/">홈</a> › <a href="/news/topic-character/">작업 의뢰</a> › {esc(w['name'])}</p>
<h1>{esc(w['name'])}</h1>
{render_body(w['body'], w['name'])}
<h2>문의하기</h2>
<p class="body">{esc(w["name"])}, 어디에 쓸 건지\n언제까지 필요한지만 적어 주셔도 돼요.</p>
{ask}
<h2>실제 작업 이야기</h2>{blog_list(rel)}
<h2>다른 작업도 보기</h2>{work_cards(w['slug'])}"""
        urls.append((page(path, w["name"], w["desc"], body, w["img"], "Service", st=w["st"],
                          crumbs=[("홈", "/"), ("작업 의뢰", "/news/topic-character/"), (w["name"], "/" + path)]), "", "0.9"))

    # 목록 페이지
    latest = max((p["date"].replace(".", "-") for p in posts), default="")
    listings = [
        ("wallpaper/", "2027 새해 배경화면 무료",
         "새해 해돋이, 양띠 해, 한복 캐릭터 그림으로 만든 휴대폰 배경화면이에요. 아이폰용과 갤럭시용이 따로 있고 모두 무료예요. 크리스마스 배경화면도 함께 받을 수 있어요.",
         "Wallpaper", "배경화면", wp_items, "2027 새해 배경화면 무료, 아이폰·갤럭시 고화질"),
        ("characters/", "귀여운 캐릭터 소개",
         "거북이, 고양이, 공룡, 흑표범까지 피어나는기쁨에서 만든 캐릭터를 모았어요. 게임, 앱, 애니메이션, 이모티콘에서 만날 수 있어요.",
         "Characters", "캐릭터", char_items, "귀여운 캐릭터 모음, 거북이·고양이·공룡 캐릭터"),
        ("news/", "새소식",
         "귀여운 게임, 녹음 앱, 블로그 스티커, 애니메이션, 겨울코디, 운세까지 피어나는기쁨의 새 글을 모았어요.",
         "News", "새소식", news_items, "새소식, 게임·앱·스티커·애니메이션 이야기"),
        ("happyfit/", "PT 회원관리, 해피핏",
         "트레이너를 위한 PT 회원관리, 해피핏 소식을 모았어요. 회원이 떠나지 않는 관리, 그 노하우를 그대로 담았어요.",
         "Happy_fit", "해피핏", [i for i, q in zip(news_items, posts) if "fit" in q["keywords"]],
         "PT 회원관리 방법, 수업일지·일정·체형평가"),
        ("health/", "피니의 건강상식",
         "해피핏 피니가 한 장씩 정리한 식단·영양·운동 건강상식. 숫자는 식약처·질병관리청·영양소 섭취기준 원문으로 확인했어요.",
         "Health", "피니의 건강상식", [i for i, q in zip(news_items, posts) if "health" in q["keywords"]],
         "건강상식 모음, 식단·영양·운동 쉽게 보기"),
    ]
    wp_faq = "<h2>자주 묻는 질문</h2>" + "".join(
        f'<p class="body"><b>{q}</b><br>{a}</p>' for q, a in [
            ("내 폰에는 어떤 크기를 받아야 하나요?", "아이폰용은 1320×2868, 갤럭시용은 1440×3120 크기예요. 그림마다 버튼이 따로 있어요."),
            ("정말 무료인가요?", "네, 개인 배경화면으로 쓰시는 건 모두 무료예요. 다른 곳에 다시 올리거나 파는 건 안 돼요."),
            ("배경화면은 어떻게 바꾸나요?", "그림을 사진첩에 저장한 다음, 사진을 열고 배경화면으로 지정하면 돼요.")])
    for path, title, desc, label, crumb, items, st in listings:
        body = f"""<p class="crumb"><a href="/">홈</a> › {crumb}</p>
<p class="label">{label}</p>
<h1>{title}</h1>
<p class="body">{esc(desc)}</p>
{(news_tabs() + blog_list(posts)) if path == "news/" else blog_list([q for q in posts if "health" in q["keywords"]]) if path == "health/" else (HF_LINKS + blog_list([q for q in posts if "fit" in q["keywords"]])) if path == "happyfit/" else cards(items, "wp" if path == "wallpaper/" else "")}{wp_faq if path == "wallpaper/" else ""}"""
        urls.append((page(path, title, desc, body, items[0][1] if items else "", st=st), latest, "0.9"))

    urls.append((english(), latest, "0.9"))
    urls.append((BASE + "/privacy/", "", "0.3"))  # 직접 만든 페이지 (privacy/index.html)
    urls += english_posts(latest)
    # sitemap.xml
    urls[0] = (BASE + "/", latest, "1.0")
    entries = "".join(
        f"  <url>\n    <loc>{u}</loc>\n"
        + f"    <lastmod>{max(d, REVISED)}</lastmod>\n"
        + f"    <changefreq>weekly</changefreq>\n    <priority>{pr}</priority>\n"
        + page_images(u) + "  </url>\n"
        for u, d, pr in urls)
    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"'
        ' xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n'
        + entries + "</urlset>\n", encoding="utf-8")
    write_rss(posts)
    print(f"생성 완료: 페이지 {len(urls) - 1}개, sitemap URL {len(urls)}개")


if __name__ == "__main__":
    main()
