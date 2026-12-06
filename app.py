"""같은 운동복 시장에서, 6개 웰니스 브랜드는 어떻게 다른가?

한국 웰니스·애슬레저 브랜드 6개(본투윈, 젝시믹스, 안다르, 뮬라웨어, HDEX, 압도)를
네이버 검색 데이터, 무신사 상품 가격, 공시·기사 매출, 뉴스 이벤트, 국민생활체육조사로 비교하는
Streamlit 대시보드. 데이터 정리는 prep.py, 화면은 이 파일.
"""
import base64
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

ROOT = Path(__file__).parent
DATA = ROOT / "data" / "processed"
LOGOS = ROOT / "assets" / "logos" / "dark"
PRODUCTS = ROOT / "assets" / "products"

st.set_page_config(page_title="대한민국 웰니스 브랜드 6 심층 비교", page_icon="📊", layout="wide")

# ── 디자인 토큰 ─────────────────────────────────────────
# 신뢰감: 네이비(주색) + 쿨 그레이(배경·선) + 흰 카드. 강조색은 네이비 하나만 쓰고,
# 브랜드 색은 데이터에만 쓴다. 브랜드 6색은 흰 배경 기준 색약 구분 검사를 통과한 조합.
BRANDS = ["본투윈", "젝시믹스", "안다르", "뮬라웨어", "HDEX", "압도"]
COLOR = {"본투윈": "#1f6fd6", "젝시믹스": "#e0703a", "안다르": "#2a9d7f",
         "뮬라웨어": "#c99a2e", "HDEX": "#c75b86", "압도": "#4f8f3a"}
SLUG = {"본투윈": "borntowin", "젝시믹스": "xexymix", "안다르": "andar",
        "뮬라웨어": "mulawear", "HDEX": "hdex", "압도": "abdo"}
NAVY = "#000000"
PRIMARY = "#000000"
BG = "#ffffff"
SURFACE = "#ffffff"
TEXT = "#000000"
MUTED = "#757575"
LINE = "#e5e5e5"
GRID = "#f0f0f0"
AXIS = "#bdbdbd"
NEUTRAL = "#9e9e9e"
C_NOW = "#000000"
C_WHY = "#0078ff"
C_NEXT = "#ff6a00"
C_UP = "#0078ff"
C_DOWN = "#f31110"
RAISED = "#f5f5f5"
AMBER = "#b7791f"
EVID = {"데이터": ("#f1f1f1", "#000000"), "보도": ("#f1f1f1", "#555555"), "가설": ("#fff3e8", "#c25100")}
FONT = "Pretendard, -apple-system, 'Apple SD Gothic Neo', sans-serif"
DIVERGING = [[0, "#e5534b"], [0.5, "#f7f7f7"], [1, "#0078ff"]]
STRENGTH = {"강함": ("#000000", "#ffffff"), "보통": ("#e5e5e5", "#000000"), "약함": ("#ffffff", "#757575")}

BRAND_INFO = {
    "본투윈": ("2021", "스포티 캐주얼 · 짐웨어"),
    "젝시믹스": ("2015", "애슬레저 · 브랜드엑스코퍼레이션"),
    "안다르": ("2015", "애슬레저 · 에코마케팅 계열"),
    "뮬라웨어": ("2013", "애슬레저 · 2025년 회생 신청"),
    "HDEX": ("—", "짐웨어 · 디에프코퍼레이션"),
    "압도": ("—", "짐웨어"),
}
EVENT_SYMBOL = {"창업/출시": "star", "상품라인": "circle", "콜라보": "diamond",
                "모델·마케팅": "triangle-up", "매장·채널": "square", "해외진출": "hexagon",
                "투자·인수·상장": "cross", "실적": "circle-open", "위기": "x"}

st.markdown(
    f"""
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/static/pretendard.min.css">
<style>
html, body, [class*="css"], .stMarkdown, button, input, textarea {{ font-family: {FONT} !important; }}
.stApp, .stApp p, .stApp div, .stApp span, .stApp li, .stApp dd, .stApp td, .stApp th, .stApp label {{ word-break: keep-all; overflow-wrap: break-word; }}
.stApp p, .stApp li, .stApp dd, .t, .body, .desc, .ev, .q, .sum, .why, .lead, .insight, .head, [data-testid="stCaptionContainer"] {{ text-wrap: pretty; }}
.stApp h1, .stApp h3, .stApp h4, .stApp h5, .find .head {{ text-wrap: balance; }}
.use .q b, .chip, .st-chip, .ev-chip, .tag {{ white-space: nowrap; }}
.block-container {{ padding-top: 3.2rem; max-width: 1280px; }}
h3 {{ letter-spacing: -.01em; color: {NAVY}; }}
.topbar {{ border-bottom: 1px solid {LINE}; padding-bottom: 18px; margin-bottom: 4px; }}
.eyebrow {{ color: {PRIMARY}; font-weight: 700; letter-spacing: .14em; font-size: .74rem; }}
.hero h1 {{ font-size: 2.3rem; font-weight: 800; line-height: 1.22; margin: .35rem 0 .5rem; letter-spacing: -.02em; color: {NAVY}; }}
.hero p {{ color: {MUTED}; margin: 0; }}
.meta-row {{ display: flex; flex-wrap: wrap; gap: 8px; margin-top: 14px; }}
.chip {{ font-size: .76rem; padding: 4px 10px; border-radius: 6px; background: {SURFACE}; border: 1px solid {LINE}; color: {MUTED}; }}
.chip b {{ color: {TEXT}; font-weight: 600; }}
.cards {{ display: grid; grid-template-columns: repeat(6, minmax(0, 1fr)); gap: 12px; margin: 1.2rem 0 .4rem; }}
@media (max-width: 1000px) {{ .cards {{ grid-template-columns: repeat(3, minmax(0, 1fr)); }} .finds, .uses {{ grid-template-columns: 1fr 1fr !important; }} }}
@media (max-width: 600px) {{ .cards, .finds, .uses {{ grid-template-columns: 1fr !important; }} .hero h1 {{ font-size: 1.6rem; }} }}
.card {{ background: {SURFACE}; border: 1px solid {LINE}; border-radius: 10px; padding: 14px; position: relative; }}
.card::before {{ content: ""; position: absolute; left: 14px; right: 14px; top: 0; height: 3px; background: var(--c); border-radius: 0 0 3px 3px; }}
.card .logo {{ height: 44px; display: flex; align-items: center; margin: 4px 0 10px; }}
.card .logo img {{ max-height: 36px; max-width: 78%; object-fit: contain; }}
.badge {{ width: 36px; height: 36px; border-radius: 8px; background: var(--c); color: #fff; font-weight: 800;
          display: flex; align-items: center; justify-content: center; }}
.card .name {{ font-weight: 700; font-size: 1rem; color: {TEXT}; }}
.card .meta {{ color: {MUTED}; font-size: .76rem; margin-top: 2px; }}
.card .tag {{ display: inline-block; margin-top: 8px; font-size: .72rem; padding: 2px 8px; border-radius: 4px;
              background: #eaf0fb; color: {PRIMARY}; font-weight: 600; }}
.card .desc {{ color: {MUTED}; font-size: .8rem; margin-top: 8px; line-height: 1.45; }}
.section-label {{ color: {MUTED}; font-size: .78rem; font-weight: 700; letter-spacing: .08em; margin: 1.2rem 0 .5rem; }}
.uses {{ display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 12px; }}
.use {{ background: {SURFACE}; border: 1px solid {LINE}; border-radius: 10px; padding: 14px 16px; }}
.use .who {{ font-weight: 700; color: {NAVY}; font-size: .92rem; }}
.use .q {{ color: {MUTED}; font-size: .83rem; margin-top: 4px; line-height: 1.5; }}
.finds {{ display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 12px; margin: .2rem 0 1rem; }}
.find {{ background: {SURFACE}; border: 1px solid {LINE}; border-radius: 10px; padding: 16px 18px; }}
.find .no {{ color: {MUTED}; font-weight: 700; font-size: .72rem; letter-spacing: .1em; }}
.find .big {{ font-size: 1.65rem; font-weight: 800; margin: 6px 0 2px; color: {NAVY}; letter-spacing: -.01em; }}
.find .head {{ font-weight: 700; margin-bottom: 6px; line-height: 1.35; color: {TEXT}; }}
.find .body {{ color: {MUTED}; font-size: .84rem; line-height: 1.55; }}
.kpi {{ background: {SURFACE}; border: 1px solid {LINE}; border-radius: 10px; padding: 16px 18px; height: 100%; }}
.kpi .label {{ color: {MUTED}; font-size: .8rem; }}
.kpi .value {{ font-size: 1.7rem; font-weight: 800; margin-top: 4px; color: {NAVY}; }}
.kpi .sub {{ color: {MUTED}; font-size: .8rem; margin-top: 2px; }}
.insight {{ background: #eaf0fb; border-left: 3px solid {PRIMARY}; padding: 10px 14px; margin: .4rem 0 1rem; color: {TEXT};
            line-height: 1.6; border-radius: 0 6px 6px 0; }}
.verdict {{ background: {SURFACE}; border: 1px solid {LINE}; border-top: 3px solid {PRIMARY}; border-radius: 10px; padding: 18px 20px; }}
.verdict h4 {{ margin: 0 0 4px; color: {NAVY}; }}
.verdict .lead {{ color: {MUTED}; font-size: .82rem; margin-bottom: 10px; }}
.vi {{ padding: 9px 0; border-top: 1px solid {GRID}; font-size: .88rem; line-height: 1.5; color: {TEXT}; }}
.vi .ev {{ color: {MUTED}; font-size: .78rem; }}
.st-chip {{ display: inline-block; font-size: .68rem; font-weight: 700; padding: 1px 7px; border-radius: 4px; margin-left: 6px; vertical-align: 1px; }}
.profile-logo img {{ max-height: 60px; max-width: 220px; }}
.tl {{ border-left: 2px solid {LINE}; margin-left: 6px; padding-left: 16px; }}
.tl .it {{ margin-bottom: 12px; position: relative; color: {TEXT}; }}
.tl .it::before {{ content: ""; position: absolute; left: -22px; top: 6px; width: 10px; height: 10px; border-radius: 50%; background: var(--c); box-shadow: 0 0 0 2px {BG}; }}
.tl .d {{ color: {MUTED}; font-size: .78rem; }}
.tl .t {{ font-size: .7rem; padding: 1px 7px; border-radius: 4px; background: #eaf0fb; color: {PRIMARY}; margin-left: 6px; }}
.stTabs [data-baseweb="tab-list"] {{ gap: 6px; border-bottom: 1px solid {LINE}; }}
.stTabs [data-baseweb="tab"] {{ font-weight: 600; }}
.arch {{ background: {SURFACE}; border: 1px solid {LINE}; border-radius: 10px; padding: 16px 18px; height: 100%; }}
.arch h5 {{ margin: 0; color: {NAVY}; font-size: 1.02rem; }}
.arch .sum {{ color: {MUTED}; font-size: .82rem; margin: 4px 0 6px; line-height: 1.5; }}
.story {{ border-top: 1px solid {GRID}; padding-top: 14px; margin-top: 14px; }}
.story .lg img {{ max-height: 26px; max-width: 120px; }}
.story .hero {{ font-weight: 800; color: {TEXT}; font-size: 1rem; margin-top: 8px; line-height: 1.35; }}
.story .proof {{ font-size: .74rem; color: {PRIMARY}; background: #eaf0fb; display: inline-block; padding: 1px 7px; border-radius: 4px; margin-top: 4px; }}
.story dl {{ margin: 8px 0 0; font-size: .82rem; line-height: 1.5; }}
.story dt {{ color: {MUTED}; font-size: .72rem; font-weight: 700; letter-spacing: .04em; margin-top: 6px; }}
.story dd {{ margin: 0; color: {TEXT}; }}
.story .src {{ font-size: .72rem; }}
.story .src a {{ color: {MUTED}; }}
.ev-chip {{ display: inline-block; font-size: .68rem; font-weight: 700; padding: 1px 7px; border-radius: 4px; letter-spacing: .02em; margin-right: 6px; }}
.thesis {{ background: #173566; color: #fff; border: 1px solid {LINE}; border-radius: 10px; padding: 18px 22px; margin: .4rem 0 1rem; }}
.thesis .k {{ font-size: .72rem; letter-spacing: .12em; font-weight: 700; color: #b9c9e3; }}
.thesis .t {{ font-size: 1.12rem; line-height: 1.6; margin-top: 4px; }}
.thesis b {{ color: #fff; border-bottom: 2px solid #6aabf1; }}
.phase {{ display: flex; align-items: baseline; gap: 8px; margin: 0 0 8px; }}
.phase .pk {{ font-weight: 800; color: {NAVY}; font-size: 1.05rem; }}
.phase .pq {{ color: {MUTED}; font-size: .84rem; }}
.find + .find {{ margin-top: 10px; }}
.trend {{ background: {SURFACE}; border: 1px solid {LINE}; border-radius: 10px; padding: 16px; height: 100%; }}
.trend h5 {{ margin: 8px 0 2px; color: {NAVY}; font-size: 1rem; }}
.trend .what {{ color: {MUTED}; font-size: .78rem; }}
.trend .why {{ color: {TEXT}; font-size: .84rem; line-height: 1.55; margin-top: 8px; }}
.trend dl, .story dl {{ margin: 8px 0 0; font-size: .82rem; line-height: 1.5; }}
.trend dt {{ color: {MUTED}; font-size: .72rem; font-weight: 700; margin-top: 6px; }}
.trend dd {{ margin: 0; color: {TEXT}; }}
.pimg {{ background: #f1f3f6; border-radius: 8px; margin-top: 10px; aspect-ratio: 4 / 3; display: flex; align-items: center; justify-content: center; overflow: hidden; }}
.pimg img {{ height: 100%; width: 100%; object-fit: contain; }}
.pimg-lg {{ background: #f1f3f6; border-radius: 10px; aspect-ratio: 1 / 1; display: flex; align-items: center; justify-content: center; overflow: hidden; border: 1px solid {LINE}; }}
.pimg-lg img {{ width: 100%; height: 100%; object-fit: contain; }}
/* ── pro layer ── */
[data-testid="stHeader"] {{ background: transparent !important; }}
.stApp {{ background:
   radial-gradient(1200px 500px at 85% -10%, rgba(37,99,235,.07), transparent 60%),
   radial-gradient(900px 420px at -5% 5%, rgba(8,145,178,.06), transparent 60%),
   {BG} !important; }}
.hero.topbar {{ border-bottom: 1px solid rgba(15,23,42,.08); }}
.eyebrow {{ color: {C_NEXT} !important; display: flex; align-items: center; gap: 8px; }}
.pulse {{ width: 7px; height: 7px; border-radius: 50%; background: {C_UP}; box-shadow: 0 0 0 4px rgba(52,211,153,.18); display: inline-block; }}
.hero h1 .grad {{ background: linear-gradient(90deg, {C_NOW}, {C_WHY} 55%, {C_NEXT}); -webkit-background-clip: text; background-clip: text; color: transparent; }}
.chip {{ background: #ffffff !important; border-color: rgba(15,23,42,.09) !important; }}
.card {{ background: linear-gradient(180deg, color-mix(in srgb, var(--c) 6%, {SURFACE}), {SURFACE} 55%) !important; border-color: rgba(15,23,42,.08) !important;
         box-shadow: 0 1px 0 rgba(255,255,255,.6) inset, 0 8px 24px rgba(15,23,42,.06); }}
.card .tag {{ background: color-mix(in srgb, var(--c) 22%, transparent) !important; color: color-mix(in srgb, var(--c) 75%, black) !important; }}
.thesis {{ background: linear-gradient(120deg, #0f172a 0%, #13294b 55%, #1e3a8a 100%) !important; border: 1px solid rgba(15,23,42,.09) !important; position: relative; overflow: hidden; }}
.thesis::after {{ content: ""; position: absolute; left: 0; top: 0; bottom: 0; width: 4px; background: linear-gradient({C_NOW}, {C_WHY}, {C_NEXT}); }}
.thesis .k {{ color: {C_NEXT} !important; }}
.thesis b {{ border-bottom-color: {C_NEXT} !important; }}
.phasebox .phase {{ padding-bottom: 8px; border-bottom: 2px solid var(--pc); margin-bottom: 12px; }}
.phasebox .dot {{ width: 9px; height: 9px; border-radius: 50%; background: var(--pc); display: inline-block; align-self: center; }}
.phasebox .pk {{ color: var(--pc) !important; }}
.phasebox .find {{ border-left: 3px solid var(--pc); background: linear-gradient(90deg, color-mix(in srgb, var(--pc) 8%, {SURFACE}), {SURFACE} 60%) !important; }}
.phasebox .find .big {{ color: var(--pc) !important; font-size: 1.9rem !important; }}
.find, .verdict, .use, .kpi, .trend, .arch {{ border-color: rgba(15,23,42,.08) !important; box-shadow: 0 8px 24px rgba(15,23,42,.05); }}
.verdict {{ background: linear-gradient(180deg, {RAISED}, {SURFACE}) !important; border-top: 3px solid {C_NEXT} !important; }}
.verdict h4 {{ color: {NAVY} !important; }}
.vi b {{ color: {NAVY}; }}
.use .who {{ color: {C_NOW} !important; }}
.stTabs [aria-selected="true"] {{ color: {C_NEXT} !important; }}
.stTabs [data-baseweb="tab-highlight"] {{ background: {C_NEXT} !important; }}
.foot {{ color: {MUTED}; font-size: .76rem; border-top: 1px solid {LINE}; margin-top: 2rem; padding-top: 12px; }}
/* ── musinsa layer ── */
.stApp {{ background: #ffffff !important; overflow-x: hidden; }}
[data-testid="stHeader"] {{ background: #000 !important; }}
[data-testid="stHeader"] * {{ color: #fff !important; }}
.block-container {{ padding-top: calc(3.75rem - 16px) !important; }}
.mbar {{ background: #000; color: #fff; margin: 0 calc(50% - 50vw); padding: 14px calc(50vw - 50% + 0px); display: flex; align-items: center; gap: 22px;
        font-weight: 800; font-size: 1.05rem; letter-spacing: .01em; }}
.mbar span {{ color: #fff; }}
.mbar .ham {{ font-weight: 400; font-size: 1.2rem; }}
.mbar .sep {{ width: 1px; height: 18px; background: #666; margin: 0 -6px; }}
.mbar .right {{ margin-left: auto; font-size: .82rem; font-weight: 500; color: #9e9e9e !important; }}
@media (max-width: 500px) {{ .mbar .right {{ display: none; }} }}
.hero.topbar {{ border-bottom: 0 !important; padding-top: 22px; }}
.hero h1 {{ font-weight: 800 !important; color: #000 !important; }}
.chip {{ background: transparent !important; border: 0 !important; padding: 0 !important; color: #9e9e9e !important; font-size: .86rem !important; border-radius: 0 !important; margin-right: 10px; }}
.chip b {{ color: #555 !important; font-weight: 600 !important; }}
.cards {{ gap: 0 !important; border-top: 1px solid #e5e5e5; }}
.card {{ background: #fff !important; border: 0 !important; border-right: 1px solid #f0f0f0 !important; border-radius: 0 !important; box-shadow: none !important; padding: 0 0 16px !important; }}
.card:last-child {{ border-right: 0 !important; }}
.card::before {{ display: none; }}
.card .logo {{ background: #f4f4f4; height: 96px !important; margin: 0 0 12px !important; justify-content: center; }}
.card .name, .card .meta, .card .tag, .card .desc {{ margin-left: 14px; margin-right: 14px; }}
.card .name {{ font-size: .95rem !important; font-weight: 800 !important; }}
.card .tag {{ background: transparent !important; padding: 0 !important; color: var(--c) !important; font-weight: 700; }}
.card .tag::before {{ content: "●"; margin-right: 4px; font-size: .6rem; vertical-align: 2px; }}
.card .desc {{ color: #000 !important; }}
.stTabs [data-baseweb="tab-list"] {{ gap: 22px !important; border-bottom: 1px solid #e5e5e5 !important; }}
.stTabs [data-baseweb="tab"] {{ color: #757575 !important; font-weight: 500 !important; font-size: 1.02rem; }}
.stTabs [aria-selected="true"] {{ color: #000 !important; font-weight: 800 !important; }}
.stTabs [data-baseweb="tab-highlight"] {{ background: #000 !important; height: 2px !important; }}
.thesis {{ background: #000 !important; border: 0 !important; border-radius: 0 !important; }}
.thesis::after {{ display: none; }}
.thesis .k {{ color: #9e9e9e !important; }}
.thesis b {{ border-bottom: 0 !important; color: #fff; background: linear-gradient(transparent 62%, rgba(0,120,255,.55) 62%); }}
.phasebox .phase {{ background: #f1f1f1; padding: 12px 14px !important; border-bottom: 0 !important; margin-bottom: 0 !important; }}
.phasebox .pk {{ color: #000 !important; }}
.phasebox .dot {{ background: var(--pc) !important; }}
.phasebox .find {{ background: #fff !important; border: 0 !important; border-bottom: 1px solid #e5e5e5 !important; border-radius: 0 !important; box-shadow: none !important; margin-top: 0 !important; }}
.phasebox .find .big {{ color: #000 !important; }}
.phasebox .find .big::after {{ content: ""; display: block; width: 18px; height: 2px; background: var(--pc); margin-top: 6px; }}
.find, .verdict, .use, .kpi, .trend, .arch {{ border-radius: 0 !important; box-shadow: none !important; border-color: #e5e5e5 !important; }}
.verdict {{ background: #fff !important; border: 0 !important; border-top: 2px solid #000 !important; padding: 14px 0 !important; }}
.vi {{ border-top-color: #f0f0f0 !important; }}
.st-chip {{ border-radius: 2px !important; border: 1px solid #000; }}
.ev-chip {{ border-radius: 2px !important; }}
.section-label {{ color: #000 !important; font-size: .95rem !important; letter-spacing: 0 !important; background: #f1f1f1; padding: 10px 14px; }}
.uses {{ gap: 0 !important; }}
.use {{ border: 0 !important; border-right: 1px solid #f0f0f0 !important; }}
.use .who {{ color: #000 !important; font-weight: 800 !important; }}
.insight, .story .proof, .tl .t {{ background: #f1f1f1 !important; color: #000 !important; border-radius: 0 !important; }}
.insight {{ border-left-color: #000 !important; }}
.pimg, .pimg-lg {{ border-radius: 0 !important; }}
.pulse {{ display: none; }}
.tabq {{ display: flex; flex-wrap: wrap; align-items: baseline; gap: 4px 10px; border-top: 2px solid #000; border-bottom: 1px solid #e5e5e5; padding: 10px 0; margin: .2rem 0 1rem; font-size: .95rem; color: #000; }}
.tabq span {{ font-size: .72rem; font-weight: 700; color: #fff; background: #000; padding: 2px 6px; white-space: nowrap; }}
.tabq b {{ margin-right: 8px; }}
@media (max-width: 600px) {{ .cards {{ grid-template-columns: 1fr 1fr !important; }} .card .logo {{ height: 72px !important; }} .card {{ border-bottom: 1px solid #f0f0f0 !important; }} }}
.arch {{ padding: 0 !important; }}
.arch h5 {{ background: #000; color: #fff !important; padding: 11px 16px; font-size: .98rem !important; }}
.arch .sum {{ padding: 10px 16px 0; }}
.arch .story {{ margin-left: 16px; margin-right: 16px; }}
.arch > *:last-child {{ margin-bottom: 16px; }}
.kpi {{ border-width: 0 0 0 0 !important; background: #f5f5f5 !important; }}
.pimg-lg {{ border: 0 !important; }}
.vs {{ border-top: 2px solid #000; margin-top: .4rem; }}
.vs-head, .vs-row {{ display: grid; grid-template-columns: 1fr 190px 1fr; align-items: center; gap: 14px; padding: 10px 0; border-bottom: 1px solid #eee; }}
.vs-n {{ text-align: center; color: #777; font-size: .85rem; font-weight: 700; }}
.vs-l, .vs-r {{ display: flex; align-items: center; gap: 10px; }}
.vs-l {{ justify-content: flex-end; }}
.vs-v {{ font-weight: 800; color: #000; font-size: .98rem; white-space: nowrap; min-width: 64px; }}
.vs-l .vs-v {{ text-align: right; }}
.vs-bar {{ flex: 1; background: #f1f1f1; height: 8px; display: flex; }}
.vs-bar.l {{ justify-content: flex-end; }}
.vs-bar i {{ display: block; height: 8px; }}
@media (max-width: 700px) {{ .vs-head, .vs-row {{ grid-template-columns: 1fr 1fr; }} .vs-n {{ grid-column: 1 / -1; order: -1; text-align: left; }} }}
</style>
""",
    unsafe_allow_html=True,
)


@st.cache_data
def load():
    names = ["monthly_index", "segment_share", "positioning", "kdh_weekly", "events", "revenue",
             "sports", "sports_participation", "products", "seasonality", "event_effects",
             "baseline", "sos", "validation", "brand_story", "brand_moves", "musinsa_catalog"]
    return {n: pd.read_csv(DATA / f"{n}.csv") for n in names if (DATA / f"{n}.csv").exists()}


d = load()


def style(fig, height=420, ytitle=None, xtitle=None, hover="x unified"):
    fig.update_layout(
        height=height, font=dict(family=FONT, color=TEXT, size=13),
        margin=dict(l=8, r=8, t=24, b=8), hovermode=hover,
        hoverlabel=dict(bgcolor=SURFACE, bordercolor=LINE, font=dict(family=FONT, color=TEXT)),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0, font=dict(color=MUTED)),
        plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
    )
    fig.update_xaxes(showgrid=False, linecolor=AXIS, tickfont=dict(color=MUTED), title=xtitle,
                     title_font=dict(color=MUTED))
    fig.update_yaxes(gridcolor=GRID, zeroline=False, tickfont=dict(color=MUTED), title=ytitle,
                     title_font=dict(color=MUTED))
    return fig


def chart(fig):
    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})


def rgba(hex_color, a):
    return "rgba({},{},{},{})".format(*(int(hex_color[i:i + 2], 16) for i in (1, 3, 5)), a)


@st.cache_data
def logo_b64(slug):
    f = LOGOS / f"{slug}.png"
    return base64.b64encode(f.read_bytes()).decode() if f.exists() else None


def logo_html(brand):
    b64 = logo_b64(SLUG[brand])
    if b64:
        return f'<img src="data:image/png;base64,{b64}" alt="{brand} 로고">'
    return f'<div class="badge">{brand[0]}</div>'


@st.cache_data
def product_b64(slug):
    f = PRODUCTS / f"{slug}.jpg"
    return base64.b64encode(f.read_bytes()).decode() if f.exists() else None


def product_html(brand, cls="pimg"):
    b64 = product_b64(SLUG[brand])
    return f'<div class="{cls}"><img src="data:image/jpeg;base64,{b64}" alt="{brand} 대표 라인 이미지"></div>' if b64 else ""


def kpi(col, label, value, sub=""):
    col.markdown(f'<div class="kpi"><div class="label">{label}</div><div class="value">{value}</div>'
                 f'<div class="sub">{sub}</div></div>', unsafe_allow_html=True)


def evid(kind):
    bg, fg = EVID[kind]
    return f'<span class="ev-chip" style="background:{bg};color:{fg}">{kind}</span>'


def strength(level):
    bg, fg = STRENGTH[level]
    return f'<span class="st-chip" style="background:{bg};color:{fg}">근거 {level}</span>'


# ── 공통 계산 ───────────────────────────────────────────
share = d["segment_share"]
seg = share.pivot(index="brand", columns="segment", values="share")
pos = d["positioning"].set_index("brand")
mon = d["monthly_index"]
pr = d.get("products")
psum = (pr.groupby("brand").agg(sale=("sale_price", "median"), disc=("discount_pct", "median"), n=("product", "size"))
        if pr is not None else pd.DataFrame())
rev = d["revenue"]
eff = d.get("event_effects")
val = d.get("validation")
sea = d.get("seasonality")
sp = d.get("sports")


def yoy(b):
    s = mon[mon.brand == b].set_index("month")["index"]
    last, prev = s.loc["2025-11":"2026-10"].mean(), s.loc["2024-11":"2025-10"].mean()
    return (last / prev - 1) * 100 if prev else float("nan")


def tilt_label(b):
    p = pos.loc[b]
    sex = "남성" if p.male_tilt > 0.5 else ("여성" if p.male_tilt < -0.5 else "남녀")
    age = "20대" if p.young_tilt > 0.3 else ("30대" if p.young_tilt < -0.3 else "20·30대")
    return f"{sex} · {age}"


r_all = val["revenue_억원"].corr(val["search"]) if val is not None else float("nan")


# ── 비교용 지표 (모두 한 시점·한 기간 기준) ─────────────────────
sos = d["sos"].set_index("month")
SOS_FROM, SOS_TO = "2025-11", "2026-10"
sos12 = sos.loc[SOS_FROM:SOS_TO].mean()
cat = d["musinsa_catalog"].set_index("brand") if d.get("musinsa_catalog") is not None else pd.DataFrame()
rev_last = rev.sort_values("year").groupby("brand").tail(1).set_index("brand")


def na(v):
    return v is None or (isinstance(v, float) and pd.isna(v))


def metric_rows(b):
    """한 브랜드의 비교 지표. (이름, 값, 표시 문자열, 단위 설명)"""
    rows = [
        ("여성 검색 점유율", seg.loc[b, "여성"], f"{seg.loc[b, '여성']:.1f}%"),
        ("남성 검색 점유율", seg.loc[b, "남성"], f"{seg.loc[b, '남성']:.1f}%"),
        ("19–29세 검색 점유율", seg.loc[b, "19-29"], f"{seg.loc[b, '19-29']:.1f}%"),
        ("30–39세 검색 점유율", seg.loc[b, "30-39"], f"{seg.loc[b, '30-39']:.1f}%"),
        ("전체 검색 점유율 (최근 12개월)", sos12.get(b), f"{sos12.get(b):.1f}%"),
    ]
    if b in psum.index:
        rows += [("무신사 판매가 중앙값", psum.loc[b, "sale"], f"{psum.loc[b, 'sale'] / 10000:.1f}만 원"),
                 ("무신사 할인율 중앙값", psum.loc[b, "disc"], f"{psum.loc[b, 'disc']:.0f}%")]
    else:
        rows += [("무신사 판매가 중앙값", None, "—"), ("무신사 할인율 중앙값", None, "—")]
    if b in cat.index and cat.loc[b, "total"] > 0:
        t = cat.loc[b, "total"]
        rows.append(("무신사 검색 상품 수", t, f"{t:,.0f}개"))
        rows.append(("러닝 상품 비중", cat.loc[b, "running"] / t * 100, f"{cat.loc[b, 'running'] / t * 100:.0f}%"))
    else:
        rows += [("무신사 검색 상품 수", None, "—"), ("러닝 상품 비중", None, "—")]
    if b in rev_last.index:
        r = rev_last.loc[b]
        rows.append(("매출 (최근 공개 연도)", r["revenue_억원"], f"{r['revenue_억원']:,.0f}억 ({int(r.year)})"))
    else:
        rows.append(("매출 (최근 공개 연도)", None, "비공개"))
    return rows


def tabq(title, desc):
    st.markdown(f'<div class="tabq"><span>비교</span><b>{title}</b>{desc}</div>', unsafe_allow_html=True)


# ── 머리말 ─────────────────────────────────────────────
st.markdown(
    f"""
<div class="mbar"><b>K-WELLNESS BRAND MAP</b><span class="right">6 BRANDS · 비교 대시보드</span></div>
<div class="hero topbar">
  <h1>대한민국 웰니스 브랜드 6 비교</h1>
  <p><b style="color:#000">본투윈 · 젝시믹스 · 안다르 · 뮬라웨어 · HDEX · 압도</b>를 고객, 가격, 규모, 상품 구성의 같은 기준으로 나란히 놓은 대시보드예요.
  결론을 정해 두지 않고, 같은 기준의 숫자를 한 화면에서 비교할 수 있게 만들었어요.</p>
  <div class="meta-row">
    <span class="chip">검색 <b>네이버 데이터랩</b> · 최근 12개월({SOS_FROM}–{SOS_TO})</span>
    <span class="chip">가격 <b>무신사</b> · {len(pr) if pr is not None else 0}개 상품 · 2026.11.25</span>
    <span class="chip">상품 구성 <b>무신사 검색 결과</b> · 2026.12.01</span>
    <span class="chip">매출 <b>공시·증권사 리포트</b> · 최근 공개 연도</span>
  </div>
</div>
""",
    unsafe_allow_html=True,
)

cards = "".join(
    f"""<div class="card" style="--c:{COLOR[b]}">
  <div class="logo">{logo_html(b)}</div>
  <div class="name">{b}</div>
  <div class="meta">설립 {BRAND_INFO[b][0]}</div>
  <div class="tag">검색 비중 {tilt_label(b)}</div>
  <div class="desc">{BRAND_INFO[b][1]}</div>
</div>"""
    for b in BRANDS
)
st.markdown(f'<div class="cards">{cards}</div>', unsafe_allow_html=True)

TABS = ["개요", "브랜드 스토리", "고객 비교", "가격 비교", "규모·상품 구성", "1:1 비교", "브랜드 프로필", "데이터·방법"]
T = dict(zip(TABS, st.tabs(TABS)))

# ── 개요 ───────────────────────────────────────────────
with T["개요"]:
    tabq("6개 브랜드 핵심 지표", "모든 지표를 같은 기간·같은 출처로 맞춘 한 장의 비교표예요.")
    names = [m[0] for m in metric_rows(BRANDS[0])]
    table = pd.DataFrame({b: [m[2] for m in metric_rows(b)] for b in BRANDS}, index=names)
    st.dataframe(table, width="stretch", height=int(36 * (len(names) + 1) + 4))
    st.caption(f"검색 점유율은 네이버 데이터랩에서 6개 브랜드 검색 합을 100%로 놓은 값이에요(성별·연령은 최근 12개월, 전체는 {SOS_FROM}–{SOS_TO} 평균). "
               "가격은 2026.11.25 무신사 브랜드 상품 목록 상위 17–20개, 상품 수는 2026.12.01 무신사 검색 결과 수예요. "
               "'—'는 무신사에 해당 상품이 없는 경우, '비공개'는 매출을 공개하지 않는 비상장 브랜드예요.")
    st.markdown("### 이 대시보드가 비교하는 것")
    st.markdown(
        """
| 탭 | 비교 기준 | 데이터 |
|---|---|---|
| 고객 비교 | 성별·연령별 검색 점유율, 성별·연령 지향도 | 네이버 데이터랩 |
| 가격 비교 | 상품별 판매가 분포, 정가·판매가 중앙값, 할인율 중앙값 | 무신사 상품 목록 |
| 규모·상품 구성 | 전체 검색 점유율, 공개 매출·영업이익, 무신사 상품 수·성별 구성·러닝 비중 | 네이버 데이터랩, 공시·리포트, 무신사 검색 |
| 1:1 비교 | 두 브랜드를 골라 모든 지표를 나란히 | 위 데이터 전체 |
| 브랜드 프로필 | 한 브랜드의 모든 지표 | 위 데이터 전체 |
"""
    )

# ── 브랜드 스토리 ──────────────────────────────────────
story = d.get("brand_story")
ARCH = [
    ("원단 기술·확장형", "레깅스에서 시작해 자체 원단과 카테고리 확장을 내세운 브랜드.", ["젝시믹스", "안다르", "뮬라웨어"]),
    ("볼륨·가성비형", "매일 입는 기본 상품을 묶음·할인으로 판매하는 브랜드.", ["HDEX"]),
    ("문화·커뮤니티형", "운동 커뮤니티, 격투기·짐 콜라보 상품을 내세우는 브랜드.", ["본투윈", "압도"]),
]


def story_html(b):
    r = story.set_index("brand").loc[b]
    return (f'<div class="story"><div class="lg">{logo_html(b)}</div>{product_html(b)}'
            f'<div class="hero">{r.hero_product}</div>{evid("데이터" if "무신사" in r.hero_evidence else "보도")}<span class="proof">{r.hero_evidence}</span>'
            f'<dl><dt>정체성 · 가치</dt><dd>{r.identity}</dd><dt>성장 방식</dt><dd>{r.growth}</dd></dl>'
            f'<div class="src"><a href="{r.source}" target="_blank">출처</a></div></div>')


with T["브랜드 스토리"]:
    tabq("여섯 브랜드의 대표상품과 정체성", "각 브랜드가 내세우는 대표상품과 슬로건을 공식 발표·기사 기준으로 정리했어요.")
    if story is not None:
        cols = st.columns(3, gap="medium")
        for col, (name, desc, members) in zip(cols, ARCH):
            col.markdown(f'<div class="arch"><h5>{name}</h5><div class="sum">{desc}</div>'
                         + "".join(story_html(b) for b in members) + "</div>", unsafe_allow_html=True)
        st.caption("대표상품: 회사·언론이 발표한 누적 판매 기록이 있으면 그것을, 없으면 2026.11.25 무신사 리뷰 수 최다 상품을 기준으로 골랐어요. "
                   "판매 수치는 회사 발표라 기준 시점이 서로 달라요. 정체성·성장 방식은 공식 슬로건·인터뷰 기사를 요약했어요. "
                   "상품 사진은 각 브랜드 공식 판매 페이지의 대표 라인 이미지이며, 학습·포트폴리오 목적의 식별 용도로만 사용했어요.")

# ── 고객 비교 ──────────────────────────────────────────
with T["고객 비교"]:
    tabq("성별·연령별 검색 점유율", "네이버 검색 이용자의 성별·연령 구간마다 6개 브랜드가 차지하는 몫을 비교해요.")
    left, right = st.columns([1, 1.1], gap="large")
    with left:
        st.markdown("**고객층별 검색 점유율 (최근 12개월)**")
        seg_order = ["여성", "남성", "19-29", "30-39"]
        seg_label = {"여성": "여성", "남성": "남성", "19-29": "19–29세", "30-39": "30–39세"}
        fig = go.Figure()
        for b in BRANDS:
            fig.add_trace(go.Bar(
                y=[seg_label[x] for x in seg_order], x=seg.loc[b, seg_order].values, name=b, orientation="h",
                marker=dict(color=COLOR[b], line=dict(color=SURFACE, width=2)),
                hovertemplate=f"<b>{b}</b> %{{x:.1f}}%<extra></extra>",
            ))
        style(fig, height=420, xtitle="점유율(%)", hover="closest")
        fig.update_layout(barmode="stack", legend_traceorder="normal", bargap=0.35)
        fig.update_xaxes(range=[0, 100], showgrid=True, gridcolor=GRID)
        fig.update_yaxes(autorange="reversed", showgrid=False)
        chart(fig)
        st.caption("구간마다 6개 브랜드 검색 합 = 100%.")
    with right:
        st.markdown("**성별·연령 지향도**")
        fig = go.Figure()
        for b, r in pos.iterrows():
            unstable = b == "압도"
            fig.add_trace(go.Scatter(
                x=[r.male_tilt], y=[r.young_tilt], mode="markers+text", name=b,
                marker=dict(size=18, color=COLOR[b], opacity=0.5 if unstable else 1, line=dict(width=2, color=SURFACE)),
                text=[f"<b>{b}</b>" + (" *" if unstable else "")], textposition="top center", textfont=dict(color=TEXT),
                hovertemplate=f"<b>{b}</b><br>남성 지향도 %{{x:.2f}}<br>20대 지향도 %{{y:.2f}}<extra></extra>",
            ))
        fig.add_hline(y=0, line=dict(color=AXIS, width=1))
        fig.add_vline(x=0, line=dict(color=AXIS, width=1))
        style(fig, height=420, xtitle="← 여성 비중이 큼 · 남성 비중이 큼 →", ytitle="← 30대 비중이 큼 · 20대 비중이 큼 →", hover="closest")
        fig.update_layout(showlegend=False)
        fig.update_xaxes(range=[-2, 4.7], showgrid=True, gridcolor=GRID)
        fig.update_yaxes(range=[-1, 2])
        chart(fig)
        st.caption("지향도 = log₂(남성 점유율 ÷ 여성 점유율), log₂(19–29세 ÷ 30–39세). 0이면 양쪽이 같고, 1이면 한쪽이 2배예요. * 압도는 검색량이 작아 위치가 불안정해요.")
    st.markdown("**수치표**")
    st.dataframe(seg[["여성", "남성", "19-29", "30-39"]].loc[BRANDS].round(1).rename(columns={"19-29": "19–29세", "30-39": "30–39세"}),
                 width="stretch")
    st.caption("측정: 네이버 데이터랩 검색어 트렌드의 성별·연령 필터 조회값. 네이버 검색 이용자 기준이라 무신사·인스타그램 안의 관심은 포함되지 않아요. "
               "'안다르', '압도'처럼 일반 단어와 겹치는 이름은 다른 뜻의 검색이 섞였을 수 있어요.")

# ── 가격 비교 ──────────────────────────────────────────
with T["가격 비교"]:
    tabq("무신사 판매가와 할인율", "같은 날 무신사에서 수집한 브랜드별 상품의 가격 분포를 비교해요.")
    if pr is not None:
        order = [x for x in BRANDS if x in pr.brand.unique()]
        st.markdown("**상품별 판매가 (점 하나 = 상품 하나)**")
        fig = go.Figure()
        for b in order:
            s = pr[pr.brand == b]
            fig.add_trace(go.Box(
                x=s.sale_price, y=[b] * len(s), name=b, orientation="h",
                marker=dict(color=COLOR[b], size=8, line=dict(color=SURFACE, width=1)),
                line=dict(color=COLOR[b], width=1.5), fillcolor="rgba(0,0,0,0)",
                boxpoints="all", jitter=0.5, pointpos=0,
                customdata=s[["product", "discount_pct", "gender"]],
                hovertemplate="<b>%{customdata[0]}</b><br>%{x:,.0f}원 · 할인 %{customdata[1]}% · %{customdata[2]}<extra></extra>",
            ))
        style(fig, height=340, xtitle="판매가(원)", hover="closest")
        fig.update_layout(showlegend=False)
        fig.update_xaxes(showgrid=True, gridcolor=GRID, tickformat=",")
        fig.update_yaxes(autorange="reversed", showgrid=False)
        chart(fig)

        ps = d.get("products_summary")
        lst = pr.groupby("brand").list_price.median()
        left, right = st.columns(2, gap="large")
        with left:
            st.markdown("**정가 중앙값과 판매가 중앙값 (원)**")
            fig = go.Figure()
            fig.add_trace(go.Bar(y=order, x=[lst.get(b) for b in order], name="정가 중앙값", orientation="h",
                                 marker=dict(color="#d9d9d9"), hovertemplate="%{y} 정가 %{x:,.0f}원<extra></extra>"))
            fig.add_trace(go.Bar(y=order, x=[psum.loc[b, "sale"] for b in order], name="판매가 중앙값", orientation="h",
                                 marker=dict(color=[COLOR[b] for b in order]), hovertemplate="%{y} 판매가 %{x:,.0f}원<extra></extra>"))
            style(fig, height=320, hover="closest")
            fig.update_layout(barmode="group", bargap=0.3)
            fig.update_xaxes(showgrid=True, gridcolor=GRID, tickformat=",")
            fig.update_yaxes(autorange="reversed", showgrid=False)
            chart(fig)
        with right:
            st.markdown("**할인율 중앙값 (%)**")
            fig = go.Figure(go.Bar(
                x=[psum.loc[b, "disc"] for b in order], y=order, orientation="h",
                marker=dict(color=[COLOR[b] for b in order], line=dict(color=SURFACE, width=2)),
                text=[f"{psum.loc[b, 'disc']:.0f}%" for b in order], textposition="outside",
                textfont=dict(color=TEXT), hovertemplate="%{y} %{x:.0f}%<extra></extra>",
            ))
            style(fig, height=320, hover="closest")
            fig.update_layout(bargap=0.45)
            fig.update_xaxes(range=[0, 45], showgrid=True, gridcolor=GRID)
            fig.update_yaxes(autorange="reversed", showgrid=False)
            chart(fig)
        tbl = pd.DataFrame({
            "상품 수": [int(psum.loc[b, "n"]) for b in order],
            "정가 중앙값(원)": [f"{lst.get(b):,.0f}" for b in order],
            "판매가 중앙값(원)": [f"{psum.loc[b, 'sale']:,.0f}" for b in order],
            "할인율 중앙값(%)": [f"{psum.loc[b, 'disc']:.0f}" for b in order],
            "판매가 최저–최고(원)": [f"{pr[pr.brand == b].sale_price.min():,.0f} – {pr[pr.brand == b].sale_price.max():,.0f}" for b in order],
        }, index=order)
        st.dataframe(tbl, width="stretch")
        st.caption("측정: 2026.11.25 무신사 브랜드 상품 목록(추천순) 상위 17–20개. 할인율 = (정가 − 판매가) ÷ 정가. "
                   "뮬라웨어는 무신사 미입점, 압도는 의류 검색 결과가 없어 제외했어요. 하루치 표본이라 시즌·쿠폰에 따라 달라질 수 있어요.")

# ── 규모·상품 구성 ─────────────────────────────────────
with T["규모·상품 구성"]:
    tabq("관심의 크기, 공개 매출, 상품 구성", "브랜드의 크기와 무신사에서 파는 상품의 구성을 비교해요.")
    left, right = st.columns(2, gap="large")
    with left:
        st.markdown(f"**전체 검색 점유율 ({SOS_FROM}–{SOS_TO} 평균, %)**")
        o = sos12.reindex(BRANDS)
        fig = go.Figure(go.Bar(
            x=o.values, y=o.index, orientation="h", marker=dict(color=[COLOR[b] for b in o.index]),
            text=[f"{v:.1f}%" for v in o.values], textposition="outside", textfont=dict(color=TEXT),
            hovertemplate="%{y} %{x:.1f}%<extra></extra>"))
        style(fig, height=320, hover="closest")
        fig.update_xaxes(range=[0, max(o.values) * 1.2], showgrid=True, gridcolor=GRID)
        fig.update_yaxes(autorange="reversed", showgrid=False)
        chart(fig)
        st.caption("6개 브랜드 검색 합 = 100%. 실제 검색 횟수가 아니라 상대 지수의 몫이에요.")
    with right:
        st.markdown("**매출과 영업이익 (최근 공개 연도, 억 원)**")
        rl = rev_last.reindex([b for b in BRANDS if b in rev_last.index])
        fig = go.Figure()
        fig.add_trace(go.Bar(y=[f"{b} ({int(rl.loc[b, 'year'])})" for b in rl.index], x=rl["revenue_억원"], name="매출", orientation="h",
                             marker=dict(color=[COLOR[b] for b in rl.index]), hovertemplate="%{y} 매출 %{x:,.0f}억<extra></extra>"))
        fig.add_trace(go.Bar(y=[f"{b} ({int(rl.loc[b, 'year'])})" for b in rl.index], x=rl["operating_profit_억원"], name="영업이익", orientation="h",
                             marker=dict(color="#bdbdbd"), hovertemplate="%{y} 영업이익 %{x:,.0f}억<extra></extra>"))
        style(fig, height=320, hover="closest")
        fig.update_layout(barmode="group", bargap=0.3)
        fig.update_xaxes(showgrid=True, gridcolor=GRID, tickformat=",")
        fig.update_yaxes(autorange="reversed", showgrid=False)
        chart(fig)
        st.caption("본투윈·HDEX·압도는 비상장이라 매출을 공개하지 않아요. 영업이익이 비어 있으면 해당 연도 수치를 찾지 못한 경우예요.")

    if len(cat):
        st.markdown("### 무신사 상품 구성 (2026.12.01)")
        cc = cat[cat.total > 0].reindex([b for b in BRANDS if b in cat.index and cat.loc[b, "total"] > 0])
        left, right = st.columns(2, gap="large")
        with left:
            st.markdown("**검색 상품 수 (개)**")
            fig = go.Figure(go.Bar(
                x=cc.total, y=cc.index, orientation="h", marker=dict(color=[COLOR[b] for b in cc.index]),
                text=[f"{v:,.0f}" for v in cc.total], textposition="outside", textfont=dict(color=TEXT),
                hovertemplate="%{y} %{x:,.0f}개<extra></extra>"))
            style(fig, height=300, hover="closest")
            fig.update_xaxes(range=[0, cc.total.max() * 1.2], showgrid=True, gridcolor=GRID, tickformat=",")
            fig.update_yaxes(autorange="reversed", showgrid=False)
            chart(fig)
        with right:
            st.markdown("**성별 구성과 러닝 상품 비중 (%)**")
            g = cc.dropna(subset=["women_view", "men_view"])
            both = (g.women_view + g.men_view - g.total).clip(lower=0)
            w_only, m_only = g.women_view - both, g.men_view - both
            fig = go.Figure()
            for name, vals, col in [("여성 전용", w_only, "#000000"), ("남녀 공용", both, "#bdbdbd"), ("남성 전용", m_only, "#757575")]:
                fig.add_trace(go.Bar(y=g.index, x=vals / g.total * 100, name=name, orientation="h", marker=dict(color=col),
                                     hovertemplate="%{y} " + name + " %{x:.0f}%<extra></extra>"))
            style(fig, height=300, hover="closest")
            fig.update_layout(barmode="stack", bargap=0.35)
            fig.update_xaxes(range=[0, 100], showgrid=True, gridcolor=GRID)
            fig.update_yaxes(autorange="reversed", showgrid=False)
            chart(fig)
        tbl = pd.DataFrame({
            "검색 상품 수": [f"{cc.loc[b, 'total']:,.0f}" for b in cc.index],
            "여성 보기(개)": [f"{cc.loc[b, 'women_view']:,.0f}" if pd.notna(cc.loc[b, "women_view"]) else "—" for b in cc.index],
            "남성 보기(개)": [f"{cc.loc[b, 'men_view']:,.0f}" if pd.notna(cc.loc[b, "men_view"]) else "—" for b in cc.index],
            "러닝 검색(개)": [f"{cc.loc[b, 'running']:,.0f}" for b in cc.index],
            "러닝 비중(%)": [f"{cc.loc[b, 'running'] / cc.loc[b, 'total'] * 100:.0f}" for b in cc.index],
        }, index=cc.index)
        st.dataframe(tbl, width="stretch")
        st.caption("측정: 무신사에서 브랜드 이름으로 검색한 결과 수(성별 보기 필터 적용, '브랜드명 러닝' 검색 결과 수). "
                   "공용 상품은 여성·남성 보기에 모두 잡혀서 (여성 + 남성 − 전체)로 계산했어요. 태그로 걸린 상품이 섞일 수 있어요. "
                   "압도는 검색 결과 13개가 모두 보충제라 성별 구성에서 빠졌고, 뮬라웨어는 무신사 미입점이에요.")

# ── 1:1 비교 ───────────────────────────────────────────
with T["1:1 비교"]:
    tabq("두 브랜드를 골라 나란히", "같은 지표에서 두 브랜드의 값을 바로 옆에 놓고 비교해요.")
    c1, c2 = st.columns(2)
    a = c1.selectbox("브랜드 A", BRANDS, index=0)
    bsel = c2.selectbox("브랜드 B", [x for x in BRANDS if x != a], index=3 if a == BRANDS[0] else 0)
    ra, rb_ = metric_rows(a), metric_rows(bsel)
    h1, h2 = st.columns(2)
    for col, b in [(h1, a), (h2, bsel)]:
        col.markdown(f'<div class="card" style="--c:{COLOR[b]};margin-bottom:8px"><div class="logo">{logo_html(b)}</div>'
                     f'<div class="name">{b}</div><div class="meta">설립 {BRAND_INFO[b][0]} · {BRAND_INFO[b][1]}</div></div>',
                     unsafe_allow_html=True)
    rows_html = ""
    for (name, va, sa), (_, vb, sb) in zip(ra, rb_):
        if na(va) or na(vb):
            wa = wb = 0
        else:
            m = max(abs(va), abs(vb)) or 1
            wa, wb = abs(va) / m * 100, abs(vb) / m * 100
        rows_html += (
            f'<div class="vs-row"><div class="vs-l"><span class="vs-v">{sa}</span><div class="vs-bar l"><i style="width:{wa:.0f}%;background:{COLOR[a]}"></i></div></div>'
            f'<div class="vs-n">{name}</div>'
            f'<div class="vs-r"><div class="vs-bar"><i style="width:{wb:.0f}%;background:{COLOR[bsel]}"></i></div><span class="vs-v">{sb}</span></div></div>')
    st.markdown(f'<div class="vs">{rows_html}</div>', unsafe_allow_html=True)
    st.caption("막대 길이는 두 브랜드 중 큰 값을 100으로 놓은 상대 길이예요. '—'나 '비공개'인 지표는 막대를 그리지 않아요.")

# ── 브랜드 프로필 ──────────────────────────────────
with T["브랜드 프로필"]:
    b = st.radio("브랜드 선택", BRANDS, horizontal=True, label_visibility="collapsed")
    c = COLOR[b]
    head_l, head_r, head_img = st.columns([1, 2.4, 0.6])
    head_l.markdown(f'<div class="profile-logo">{logo_html(b)}</div>', unsafe_allow_html=True)
    head_img.markdown(product_html(b, "pimg-lg"), unsafe_allow_html=True)
    head_r.markdown(f"### {b}\n<span style='color:{MUTED}'>설립 {BRAND_INFO[b][0]} · {BRAND_INFO[b][1]}</span>",
                    unsafe_allow_html=True)
    k1, k2, k3, k4 = st.columns(4)
    kpi(k1, "검색 비중", tilt_label(b), f"남성 점유율 {seg.loc[b, '남성']:.0f}% · 여성 {seg.loc[b, '여성']:.0f}%")
    kpi(k2, "전체 검색 점유율", f"{sos12.get(b):.1f}%", f"{SOS_FROM}–{SOS_TO} 평균")
    if b in psum.index:
        kpi(k3, "무신사 판매가 중앙값", f"{psum.loc[b, 'sale'] / 10000:.1f}만 원", f"할인 중앙값 {psum.loc[b, 'disc']:.0f}% · {psum.loc[b, 'n']}개 상품")
    else:
        kpi(k3, "무신사 판매가 중앙값", "—", "무신사 의류 상품 없음")
    if b in rev_last.index:
        kpi(k4, f"매출 ({int(rev_last.loc[b, 'year'])})", f"{rev_last.loc[b, 'revenue_억원']:,.0f}억", "공시·기사 기준")
    else:
        kpi(k4, "매출", "비공개", "비상장")
    st.write("")
    left, right = st.columns(2, gap="large")
    with left:
        st.markdown("**고객층별 검색 점유율 (6개 브랜드 중 몫, %)**")
        seg_order = ["여성", "남성", "19-29", "30-39"]
        lab = ["여성", "남성", "19–29세", "30–39세"]
        avg = 100 / len(BRANDS)
        fig = go.Figure(go.Bar(x=lab, y=seg.loc[b, seg_order].values, marker=dict(color=c),
                               text=[f"{v:.1f}%" for v in seg.loc[b, seg_order].values], textposition="outside",
                               textfont=dict(color=TEXT), hovertemplate="%{x} %{y:.1f}%<extra></extra>"))
        fig.add_hline(y=avg, line=dict(color=AXIS, dash="dot"), annotation_text=f"6개 균등 {avg:.1f}%",
                      annotation_font=dict(color=MUTED, size=11))
        style(fig, height=320, hover="closest")
        fig.update_yaxes(range=[0, max(seg.loc[b, seg_order].max() * 1.25, avg * 1.5)])
        chart(fig)
    with right:
        if pr is not None and b in pr.brand.unique():
            st.markdown("**무신사 상품 목록 (2026.11.25)**")
            s = pr[pr.brand == b][["product", "gender", "list_price", "sale_price", "discount_pct", "reviews"]].sort_values("sale_price", ascending=False)
            st.dataframe(s.rename(columns={"product": "상품", "gender": "성별", "list_price": "정가", "sale_price": "판매가",
                                           "discount_pct": "할인(%)", "reviews": "리뷰"}), width="stretch", hide_index=True, height=320)
        else:
            st.markdown("**무신사 상품 목록**")
            st.caption("이 브랜드는 무신사에서 의류 상품이 검색되지 않아요.")
    st.markdown("**전체 지표**")
    st.dataframe(pd.DataFrame({"지표": [m[0] for m in metric_rows(b)], b: [m[2] for m in metric_rows(b)]}),
                 width="stretch", hide_index=True)

# ── 데이터·방법 ──────────────────────────────────────
with T["데이터·방법"]:
    st.markdown("### 데이터와 방법")
    st.markdown(
        f"""
| 데이터 | 출처 | 기준 시점·규모 | 쓰인 곳 |
|---|---|---|---|
| 검색어 트렌드 | 네이버 데이터랩 | 최근 12개월, 성별·연령 4구간 | 고객 비교, 전체 검색 점유율 |
| 상품 가격 | 무신사 브랜드 상품 목록 | 2026.11.25, {len(pr)}개 상품 | 가격 비교 |
| 상품 구성 | 무신사 검색 결과 수(성별 필터) | 2026.12.01 | 규모·상품 구성 |
| 매출 | 공시 인용 기사, 증권사 리포트 | 브랜드별 최근 공개 연도 | 규모·상품 구성 |
| 대표상품·정체성 | 회사 발표, 언론 기사 | 기사별 시점 | 브랜드 스토리 |

**비교 원칙**
- 모든 지표는 **한 시점 또는 한 기간의 값**으로 맞춰 6개 브랜드를 나란히 비교해요. 해마다의 흐름이나 사건 전후 변화는 다루지 않았어요.
- 해석이나 결론은 화면에 적지 않고, 각 차트 아래에 **무엇을 어떻게 측정했는지**만 적었어요.

**한계**
- **검색 지수는 상대값이에요.** 실제 검색 횟수가 아니라 조회 안에서 최고값을 100으로 놓은 값이에요. 5개씩 나눠 조회했고, 압도는 HDEX를 공통 기준으로 같은 척도에 옮겼어요.
- **검색은 매출이 아니에요.** 매출이 공개된 3개 브랜드에서 연평균 검색 지수와 연매출의 상관은 {r_all:.2f}였지만, 이는 브랜드 크기 차이가 만든 부분이 크고 브랜드 안의 해마다 증감끼리는 0.33으로 약해요. 그래서 검색은 '관심'의 크기로만 읽어야 해요.
- 검색어: 본투윈(본투윈, borntowin) · 젝시믹스(젝시믹스, xexymix) · 안다르(안다르, andar) · 뮬라웨어(뮬라웨어, 뮬라 레깅스) · HDEX(HDEX, 에이치덱스) · 압도(압도 짐웨어·반팔·후드·브랜드). '안다르', '압도'처럼 일반 단어와 겹치는 이름은 다른 뜻의 검색이 섞였을 수 있어요.
- 고객층은 네이버 검색 이용자 기준이라 무신사·인스타그램 안의 관심은 잡히지 않아요. 가격은 하루치 표본이에요.
- 본투윈·HDEX·압도는 매출 비공개, 뮬라웨어는 무신사 미입점, 압도는 무신사에 의류가 검색되지 않아 일부 지표가 비어 있어요.
- 로고와 상품 사진은 각 브랜드의 상표·저작물이며, 학습·포트폴리오 목적의 식별 용도로만 사용했어요.
"""
    )
    with st.expander("매출 원자료"):
        st.dataframe(rev, width="stretch", hide_index=True,
                     column_config={"source": st.column_config.LinkColumn("출처")})
    if pr is not None:
        with st.expander("무신사 상품 원자료"):
            st.dataframe(pr, width="stretch", hide_index=True)
    if len(cat):
        with st.expander("무신사 상품 구성 원자료"):
            st.dataframe(d["musinsa_catalog"], width="stretch", hide_index=True)
    with st.expander("고객층별 검색 점유율 원자료"):
        st.dataframe(d["segment_share"], width="stretch", hide_index=True)

st.markdown('<div class="foot">대한민국 웰니스 브랜드 6 비교 · 산업데이터 시각화 개인 프로젝트 · 공개 데이터 기반, 2026.12 작성</div>',
            unsafe_allow_html=True)
