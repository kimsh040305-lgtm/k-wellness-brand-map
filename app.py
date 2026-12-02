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
    "본투윈": ("2021", "운동 문화를 일상복으로 푼 프리미엄 스포티 캐주얼"),
    "젝시믹스": ("2015", "국내 애슬레저 매출 1위, 골프·러닝으로 확장"),
    "안다르": ("2015", "2021년 인수 뒤 흑자로 반등한 레깅스 강자"),
    "뮬라웨어": ("2013", "애슬레저 1세대, 2025년 회생 신청"),
    "HDEX": ("—", "김종국 모델·더현대 매장으로 뜬 가성비 짐웨어"),
    "압도": ("—", "보디빌더 대표가 만든 '힘을 파는' 짐웨어"),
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


female_top = seg.loc["안다르", "여성"] + seg.loc["젝시믹스", "여성"]
male_gym = seg.loc["본투윈", "남성"] + seg.loc["HDEX", "남성"] + seg.loc["압도", "남성"]
young_gym = seg.loc["본투윈", "19-29"] + seg.loc["HDEX", "19-29"] + seg.loc["압도", "19-29"]
n_eff = len(eff) if eff is not None else 0
n_out = int(eff.outside.sum()) if eff is not None else 0
n_out_up = int((eff.outside & (eff.change_pct > 0)).sum()) if eff is not None else 0
r_all = val["revenue_억원"].corr(val["search"]) if val is not None else float("nan")
gym = sp.set_index("sport").loc["보디빌딩(헬스)"] if sp is not None else None
run = sp.set_index("sport").loc["달리기"] if sp is not None else None

# ── 머리말 ─────────────────────────────────────────────
st.markdown(
    f"""
<div class="mbar"><b>K-WELLNESS BRAND MAP</b><span class="right">2016–2026 · 6 BRANDS</span></div>
<div class="hero topbar">
  <h1>대한민국 웰니스 브랜드 6 심층 비교</h1>
  <p><b style="color:#000">같은 운동복 시장에서, 6개 브랜드는 어떻게 다른가?</b> 잡은 고객, 크는 방식, 다음 방향을 공개 데이터로 나란히 놓고 비교했어요.</p>
  <div class="meta-row">
    <span class="chip">검색 <b>네이버 데이터랩</b> · 2016.01–2026.10</span>
    <span class="chip">가격 <b>무신사</b> · {len(pr) if pr is not None else 0}개 상품 · 2026.11.25</span>
    <span class="chip">매출 <b>공시·증권사 리포트</b> · 2018–2025</span>
    <span class="chip">이벤트 <b>언론 보도</b> · {len(d['events'])}건</span>
    <span class="chip">시장 <b>국민생활체육조사</b> · 2019–2025</span>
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
  <div class="tag">주 고객 {tilt_label(b)}</div>
  <div class="desc">{BRAND_INFO[b][1]}</div>
</div>"""
    for b in BRANDS
)
st.markdown(f'<div class="cards">{cards}</div>', unsafe_allow_html=True)

TABS = ["한눈에 보기", "브랜드 스토리", "① 누구를 잡았나", "② 어떻게 컸나", "③ 다음은 어디로", "브랜드 프로필", "데이터·방법"]
T = dict(zip(TABS, st.tabs(TABS)))

# ── 한눈에 보기 ────────────────────────────────────────
with T["한눈에 보기"]:
    st.markdown(
        f'<div class="thesis"><div class="k">한 줄 결론</div>'
        f'<div class="t">같은 운동복 시장이지만 여섯 브랜드는 <b>잡은 고객</b>과 <b>크는 방식</b>이 다르지만, <b>다음</b>은 사람들이 몰리는 운동을 따라 같은 곳으로 모이고 있어요. '
        f'여성 30대는 안다르·젝시믹스가, 늘어나는 헬스·러닝 남성 20대는 짐웨어 3사가 잡았고, 같은 고객을 노려도 정가(본투윈)와 할인(HDEX)으로 길이 갈려요. '
        f'헬스·달리기가 가장 빨리 크자, 러닝 라인을 낸 4개 브랜드가 모두 2024년 이후 러닝으로 움직였어요.</div></div>',
        unsafe_allow_html=True)

    sos_now = d["sos"].set_index("month") if d.get("sos") is not None else None
    gsum = sos_now[["본투윈", "HDEX", "압도"]].sum(axis=1) if sos_now is not None else pd.Series(dtype=float)
    gym_sos_22 = gsum.loc["2022-01":"2022-12"].mean()
    gym_sos_24 = gsum.loc["2024-01":"2024-12"].mean()
    gym_sos_26 = gsum.loc["2025-11":"2026-10"].mean()
    cols3 = [
        ("고객", "잡은 고객이 다르다", [
            ("데이터", f"{female_top:.0f}%", "여성 시장은 2강이 굳혔다", f"여성 검색의 {female_top:.0f}%가 안다르·젝시믹스예요."),
            ("데이터", f"{male_gym:.0f}%", "남성 시장은 아직 열려 있다", f"남성 검색에서 짐웨어 3사가 {male_gym:.0f}%, 20대에선 {young_gym:.0f}%를 가져왔어요."),
        ]),
        ("성장", "크는 방식이 다르다", [
            ("데이터", f"{psum.loc['본투윈', 'disc']:.0f}% vs {psum.loc['HDEX', 'disc']:.0f}%", "할인율이 포지션을 가른다",
             f"같은 남성 20대를 노려도 본투윈은 정가, HDEX는 할인으로 팔아요(무신사 {len(pr)}개 상품)."),
            ("데이터", f"{n_out_up} / {n_eff}건", "한 방 이벤트는 잘 안 통했다",
             f"이벤트 {n_eff}건 중 검색을 평소 범위 위로 올린 건 {n_out_up}건(오너 리스크 보도, 해외 법인 설립)뿐. 김종국 모델도 범위 끝에 그쳤고, 대신 모든 브랜드가 5–8월에 정점이에요."),
        ]),
        ("다음", "운동을 따라 모인다", [
            ("데이터", f"+{gym.rate_2025 - gym.rate_2024:.1f}%p", "헬스·달리기가 가장 빨리 큰다",
             f"규칙적으로 운동하는 사람 중 헬스 {gym.rate_2024}→{gym.rate_2025}%, 달리기 {run.rate_2024}→{run.rate_2025}%. 10개 종목 중 가장 큰 증가예요."),
            ("보도", "4개 → 2024년 이후", "러닝 라인이 한꺼번에 나왔다",
             "러닝 라인을 낸 4개 브랜드(젝시믹스 2024.4, 안다르 2024.9, 본투윈 2025.9, HDEX 2026.4)가 모두 달리기 붐 이후에 움직였어요. 브랜드는 사람들이 몰리는 운동을 따라가요."),
        ]),
    ]
    cc = st.columns(3, gap="medium")
    for col, (k, q, cards_) in zip(cc, cols3):
        html = "".join(
            f'<div class="find"><div class="no">{evid(ev)}</div><div class="big">{big}</div><div class="head">{h}</div><div class="body">{body}</div></div>'
            for ev, big, h, body in cards_)
        pc = {"고객": C_NOW, "성장": C_WHY, "다음": C_NEXT}[k]
        col.markdown(f'<div class="phasebox" style="--pc:{pc}"><div class="phase"><span class="dot"></span><div class="pk">{k}</div><div class="pq">{q}</div></div>{html}</div>', unsafe_allow_html=True)

    st.write("")
    left, right = st.columns([1.1, 1], gap="large")
    with left:
        st.markdown("**최근 1년 검색 관심 변화 (전년 대비)**")
        yy = pd.Series({b: yoy(b) for b in BRANDS}).sort_values()
        fig = go.Figure(go.Bar(
            x=yy.values, y=yy.index, orientation="h",
            marker=dict(color=["#111111" if v > 0.5 else ("#c8c8c8" if v < -0.5 else "#e5e5e5") for v in yy.values], line=dict(color=SURFACE, width=2)),
            text=[f"{v:+.0f}%" for v in yy.values], textposition="outside", textfont=dict(color=[C_UP if v > 0.5 else (C_DOWN if v < -0.5 else MUTED) for v in yy.values], size=13),
            hovertemplate="%{y} %{x:+.1f}%<extra></extra>",
        ))
        style(fig, height=330, hover="closest")
        fig.add_vline(x=0, line=dict(color=AXIS, width=1))
        fig.update_xaxes(showgrid=True, gridcolor=GRID, ticksuffix="%", range=[min(yy.min() * 1.35, -10), max(yy.max() * 1.35, 10)])
        chart(fig)
        st.caption("2025.11–2026.10 평균 검색 지수 ÷ 2024.11–2025.10 평균 − 1. 압도는 검색량이 매우 작아 변화율이 크게 흔들려요. "
                   "6개 중 5개가 줄거나 제자리예요. 검색 관심이 줄었다는 뜻이지, 매출이 줄었다는 뜻은 아니에요.")
    with right:
        items = [
            ("강함", "남성 20대 · 헬스/러닝을 겨냥한다",
             f"남성 검색 {male_gym:.0f}%, 20대 {young_gym:.0f}%를 짐웨어 브랜드가 가져왔고, 헬스·달리기 참여가 가장 빨리 늘어요."),
            ("강함", "출시와 캠페인은 4–5월에",
             "6개 브랜드 모두 5–8월 정점, 12–2월 바닥. 5년치 월별 패턴이 같아요."),
            ("보통", "가격보다 할인 정책으로 포지션을 지킨다",
             f"프리미엄(본투윈)은 할인 {psum.loc['본투윈', 'disc']:.0f}%, 가성비(HDEX·젝시믹스)는 30%대. 하루치 무신사 상품 {len(pr)}개 기준이에요."),
            ("보통", "단발 이벤트보다 반복되는 운동 달력",
             f"단발 이벤트 {n_eff}건 중 검색을 끌어올린 건 {n_out_up}건. 크루·대회처럼 매 시즌 돌아오는 접점을 브랜드 달력으로 삼는 편이 안전해요."),
            ("약함", "성장보다 수익 구조",
             "뮬라웨어는 판관비가 매출의 약 60%까지 올라간 뒤 2025년 회생을 신청했어요. 사례 1건이라 일반화는 조심해야 해요."),
        ]
        html = "".join(f'<div class="vi"><b>{i + 1}. {t}</b>{strength(lv)}<div class="ev">{ev}</div></div>'
                       for i, (lv, t, ev) in enumerate(items))
        st.markdown(f'<div class="verdict"><h4>실무 시사점</h4>'
                    f'<div class="lead">새 웰니스 브랜드를 만든다면. 근거 강도 = 데이터 양과 기간, 다른 해석의 여지를 함께 본 판단이에요.</div>{html}</div>',
                    unsafe_allow_html=True)

    st.markdown('<div class="section-label">누가, 어디를 보면 되나</div>', unsafe_allow_html=True)
    st.markdown(
        """<div class="uses">
<div class="use"><div class="who">브랜드 기획·MD</div><div class="q">경쟁사의 고객층과 가격·할인 → <b>① 누구를 잡았나</b>, 브랜드별 대표상품과 성장 공식 → <b>브랜드 스토리</b></div></div>
<div class="use"><div class="who">마케팅</div><div class="q">검색 점유율, 이벤트 전후 변화, 출시 시즌 → <b>② 어떻게 컸나</b></div></div>
<div class="use"><div class="who">창업·투자 검토</div><div class="q">운동 참여 변화와 브랜드가 모이는 방향, 브랜드별 무기 → <b>③ 다음은 어디로</b></div></div>
</div>""",
        unsafe_allow_html=True,
    )

# ── 브랜드 스토리 ──────────────────────────────────────
story = d.get("brand_story")
ARCH = [
    ("원단 기술·확장형", "레깅스 하나로 시작해 자체 원단으로 차별화하고, 카테고리와 해외로 넓혀 간 1세대 애슬레저.", ["젝시믹스", "안다르", "뮬라웨어"]),
    ("볼륨·가성비형", "운동하는 사람이 매일 입는 기본템을 묶음·할인으로 많이 파는 방식.", ["HDEX"]),
    ("문화·커뮤니티형", "옷보다 '운동하는 사람의 태도'를 판다. 커뮤니티와 격투기·짐 콜라보 드롭으로 팬을 만든다.", ["본투윈", "압도"]),
]


def story_html(b):
    r = story.set_index("brand").loc[b]
    return (f'<div class="story"><div class="lg">{logo_html(b)}</div>{product_html(b)}'
            f'<div class="hero">{r.hero_product}</div>{evid("데이터" if "무신사" in r.hero_evidence else "보도")}<span class="proof">{r.hero_evidence}</span>'
            f'<dl><dt>정체성 · 가치</dt><dd>{r.identity}</dd><dt>성장 방식</dt><dd>{r.growth}</dd>'
            f'<dt>데이터로 본 결과</dt><dd>{r.data_link}</dd>'
            f'<dt>기회 · 위험</dt><dd>＋ {r.opportunity}<br>－ {r.risk}</dd></dl>'
            f'<div class="src"><a href="{r.source}" target="_blank">출처</a></div></div>')


with T["브랜드 스토리"]:
    st.markdown('<div class="tabq"><span>질문</span><b>여섯 브랜드는 무엇을 파는가?</b><span>답</span>원단 기술, 매일 입는 기본템의 가격, 운동 문화로 갈려요.</div>', unsafe_allow_html=True)
    st.markdown("### 대표상품으로 읽는 세 가지 성장 공식")
    st.markdown('<div class="insight">대표상품을 보면 브랜드가 무엇을 파는지 보여요. 젝시믹스·안다르·뮬라웨어는 <b>원단 기술</b>을, '
                "HDEX는 <b>매일 입는 기본템의 가격</b>을, 본투윈·압도는 <b>운동하는 사람의 태도와 문화</b>를 팔아요. "
                "같은 레깅스 출신이라도 안다르·젝시믹스는 확장에 성공했고, 직접 운영 비용이 컸던 뮬라웨어는 회생 신청까지 갔어요.</div>",
                unsafe_allow_html=True)
    if story is not None:
        cols = st.columns(3, gap="medium")
        for col, (name, desc, members) in zip(cols, ARCH):
            col.markdown(f'<div class="arch"><h5>{name}</h5><div class="sum">{desc}</div>'
                         + "".join(story_html(b) for b in members) + "</div>", unsafe_allow_html=True)
        st.caption("대표상품: 회사·언론이 발표한 누적 판매 기록이 있으면 그것을, 없으면 2026.11.25 무신사 리뷰 수 최다 상품을 기준으로 골랐어요. "
                   "판매 수치는 회사 발표라 기준 시점이 서로 달라요. 정체성은 공식 슬로건·인터뷰 기사를 요약했어요. "
                   "상품 사진은 각 브랜드 공식 판매 페이지의 대표 라인 이미지이며, 학습·포트폴리오 목적의 식별 용도로만 사용했어요.")

# ── ① 누구를 잡았나 ──────────────────────────────────
with T["① 누구를 잡았나"]:
    st.markdown('<div class="tabq"><span>질문</span><b>여섯 브랜드는 누구를 잡았나?</b><span>답</span>여성 30대(안다르·젝시믹스)와 남성 20대(본투윈·HDEX·압도)로 갈려요.</div>', unsafe_allow_html=True)
    st.markdown("### 같은 시장, 다른 고객")
    st.markdown(f'<div class="insight">여성 검색은 안다르·젝시믹스가 <b>{female_top:.0f}%</b>를 쥔 2강 구도예요. '
                f'남성 검색은 더 나뉘어 있고, 짐웨어 브랜드(본투윈·HDEX·압도)가 <b>{male_gym:.0f}%</b>까지 올라왔어요. '
                "신생 브랜드가 들어갈 틈은 남성·20대 쪽에 있어요.</div>", unsafe_allow_html=True)
    left, right = st.columns([1.1, 1], gap="large")
    with left:
        st.markdown("**포지셔닝 지도**")
        fig = go.Figure()
        fig.add_shape(type="rect", x0=0, x1=5, y0=0, y1=2, fillcolor="#f5f5f5", line_width=0, layer="below")
        fig.add_shape(type="rect", x0=-2, x1=0, y0=-1, y1=0, fillcolor="#f5f5f5", line_width=0, layer="below")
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
        fig.add_annotation(x=4.6, y=1.9, text="남성 · 20대", showarrow=False, font=dict(color=MUTED, size=11), xanchor="right")
        fig.add_annotation(x=-1.9, y=-0.95, text="여성 · 30대", showarrow=False, font=dict(color=MUTED, size=11), xanchor="left")
        style(fig, height=460, xtitle="← 여성 중심 · 남성 중심 →", ytitle="← 30대 중심 · 20대 중심 →", hover="closest")
        fig.update_layout(showlegend=False)
        fig.update_xaxes(range=[-2, 4.7], showgrid=True, gridcolor=GRID)
        fig.update_yaxes(range=[-1, 2])
        chart(fig)
        st.caption("지향도 = log₂(남성 점유율 ÷ 여성 점유율), log₂(19–29세 ÷ 30–39세). 1이면 한쪽이 2배. * 압도는 검색량이 작아 위치가 불안정해요.")
    with right:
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
        style(fig, height=460, xtitle="점유율(%)", hover="closest")
        fig.update_layout(barmode="stack", legend_traceorder="normal", bargap=0.35)
        fig.update_xaxes(range=[0, 100], showgrid=True, gridcolor=GRID)
        fig.update_yaxes(autorange="reversed", showgrid=False)
        chart(fig)
        st.caption("6개 브랜드 검색 합 = 100%. '안다르'는 일반 단어와 겹쳐 남성 점유율이 실제보다 높게 잡혔을 수 있어요.")

    if pr is not None:
        st.markdown("### 가격으로 본 포지셔닝")
        st.markdown(
            f'<div class="insight">판매가만 보면 브랜드끼리 많이 겹쳐요. 차이는 <b>할인</b>에서 나요. 본투윈은 할인 중앙값 '
            f'<b>{psum.loc["본투윈", "disc"]:.0f}%</b>로 정가를 지키고, 젝시믹스·HDEX는 <b>{psum.loc["젝시믹스", "disc"]:.0f}–{psum.loc["HDEX", "disc"]:.0f}%</b> 할인으로 '
            "가격 경쟁을 해요. 같은 남성 20대를 노려도 본투윈은 프리미엄, HDEX는 가성비 자리예요.</div>",
            unsafe_allow_html=True,
        )
        order = [x for x in BRANDS if x in pr.brand.unique()]
        left, right = st.columns([1.5, 1], gap="large")
        with left:
            st.markdown("**무신사 대표 상품 판매가 (점 하나 = 상품 하나)**")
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
        with right:
            st.markdown("**할인율 중앙값 (%)**")
            fig = go.Figure(go.Bar(
                x=[psum.loc[b, "disc"] for b in order], y=order, orientation="h",
                marker=dict(color=[COLOR[b] for b in order], line=dict(color=SURFACE, width=2)),
                text=[f"{psum.loc[b, 'disc']:.0f}%" for b in order], textposition="outside",
                textfont=dict(color=TEXT), hovertemplate="%{y} %{x:.0f}%<extra></extra>",
            ))
            style(fig, height=340, hover="closest")
            fig.update_layout(bargap=0.45)
            fig.update_xaxes(range=[0, 45], showgrid=True, gridcolor=GRID)
            fig.update_yaxes(autorange="reversed", showgrid=False)
            chart(fig)
        st.caption("2026.11.25 무신사 브랜드 상품 목록(추천순) 상위 17–20개. 뮬라웨어는 무신사 미입점, 압도는 검색 결과가 없어 제외했어요. "
                   "하루치 표본이라 시즌·쿠폰에 따라 달라질 수 있어요.")

# ── ② 어떻게 컸나 ──────────────────────────────────
with T["② 어떻게 컸나"]:
    st.markdown('<div class="tabq"><span>질문</span><b>여섯 브랜드는 어떻게 컸나?</b><span>답</span>한 방 이벤트보다 매년 돌아오는 운동 시즌과 각자의 가격 정책으로 컸어요.</div>', unsafe_allow_html=True)
    st.markdown("### 검색 점유율(Share of Search)의 변화")
    st.markdown('<div class="insight">검색 점유율은 경쟁사 대비 관심의 몫으로, 마케팅에서 시장 점유율을 가늠하는 보조 지표로 쓰여요(매출 그 자체는 아니에요). '
                "2021년까지 안다르·젝시믹스·뮬라웨어 3강이던 시장에 2022년부터 짐웨어 브랜드가 끼어들었고, 뮬라웨어의 몫은 계속 줄었어요.</div>",
                unsafe_allow_html=True)
    left, right = st.columns([1.6, 1], gap="large")
    with left:
        sos = d.get("sos")
        if sos is not None:
            sos = sos.set_index("month")
            sos = sos.rolling(3, min_periods=1).mean()
            fig = go.Figure()
            for b in BRANDS:
                fig.add_trace(go.Scatter(x=sos.index, y=sos[b], name=b, mode="lines", stackgroup="one",
                                         line=dict(color=COLOR[b], width=0.5), fillcolor=rgba(COLOR[b], 0.62),
                                         hovertemplate=f"{b} %{{y:.1f}}%<extra></extra>"))
            style(fig, height=380, ytitle="검색 점유율(%)")
            fig.update_layout(legend_traceorder="normal")
            fig.update_yaxes(range=[0, 100], ticksuffix="%")
            chart(fig)
            st.caption("6개 브랜드 월별 검색 합 = 100%, 3개월 이동평균. 2018.01–2026.10.")
    with right:
        if val is not None:
            st.markdown(f"**검색 지수는 매출을 대변하나?** · 상관 {r_all:.2f}")
            fig = go.Figure()
            for b in [x for x in BRANDS if x in val.brand.unique()]:
                v = val[val.brand == b].sort_values("year")
                fig.add_trace(go.Scatter(x=v.search, y=v["revenue_억원"], name=b, mode="markers+lines",
                                         line=dict(color=rgba(COLOR[b], 0.35), width=1),
                                         marker=dict(size=10, color=COLOR[b], line=dict(color=SURFACE, width=2)),
                                         customdata=v.year, hovertemplate=f"{b} %{{customdata}}년<br>검색 %{{x:.1f}} · 매출 %{{y:,.0f}}억<extra></extra>"))
            style(fig, height=340, xtitle="연평균 검색 지수", ytitle="연매출(억 원)", hover="closest")
            chart(fig)
            _vv = val.sort_values(["brand", "year"]); _g = _vv.groupby("brand")
            r_yoy = _g["search"].pct_change().corr(_g["revenue_억원"].pct_change())
            st.caption(f"매출이 공개된 3개 브랜드, {len(val)}개 연도. 검색이 높은 해에 매출도 높았어요(상관 {r_all:.2f}). "
                       f"하지만 브랜드 안에서 해마다의 증감끼리 보면 상관이 {r_yoy:.2f}로 약해져, 검색이 늘어난 해에 매출이 꼭 는 건 아니에요. "
                       "다만 젝시믹스처럼 커진 브랜드는 검색이 줄어도 매출이 유지돼, 검색은 '관심'이지 '매출' 그 자체는 아니에요.")

    st.markdown("### 검색 관심의 흐름과 그 순간의 사건들")
    c1, c2, c3 = st.columns([1.1, 1.3, 0.8])
    picked = c1.multiselect("브랜드", BRANDS, default=["본투윈", "젝시믹스", "안다르", "HDEX"])
    ev_types = c2.multiselect("이벤트 유형", list(EVENT_SYMBOL), default=list(EVENT_SYMBOL))
    scale = c3.radio("척도", ["브랜드별 최고=100", "브랜드끼리 비교"],
                     help="작은 브랜드의 흐름을 보려면 '브랜드별 최고=100'을 고르세요.")
    smooth = c3.toggle("3개월 이동평균", value=True)

    m = mon.copy()
    if smooth:
        m["index"] = m.groupby("brand")["index"].transform(lambda s: s.rolling(3, min_periods=1).mean())
    if scale == "브랜드별 최고=100":
        m["index"] = m.groupby("brand")["index"].transform(lambda s: s / s.max() * 100)
    ev = d["events"].dropna(subset=["month"])
    ev = ev[ev.brand.isin(picked) & ev.event_type.isin(ev_types)]
    fig = go.Figure()
    for b in [x for x in BRANDS if x in picked]:
        s = m[m.brand == b]
        fig.add_trace(go.Scatter(x=s.month, y=s["index"], mode="lines", name=b, line=dict(color=COLOR[b], width=2),
                                 hovertemplate=f"{b} %{{y:.1f}}<extra></extra>"))
        e = ev[ev.brand == b].merge(s, on=["month", "brand"], how="left")
        if len(e):
            fig.add_trace(go.Scatter(
                x=e.month, y=e["index"], mode="markers", showlegend=False,
                marker=dict(size=12, color=COLOR[b], symbol=[EVENT_SYMBOL[t] for t in e.event_type],
                            line=dict(color=SURFACE, width=2)),
                customdata=e[["event_type", "description", "date"]],
                hovertemplate=f"<b>{b}</b> · %{{customdata[2]}}<br>%{{customdata[0]}}: %{{customdata[1]}}<extra></extra>",
            ))
    style(fig, height=440, hover="closest",
          ytitle="검색 지수 (브랜드별 최고 = 100)" if scale.startswith("브랜드별") else "검색 지수 (전체 최고 = 100)")
    chart(fig)
    st.caption("점 모양 = 이벤트 유형 (★ 창업 · ● 상품라인 · ◆ 콜라보 · ▲ 모델·마케팅 · ■ 매장 · ⬢ 해외 · ✚ 투자·인수 · ✕ 위기). 점에 마우스를 올리면 내용이 보여요.")

    st.markdown("### 어떤 사건이 검색 흐름을 바꿨나")
    st.markdown(f'<div class="insight">브랜드마다 검색은 원래 출렁여요. 그래서 각 이벤트의 변화를 그 브랜드의 <b>평소 변동 범위</b>(회색 띠)와 겹쳐 봤어요. '
                f"{n_eff}건 중 띠를 벗어난 건 <b>{n_out}건</b>이고, 위로 벗어난 건 안다르의 2021년 오너 리스크 보도와 젝시믹스의 2019년 일본 법인 설립, {n_out_up}건뿐이에요. "
                "HDEX 김종국 모델 발탁(2022.6)은 +87%로 가장 크게 올랐지만, 브랜드가 매달 빠르게 크던 시기라 평소 범위(+91%까지) 안에 머물렀어요. "
                "부정 이슈도 검색은 올린다는 점에서, 검색 증가가 곧 좋은 신호는 아니에요.</div>", unsafe_allow_html=True)
    left, right = st.columns([1.5, 1], gap="large")
    with left:
        if eff is not None:
            e2 = eff.sort_values("change_pct")
            labels = [f"{r.brand} · {r.description[:24]}{'…' if len(r.description) > 24 else ''}" for r in e2.itertuples()]
            fig = go.Figure()
            fig.add_trace(go.Bar(x=e2.p90 - e2.p10, base=e2.p10, y=labels, orientation="h", name="평소 변동 범위(10–90%)",
                                 marker=dict(color="#e4e8ef"), width=0.8, hoverinfo="skip"))
            fig.add_trace(go.Bar(
                x=e2.change_pct, y=labels, orientation="h", name="이벤트 전후 변화", width=0.45,
                marker=dict(color=[COLOR[b] for b in e2.brand], opacity=[1 if o else 0.45 for o in e2.outside],
                            line=dict(color=[NAVY if o else "rgba(0,0,0,0)" for o in e2.outside], width=1.5)),
                customdata=e2[["event_type", "month", "p10", "p90"]],
                hovertemplate="%{y}<br>%{customdata[0]} · %{customdata[1]}<br>변화 %{x:+.1f}% (평소 %{customdata[2]:.0f}~%{customdata[3]:.0f}%)<extra></extra>",
            ))
            fig.add_vline(x=0, line=dict(color=AXIS, width=1))
            style(fig, height=max(380, 24 * len(e2)), hover="closest", xtitle="이벤트 전 3개월 대비 변화(%)")
            fig.update_layout(barmode="overlay", legend=dict(y=1.0))
            fig.update_xaxes(showgrid=True, gridcolor=GRID, ticksuffix="%")
            fig.update_yaxes(tickfont=dict(size=11, color=MUTED))
            chart(fig)
            st.caption("계절 효과를 걷어낸 월별 검색 지수로 이벤트 직전 3개월과 이벤트 달부터 3개월을 비교했어요. 진한 막대가 평소 범위를 벗어난 이벤트예요. "
                       "평소 범위 = 2020년 이후 그 브랜드의 모든 달에 같은 계산을 했을 때의 10–90 백분위.")
    with right:
        if eff is not None:
            st.markdown("**이벤트 유형별 요약**")
            g = (eff.groupby("event_type")
                 .agg(건수=("change_pct", "size"), 중앙값=("change_pct", "median"), 범위이탈=("outside", "sum"))
                 .sort_values("건수", ascending=False).reset_index().rename(columns={"event_type": "유형"}))
            g["중앙값"] = g["중앙값"].map(lambda v: f"{v:+.0f}%")
            g["범위이탈"] = g["범위이탈"].astype(int).astype(str) + "건"
            st.dataframe(g, hide_index=True, width="stretch")
            st.caption("유형마다 1–7건이라 '어떤 유형이 효과적이다'라고 결론 내리기엔 표본이 작아요. 실무에서는 같은 방법을 자사 매출 데이터에 적용해 검증하는 출발점으로 쓸 수 있어요.")

    left, right = st.columns([1, 1], gap="large")
    with left:
        st.markdown("### 언제 관심이 높나")
        if sea is not None:
            z = sea.set_index("moy")[BRANDS].T
            fig = go.Figure(go.Heatmap(
                z=z.values - 100, x=[f"{i}월" for i in z.columns], y=z.index,
                colorscale=DIVERGING, zmid=0, zmin=-60, zmax=60, xgap=2, ygap=2,
                text=z.values.round(0), texttemplate="%{text:.0f}", textfont=dict(size=10, color=TEXT),
                colorbar=dict(title=dict(text="평균 대비", font=dict(color=MUTED)), tickfont=dict(color=MUTED), thickness=10),
                hovertemplate="%{y} %{x}: 연평균의 %{text:.0f}%<extra></extra>",
            ))
            style(fig, height=340, hover="closest")
            fig.update_yaxes(autorange="reversed", showgrid=False)
            chart(fig)
            st.caption("2022–2026년, 각 해 평균 = 100. 파랑은 평균보다 높고 빨강은 낮아요. 출시 적기는 정점 직전인 4–5월이에요.")
    with right:
        st.markdown("### 공개 매출")
        fig = go.Figure()
        for b in [x for x in BRANDS if x in rev.brand.unique()]:
            r = rev[rev.brand == b].sort_values("year")
            fig.add_trace(go.Scatter(x=r.year, y=r["revenue_억원"], mode="lines+markers+text", name=b,
                                     line=dict(color=COLOR[b], width=2), marker=dict(size=9, line=dict(color=SURFACE, width=2)),
                                     text=[f"{v:,.0f}" if i == len(r) - 1 else "" for i, v in enumerate(r["revenue_억원"])],
                                     textposition="top center", textfont=dict(color=TEXT, size=11),
                                     hovertemplate=f"{b} %{{x}}년 %{{y:,.0f}}억 원<extra></extra>"))
        fig.add_annotation(x=2025, y=388, text="뮬라웨어 2025.1 회생 신청", showarrow=True, arrowcolor=AXIS, ax=0, ay=-40,
                           font=dict(color=MUTED, size=11))
        style(fig, height=340, ytitle="매출(억 원)", hover="closest")
        fig.update_xaxes(dtick=1)
        chart(fig)
        st.caption("본투윈·HDEX·압도는 비상장이라 공개 매출이 없어요. 안다르 2020·2021년은 '700억 원대', '1000억 원대' 기사 표현의 근사값이에요.")

    st.markdown("### 사례: 김동현 모델 발탁, 효과가 있었나")
    k = d["kdh_weekly"]
    kk = k.pivot(index="period", columns="brand", values="ratio")
    before = kk.loc["2025-08-01":"2025-10-26", "본투윈"].mean()
    after = kk.loc["2025-10-27":"2026-01-25", "본투윈"].mean()
    corr = kk["본투윈"].corr(kk["김동현"])
    left, right = st.columns([2.2, 1], gap="large")
    with left:
        fig = go.Figure()
        for b, color in [("김동현", NEUTRAL), ("본투윈", COLOR["본투윈"])]:
            s = k[k.brand == b]
            fig.add_trace(go.Scatter(x=s.period, y=s.ratio, mode="lines", name=b, line=dict(color=color, width=2),
                                     hovertemplate=f"{b} %{{y:.1f}}<extra></extra>"))
        fig.add_vrect(x0="2025-10-27", x1="2026-01-25", fillcolor=rgba(PRIMARY, 0.06), line_width=0)
        for i, (date, label) in enumerate([("2025-10-27", "김동현 모델·무신사 협업"), ("2025-12-01", "스타필드 하남 오픈"),
                                           ("2026-04-06", "나띠 모델 발탁"), ("2026-08-17", "골드짐 콜라보")]):
            fig.add_vline(x=date, line=dict(color=AXIS, width=1, dash="dot"))
            fig.add_annotation(x=date, y=1.1 if i % 2 == 0 else 1.02, yref="paper", text=label, showarrow=False,
                               xanchor="left", yanchor="top", font=dict(size=11, color=MUTED))
        style(fig, height=380, ytitle="주간 검색 지수")
        fig.update_layout(margin=dict(t=60), legend=dict(y=1.22))
        chart(fig)
    with right:
        kpi(st, "발탁 전 12주 → 후 13주", f"{(after / before - 1) * 100:+.0f}%", f"{before:.1f} → {after:.1f} (본투윈 주간 검색)")
        st.write("")
        kpi(st, "김동현 검색과의 상관", f"{corr:.2f}", "1에 가까울수록 같이 움직임")
        st.write("")
        st.caption("발탁 직후 한 주는 반짝 올랐지만 석 달 평균은 오히려 낮았고, 이 정도 하락은 본투윈의 평소 변동 범위 안이에요. "
                   "같은 시기 매장 오픈·겨울 비수기가 겹쳐 '효과 없음'으로 단정할 수는 없어요.")

# ── ③ 다음은 어디로 ──────────────────────────────────
with T["③ 다음은 어디로"]:
    st.markdown('<div class="tabq"><span>질문</span><b>운동이 바뀔 때 브랜드는 어디로 움직였나?</b><span>답</span>헬스·달리기가 가장 빨리 크자, 러닝 라인을 낸 4개 브랜드가 모두 2024년 이후에 움직였어요. 브랜드는 사람들이 몰리는 운동을 따라 모이고 있어요.</div>', unsafe_allow_html=True)
    st.markdown("### 한국의 운동은 어떻게 바뀌고 있나")
    if sp is not None:
        spd = sp.sort_values("rate_2025")
        st.markdown(f'<div class="insight">{evid("데이터")} 2024→2025년 <b>보디빌딩(헬스)</b> {gym.rate_2024}%→{gym.rate_2025}%, <b>달리기</b> {run.rate_2024}%→{run.rate_2025}%. '
                    "규칙적으로 운동하는 사람이 고르는 운동 중 가장 빠르게 컸어요. 남성 짐웨어 브랜드가 노리는 바로 그 운동이에요.</div>", unsafe_allow_html=True)
        left, right = st.columns([1.3, 1], gap="large")
        with left:
            st.markdown("**규칙적으로 운동하는 사람이 하는 운동 (1~3순위 합, %)**")
            fig = go.Figure()
            for _, r in spd.iterrows():
                up = r.rate_2025 > r.rate_2024
                fig.add_trace(go.Scatter(x=[r.rate_2024, r.rate_2025], y=[r.sport, r.sport], mode="lines",
                                         line=dict(color=PRIMARY if up else AXIS, width=3), showlegend=False, hoverinfo="skip"))
            fig.add_trace(go.Scatter(x=spd.rate_2024, y=spd.sport, mode="markers", name="2024",
                                     marker=dict(size=11, color="#b7bfcc", line=dict(color=SURFACE, width=2)),
                                     hovertemplate="%{y} 2024년 %{x:.1f}%<extra></extra>"))
            fig.add_trace(go.Scatter(x=spd.rate_2025, y=spd.sport, mode="markers+text", name="2025",
                                     marker=dict(size=12, color=PRIMARY, line=dict(color=SURFACE, width=2)),
                                     text=[f"{v:.1f}" for v in spd.rate_2025], textposition="middle right",
                                     textfont=dict(color=TEXT, size=11), hovertemplate="%{y} 2025년 %{x:.1f}%<extra></extra>"))
            style(fig, height=420, xtitle="참여율(%)", hover="closest")
            fig.update_xaxes(showgrid=True, gridcolor=GRID, range=[0, 46])
            chart(fig)
        with right:
            st.markdown("**애슬레저 관심의 10년 (검색 지수 합, 3개월 평균)**")
            tot = mon[mon.brand.isin(["젝시믹스", "안다르", "뮬라웨어"])].groupby("month")["index"].sum().rolling(3, min_periods=1).mean()
            gym_b = mon[mon.brand.isin(["본투윈", "HDEX", "압도"])].groupby("month")["index"].sum().rolling(3, min_periods=1).mean()
            fig = go.Figure()
            fig.add_trace(go.Scatter(x=tot.index, y=tot.values, name="여성 중심 애슬레저 3사", mode="lines", line=dict(color=COLOR["안다르"], width=2),
                                     hovertemplate="여성 중심 애슬레저 3사 %{y:.1f}<extra></extra>"))
            fig.add_trace(go.Scatter(x=gym_b.index, y=gym_b.values, name="남성 중심 짐웨어 3사", mode="lines", line=dict(color=COLOR["본투윈"], width=2),
                                     hovertemplate="남성 중심 짐웨어 3사 %{y:.1f}<extra></extra>"))
            style(fig, height=420)
            chart(fig)
        st.caption("출처: 문화체육관광부 국민생활체육조사(2024·2025), 네이버 데이터랩. 걷기·달리기는 2023년과 분류가 달라 이전 해와 직접 비교하지 않았어요. "
                   "복싱·격투기는 따로 집계되지 않아요. 여성 중심 애슬레저는 2019년 레깅스 열풍 이후 정체, 남성 중심 짐웨어는 2022년부터 자리를 넓히고 있어요.")

    # ── 같은 방향으로 모이는 브랜드 ──
    raw = pd.read_csv(ROOT / "data" / "search_trend_long.csv")
    rawb = raw[raw["query"] == "B"].assign(m=lambda x: x.period.str[:7])
    raw = raw[raw["query"] == "A"].assign(m=lambda x: x.period.str[:7])

    def seg_share(seg, b, a, z):
        p = raw[raw.segment == seg].pivot_table(index="m", columns="brand", values="ratio")
        s = p.div(p.sum(axis=1), axis=0) * 100
        return s.loc[a:z, b].mean()

    def disc(b):
        return f"할인 중앙값 {psum.loc[b, 'disc']:.0f}%" if b in psum.index else ""

    def b_share(b, a, z):
        p = rawb[rawb.segment == "전체"].pivot_table(index="m", columns="brand", values="ratio")
        s = p.div(p.sum(axis=1), axis=0) * 100
        return s.loc[a:z, b].mean()

    order_b = ["젝시믹스", "안다르", "HDEX", "본투윈", "압도", "뮬라웨어"]
    C_RUN, C_GEN = C_NEXT, C_WHY
    CONV = [  # (brand, date, axis, 내용) · 출처는 data/brand_moves.csv, events.csv
        ("젝시믹스", "2024-04", "러닝", "RX 러닝 라인"),
        ("안다르", "2024-09", "러닝", "러닝화 '제트플라이'"),
        ("안다르", "2025-08", "러닝", "고강도 러닝 '런부스트'"),
        ("안다르", "2026-04", "러닝", "러닝 신제품 15종"),
        ("본투윈", "2025-09", "러닝", "러닝·트레이닝 라인 'OPEN PACE'"),
        ("본투윈", "2025-10", "러닝", "알바옵틱스 러닝 굿즈"),
        ("본투윈", "2026-08", "러닝", "무신사 HYROX·러닝 세션"),
        ("HDEX", "2026-04", "러닝", "가민 포러너 한정판 번들"),
        ("HDEX", "2026-09", "러닝", "러닝·트레이닝 '슬로우 포크'"),
        ("젝시믹스", "2020-05", "성별", "남성 라인 '젝시믹스 맨즈'"),
        ("안다르", "2020-05", "성별", "첫 남성 라인"),
        ("안다르", "2024-07", "성별", "맨즈 테니스 라인 강화"),
        ("HDEX", "2024-06", "성별", "여성 라인 확대 발표"),
        ("HDEX", "2025-06", "성별", "여성 언더웨어 'HDEX SKIN'"),
        ("본투윈", "2025-10", "성별", "여성 라인 포함 'OFF THE CLOCK'"),
        ("본투윈", "2026-04", "성별", "여성 모델 나띠"),
        ("본투윈", "2026-09", "성별", "남녀 컬렉션 이원화"),
    ]
    cv = pd.DataFrame(CONV, columns=["brand", "date", "axis", "what"])
    n_run_b = cv[cv.axis == "러닝"].brand.nunique()

    st.markdown("### 운동이 바뀌자, 브랜드는 같은 방향으로 모였다")
    st.markdown(f'<div class="insight">{evid("보도")} 여섯 브랜드의 상품 기록을 <b>러닝</b>과 <b>반대 성별로 넓히기</b> 두 갈래로 나눠 시간 위에 찍었어요. '
                f"러닝 라인을 낸 {n_run_b}개 브랜드는 모두 달리기 참여가 커진 <b>2024년 이후</b>에 움직였어요. "
                "반대 성별로 넓히는 움직임은 그보다 이른 2020년, 여성 브랜드의 남성 라인부터 시작해 짐웨어 브랜드의 여성 라인으로 이어졌어요.</div>",
                unsafe_allow_html=True)
    fig = go.Figure()
    fig.add_vrect(x0="2024-01-01", x1="2026-12-31", fillcolor=rgba(C_RUN, 0.07), line_width=0, layer="below")
    fig.add_annotation(x="2026-12-20", y=1.0, yref="paper", xanchor="right", yanchor="bottom", showarrow=False,
                       text=f"달리기 참여 {run.rate_2024}→{run.rate_2025}% · 헬스 {gym.rate_2024}→{gym.rate_2025}% (2024→25)",
                       font=dict(size=11, color=C_RUN))
    for ax, col_, sym, nm, dd in [("성별", C_GEN, "diamond", "반대 성별로 넓히기", "-05"), ("러닝", C_RUN, "circle", "러닝 라인·활동", "-25")]:
        e = cv[cv.axis == ax]
        fig.add_trace(go.Scatter(
            x=pd.to_datetime(e.date + dd), y=e.brand, mode="markers", name=nm,
            marker=dict(symbol=sym, size=14, color=col_, line=dict(color=SURFACE, width=2)),
            customdata=e[["date", "what"]],
            hovertemplate="<b>%{y}</b> · %{customdata[0]}<br>" + nm + ": %{customdata[1]}<extra></extra>"))
    for b_, note in [("압도", "러닝·성별 확장 기록 없음 · 팝업과 협업 드롭 중심"), ("뮬라웨어", "기록 없음 · 2025.1 회생 신청")]:
        fig.add_annotation(x="2020-03-01", y=b_, xanchor="left", showarrow=False, text=note, font=dict(size=11, color=MUTED))
    style(fig, height=340, hover="closest")
    fig.update_yaxes(categoryorder="array", categoryarray=order_b[::-1], showgrid=True, gridcolor=GRID)
    fig.update_xaxes(showgrid=False, dtick="M12", tickformat="%Y", range=["2019-10-01", "2026-12-31"])
    fig.update_layout(legend=dict(orientation="h", y=1.0, x=0, yanchor="bottom"), margin=dict(t=40))
    chart(fig)
    st.caption("출처: 언론 보도·브랜드 발표(데이터·방법 탭의 '브랜드 움직임 원자료'), 문화체육관광부 국민생활체육조사. 점에 마우스를 올리면 내용이 보여요. "
               "기사로 확인한 첫 시점이라, 실제 출시는 조금 더 이를 수 있어요. 2020년의 성별 확장은 이번 운동 변화보다 먼저 시작된 흐름이에요.")

    # ── 무신사 상품 구성 ──
    cat = d.get("musinsa_catalog")
    if cat is not None:
        cat = cat.dropna(subset=["women_view", "men_view"]).copy()
        cat["w_only"] = (cat.total - cat.men_view) / cat.total * 100
        cat["m_only"] = (cat.total - cat.women_view) / cat.total * 100
        cat["uni"] = 100 - cat.w_only - cat.m_only
        cat["run_sh"] = cat.running / cat.total * 100
        cat = cat.sort_values("m_only")
        st.markdown("### 지금 매대에서도 경계가 흐려졌다")
        wmin, wmax = cat[cat.brand.isin(["본투윈", "HDEX"])].w_only.agg(["min", "max"])
        mmin, mmax = cat[cat.brand.isin(["젝시믹스", "안다르"])].m_only.agg(["min", "max"])
        st.markdown(f'<div class="insight">{evid("데이터")} 무신사에서 브랜드 이름으로 검색되는 상품을 성별 필터로 나눠 셌어요(2026.12.1). '
                    f"여성 중심 젝시믹스·안다르도 <b>{mmin:.0f}–{mmax:.0f}%</b>가 남성 전용, 남성 중심 본투윈·HDEX도 <b>{wmin:.0f}–{wmax:.0f}%</b>가 여성 전용 상품이에요. "
                    "고객은 ①에서 본 대로 갈려 있지만, 파는 상품은 이미 서로의 영역으로 넘어가 있어요.</div>", unsafe_allow_html=True)
        left, right = st.columns([1.5, 1], gap="large")
        with left:
            st.markdown("**무신사 상품의 성별 구성 (%)**")
            fig = go.Figure()
            for k, nm, col_, tc in [("w_only", "여성 전용", "#111111", "#ffffff"), ("uni", "남녀 공용", "#d9d9d9", TEXT), ("m_only", "남성 전용", "#7a7a7a", "#ffffff")]:
                fig.add_trace(go.Bar(
                    y=cat.brand, x=cat[k], name=nm, orientation="h",
                    marker=dict(color=col_, line=dict(color=SURFACE, width=2)),
                    text=[f"{v:.0f}%" if v >= 7 else "" for v in cat[k]], textposition="inside", insidetextanchor="middle",
                    textfont=dict(color=tc, size=12),
                    customdata=cat.total, hovertemplate="%{y} " + nm + " %{x:.0f}% (전체 %{customdata}개)<extra></extra>"))
            style(fig, height=300, hover="closest")
            fig.update_layout(barmode="stack", legend=dict(orientation="h", y=1.0, x=0, yanchor="bottom", traceorder="normal"), bargap=0.35)
            fig.update_xaxes(range=[0, 100], ticksuffix="%", showgrid=False)
            chart(fig)
        with right:
            st.markdown("**'러닝'으로 함께 검색되는 상품 비중**")
            rs = cat.sort_values("run_sh")
            fig = go.Figure(go.Bar(
                y=rs.brand, x=rs.run_sh, orientation="h",
                marker=dict(color=[C_RUN if b_ == rs.brand.iloc[-1] else rgba(C_RUN, 0.55) for b_ in rs.brand], line=dict(color=SURFACE, width=2)),
                text=[f"{v:.0f}% · {int(n)}개" for v, n in zip(rs.run_sh, rs.running)], textposition="outside",
                textfont=dict(color=TEXT, size=12), hovertemplate="%{y} %{x:.0f}%<extra></extra>"))
            style(fig, height=300, hover="closest")
            fig.update_layout(bargap=0.45)
            fig.update_xaxes(range=[0, rs.run_sh.max() * 1.6], ticksuffix="%", showgrid=False)
            chart(fig)
        st.caption("출처: 무신사 검색 결과 수(키워드 = 브랜드명, 2026.12.1). 여성 전용 = 전체 − 남성 필터, 남성 전용 = 전체 − 여성 필터, 공용 = 나머지. "
                   "러닝 비중 = '브랜드명 러닝' 검색 결과 ÷ 전체로, 태그로 걸린 상품도 섞여 있어 정확한 러닝 라인 수가 아니라 '러닝으로 찾을 수 있는 상품'의 규모예요. "
                   "압도(상시 판매 13개)와 뮬라웨어(무신사 판매 없음)는 표본이 없어 뺐어요.")

    # ── 같은 방향, 다른 무기 (브랜드 카드) ──
    st.markdown("### 브랜드별 기록: 어디로, 어떻게 움직였나")
    st.markdown(f'<div class="insight">{evid("보도")} 움직임 기록과 {evid("데이터")} 가격·검색 몫을 브랜드별로 모았어요. '
                "같은 러닝으로 가도 가는 방식과 가격은 브랜드마다 달라요. 지향점은 기록에서 읽은 해석이에요.</div>", unsafe_allow_html=True)
    MOVES = [
        ("젝시믹스", "가격과 해외로 넓게", "종목·나라를 넓히는 확장형",
         "일본 법인(2019.10) → 남성 라인(2020.5) → 골프 라인(2022.5) → 중국 공급계약·인천공항 면세점(2023.12) → RX 러닝(2024.4) → 인도네시아 1호점(2026.6)",
         "레깅스 한 종목에서 남성·골프·러닝으로, 한국에서 아시아로 판을 넓혀요. 무신사 상품 2,122개로 6개 중 가장 많아요.",
         f"{disc('젝시믹스')} · 가성비 쪽",
         f"남성 검색 몫 {seg_share('남성', '젝시믹스', '2024-01', '2024-12'):.0f}% → {seg_share('남성', '젝시믹스', '2026-04', '2026-10'):.0f}%"),
        ("안다르", "일본과 러닝에 가장 바쁘게", "남성·러닝·일본을 함께 미는 확장형",
         "남성 라인(2020.5) → 오사카 팝업(2024.2) → 맨즈 테니스(2024.7) → 러닝화(2024.9) → 이세탄 신주쿠(2025.2) → 해외 월 35억(2025.7) → 런부스트(2025.8) → 미국 브랜드(2025.9) → 러닝 15종(2026.4) → 안다르재팬(2026.6)",
         "여성 요가복에서 출발해 남성과 러닝으로 넓히고, 해외는 일본을 먼저 공략해요. 러닝으로 검색되는 상품 비중이 4개 중 가장 높아요.",
         f"{disc('안다르')} · 정가 쪽",
         f"남성 {seg_share('남성', '안다르', '2024-01', '2024-12'):.0f}% → {seg_share('남성', '안다르', '2026-04', '2026-10'):.0f}%, "
         f"여성 {seg_share('여성', '안다르', '2024-01', '2024-12'):.0f}% → {seg_share('여성', '안다르', '2026-04', '2026-10'):.0f}%로 남녀 모두 커짐"),
        ("HDEX", "할인과 매장으로", "남성 기본템에서 여성·러닝·플래그십으로",
         "김종국 모델(2022.6) → 더현대 서울(2023.2) → 신세계 강남(2024.3) → 여성 라인 확대(2024.6) → 플래그십 '힘도산'(2024.9) → HDEX SKIN(2025.6) → 홍대 플래그십(2025.12) → 가민 러닝 번들(2026.4) → 슬로우 포크(2026.9)",
         "유명인과 백화점으로 알린 뒤 여성 라인과 러닝으로 넓히고, 플래그십으로 브랜드 공간을 만들어요. 상품의 41%가 여성 전용이에요.",
         f"{disc('HDEX')} · 가장 많이 깎는 가성비",
         f"남성 {seg_share('남성', 'HDEX', '2024-01', '2024-12'):.0f}% → {seg_share('남성', 'HDEX', '2026-04', '2026-10'):.0f}% · 여성 {seg_share('여성', 'HDEX', '2024-01', '2024-12'):.1f}% → {seg_share('여성', 'HDEX', '2026-04', '2026-10'):.1f}%로 여성 쪽 반응은 아직"),
        ("본투윈", "문화와 커뮤니티로", "격투기 남성 문화에서 러닝·여성으로",
         "센텀 팝업 2.5억(2024.8) → OPEN PACE 러닝 라인(2025.9) → 매장 3곳(2025.9–12) → 김동현 모델·OFF THE CLOCK(2025.10) → 나띠 모델(2026.4) → HYROX·러닝 세션(2026.8) → 골드짐 콜라보(2026.8) → 남녀 이원화(2026.9)",
         "옷보다 운동하는 사람의 태도를 팔아요. 러닝도 라인보다 세션·콜라보 같은 경험으로 들어가고, 여성 모델과 컬렉션 분리로 고객을 넓히려 해요.",
         f"{disc('본투윈')} · 정가 쪽",
         f"여성 검색 몫 {seg_share('여성', '본투윈', '2024-01', '2024-12'):.1f}% → {seg_share('여성', '본투윈', '2026-04', '2026-10'):.1f}%로 아직 변화 없음 · 이원화는 2026.9라 지켜볼 단계"),
        ("압도", "창업자 서사와 '사건'으로", "팝업 오픈런과 협업 드롭",
         "보디빌더 김건우 대표가 부산에서 설립 → 신세계 센텀시티 팝업, 오픈런(2025.3) → LF 리복 한정판·더현대대구 팝업(2025.10) → 블랙컴뱃 무신사 단독 드롭",
         "상시 매장보다 팝업 오픈런, 큰 브랜드와의 협업처럼 '사건'을 만들어 팬을 모아요. 러닝·성별 확장보다 정체성을 지키는 쪽이에요.",
         "단독 드롭·팝업 중심 · 무신사 상시 판매 13개",
         f"짐웨어 3사 안에서의 몫 {b_share('압도', '2024-01', '2024-12'):.1f}% → {b_share('압도', '2026-04', '2026-10'):.1f}%로 약 4배 · 센텀 팝업 달 검색이 전달의 약 3배"),
        ("뮬라웨어", "매장으로 키우다 멈춤", "확장의 비용을 보여 준 사례",
         "이하늬 모델(2019.2) → 120억 원 투자(2020.1) → 단독 매장 38곳(2022.8) → 자사몰 월 40억(2022.10) → 완전자본잠식(2023) → 회생 신청(2025.1) → 회생절차 폐지(2026.6)",
         "새 종목·해외 대신 매장과 모델로 키웠지만, 판관비가 매출의 59–67%에 이르며 멈췄어요. 넓히는 속도보다 버티는 구조가 먼저라는 반례예요.",
         "자사몰·백화점 단독 매장 중심",
         f"여성 검색 몫 {seg_share('여성', '뮬라웨어', '2024-01', '2024-12'):.0f}% → {seg_share('여성', '뮬라웨어', '2026-04', '2026-10'):.0f}%"),
    ]
    for row in [MOVES[:3], MOVES[3:]]:
        cols = st.columns(3, gap="medium")
        for col, (b_, weapon, head, rec, read, price, react) in zip(cols, row):
            col.markdown(
                f'<div class="trend" style="border-top:3px solid {COLOR[b_]}">'
                f'<div class="what" style="color:{COLOR[b_]};font-weight:700">방식 · {weapon}</div>'
                f'<h5>{b_} · {head}</h5>'
                f'<dl><dt>{evid("보도")}움직임</dt><dd>{rec}</dd>'
                f'<dt>해석 · 지향점</dt><dd>{read}</dd>'
                f'<dt>{evid("데이터")}가격·채널</dt><dd>{price}</dd>'
                f'<dt>{evid("데이터")}검색 몫 (2024 → 2026.4–10)</dt><dd>{react}</dd></dl></div>',
                unsafe_allow_html=True)
        st.write("")
    st.caption("할인 중앙값은 무신사 상품 기준(2026.11.25). 검색 몫 = 같은 성별 안에서 5개 브랜드(본투윈·젝시믹스·안다르·뮬라웨어·HDEX) 검색 지수 합 대비 그 브랜드의 비중(네이버 데이터랩). 압도는 짐웨어 3사(본투윈·HDEX·압도) 안에서의 비중. "
               "검색 몫은 관심의 몫이지 매출이 아니고, 움직임의 결과라기보다 같은 시기에 함께 나타난 변화예요. 움직임은 언론 보도 기준이라 기사로 나오지 않은 활동은 빠져 있을 수 있어요.")

    with st.expander("전체 움직임 타임라인 보기 (상품·콜라보·매장·해외·모델)"):
        ACT_TYPES = ["상품라인", "콜라보", "매장·채널", "해외진출", "모델·마케팅"]
        evr = pd.concat([d["events"], d["brand_moves"]], ignore_index=True) if d.get("brand_moves") is not None else d["events"].copy()
        evr = evr.drop_duplicates(subset=["brand", "date", "description"])
        evr = evr[evr.event_type.isin(ACT_TYPES) & evr.date.astype(str).str.match(r"^\d{4}-\d{2}$")]
        evr = evr[evr.date >= "2019-01"]
        fig = go.Figure()
        for t in ACT_TYPES:
            e = evr[evr.event_type == t]
            if e.empty:
                continue
            fig.add_trace(go.Scatter(
                x=pd.to_datetime(e.date + "-15"), y=e.brand, mode="markers", name=t,
                marker=dict(symbol=EVENT_SYMBOL[t], size=13, color=[COLOR[b_] for b_ in e.brand], line=dict(color=SURFACE, width=1.5)),
                customdata=e[["date", "description"]],
                hovertemplate="<b>%{y}</b> · %{customdata[0]}<br>" + t + ": %{customdata[1]}<extra></extra>"))
        style(fig, height=330, hover="closest")
        fig.update_yaxes(categoryorder="array", categoryarray=order_b[::-1], showgrid=True, gridcolor=GRID)
        fig.update_xaxes(showgrid=False, dtick="M12", tickformat="%Y")
        fig.update_layout(showlegend=False)
        chart(fig)
        st.caption(f"점 색 = 브랜드, 점 모양 = 움직임 종류(● 상품라인 · ◆ 콜라보 · ■ 매장 · ⬢ 해외 · ▲ 모델). 월까지 확인된 2019년 이후 기록 {len(evr)}건.")

    # ── 결론 (발표 마무리와 같은 내용, 크게) ──
    st.markdown("""<style>
.fin { background:#fff; color:#000; border-top:2px solid #000; padding:22px 0 8px; margin:32px 0 8px; }
.fin .ey { color:#ff6a00; font-weight:800; font-size:.85rem; letter-spacing:.04em; }
.fin h3 { color:#000 !important; font-size:1.75rem; font-weight:800; letter-spacing:-.03em; line-height:1.3; margin:4px 0 6px; padding:0; }
.fin .lead { color:#777; font-size:.9rem; margin-bottom:18px; }
.fin .g3 { display:grid; grid-template-columns:repeat(3,1fr); gap:0; border-top:1px solid #e5e5e5; border-bottom:1px solid #e5e5e5; }
.fin .cd { background:#fff; padding:18px 20px 20px; border-right:1px solid #f0f0f0; }
.fin .cd:last-child { border-right:0; }
.fin .cd .no { color:#0078ff; font-weight:800; font-size:1.35rem; line-height:1; }
.fin .cd .tt { color:#000; font-weight:800; font-size:1.05rem; letter-spacing:-.02em; margin:8px 0 6px; line-height:1.35; }
.fin .cd .tx { color:#555; font-size:.85rem; line-height:1.6; }
.fin .nx { margin-top:26px; background:#f5f5f5; padding:22px 24px 20px; }
.fin .nx .tag { color:#0078ff; font-weight:800; font-size:.85rem; letter-spacing:.02em; }
.fin .nx .tag span { color:#777; font-weight:600; margin-left:10px; letter-spacing:0; }
.fin .nx h4 { color:#000 !important; font-size:1.45rem; font-weight:800; letter-spacing:-.03em; margin:4px 0 14px; padding:0; }
.fin .fl { display:grid; grid-template-columns:1fr 32px 1fr 44px 1.3fr; align-items:stretch; }
.fin .bx { background:#fff; border:1px solid #e5e5e5; padding:14px 18px; }
.fin .bx .k { color:#777; font-size:.78rem; font-weight:700; }
.fin .bx .v { color:#000; font-size:1.3rem; font-weight:800; letter-spacing:-.02em; margin-top:2px; }
.fin .bx .n { color:#777; font-size:.86rem; margin-top:4px; }
.fin .bx .n b { color:#000; }
.fin .bx.hy { background:#000; border-color:#000; }
.fin .bx.hy .k, .fin .bx.hy .n { color:#bbb; }
.fin .bx.hy .v { color:#fff; }
.fin .op { display:flex; align-items:center; justify-content:center; font-size:1.4rem; font-weight:800; color:#999; }
.fin .op.ar { color:#0078ff; }
.fin .say { color:#222; font-size:.98rem; line-height:1.65; margin-top:14px; letter-spacing:-.01em; }
.fin .say b { color:#000; }
.fin .note { color:#888; font-size:.78rem; margin-top:8px; }
@media (max-width: 900px) {
  .fin h3 { font-size:1.4rem; }
  .fin .g3 { grid-template-columns:1fr; }
  .fin .cd { border-right:0; border-bottom:1px solid #f0f0f0; }
  .fin .fl { grid-template-columns:1fr; }
  .fin .op { padding:6px 0; }
  .fin .op.ar { transform:rotate(90deg); }
  .fin .nx .tag span { display:block; margin:4px 0 0; }
}
</style>""", unsafe_allow_html=True)
    st.markdown(
        f"""<div class="fin">
<div class="ey">③ 정리</div>
<h3>브랜드는 사람들이 몰리는 운동을 따라 모인다</h3>
<div class="lead">위 데이터와 보도를 엮은 정리예요. 어느 브랜드가 이길지는 아직 데이터로 판단할 수 없어, 다음에 볼 숫자를 함께 적었어요.</div>
<div class="g3">
<div class="cd"><div class="no">1</div><div class="tt">운동이 먼저, 브랜드가 뒤따랐다</div><div class="tx">헬스(14.6→17.5%)와 달리기(4.8→7.7%)가 가장 빨리 컸고, 러닝 라인을 낸 {n_run_b}개 브랜드는 모두 그 뒤인 2024년 이후에 움직였어요. 반대 성별로 넓히는 흐름은 2020년부터 이어진 별개의 흐름이에요.</div></div>
<div class="cd"><div class="no">2</div><div class="tt">같은 곳으로 가도 가격 길은 그대로</div><div class="tx">러닝으로 모인 4개 중 안다르·본투윈은 할인 10%의 정가 쪽, 젝시믹스·HDEX는 32–34% 할인 쪽이에요(무신사 2026.11.25). ②에서 본 차이가 그대로 이어져요.</div></div>
<div class="cd"><div class="no">3</div><div class="tt">다음에 볼 숫자</div><div class="tx">본투윈·HDEX의 여성 검색 몫(남녀 이원화·여성 라인 이후), 안다르의 해외 매출, 러닝으로 검색되는 상품 수의 변화. 뮬라웨어처럼 넓히는 비용을 버틸 수 있는지도 함께 봐야 해요.</div></div>
</div>
<div class="nx">
<div class="tag">4 · 다음 운동<span>문화체육관광부 국민생활체육조사 2024→2025</span></div>
<h4>헬스 + 달리기 → 하이록스 계열 하이브리드</h4>
<div class="fl">
<div class="bx"><div class="k">웨이트</div><div class="v">헬스</div><div class="n">14.6% → <b>17.5%</b></div></div>
<div class="op">+</div>
<div class="bx"><div class="k">유산소</div><div class="v">달리기</div><div class="n">4.8% → <b>7.7%</b></div></div>
<div class="op ar">→</div>
<div class="bx hy"><div class="k">둘을 한 경기에 쓰는 다음 운동</div><div class="v">하이록스 계열 하이브리드</div><div class="n">본투윈 · 무신사 HYROX·러닝 세션 (2026.8)</div></div>
</div>
<div class="say">웨이트와 유산소가 둘 중 하나가 아니라 <b>함께</b> 컸어요. 그래서 브랜드가 따라갈 다음 운동은 <b>둘을 한 경기에 쓰는 하이록스 계열의 하이브리드</b>일 수 있어요. 본투윈은 이미 무신사와 HYROX·러닝 세션을 열었어요(2026.8).</div>
<div class="note">하이브리드 운동 인구는 이 데이터에 없어서, 이 항목은 확인된 사실이 아니라 해석이에요.</div>
</div>
</div>""", unsafe_allow_html=True)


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
    kpi(k1, "주 고객", tilt_label(b), f"남성 점유율 {seg.loc[b, '남성']:.0f}% · 여성 {seg.loc[b, '여성']:.0f}%")
    kpi(k2, "검색 관심 (전년 대비)", f"{yoy(b):+.0f}%", "최근 12개월 평균")
    if b in psum.index:
        kpi(k3, "무신사 판매가 중앙값", f"{psum.loc[b, 'sale'] / 10000:.1f}만 원", f"할인 중앙값 {psum.loc[b, 'disc']:.0f}% · {psum.loc[b, 'n']}개 상품")
    else:
        kpi(k3, "무신사 판매가 중앙값", "—", "무신사 상품 없음")
    rb = rev[rev.brand == b].sort_values("year")
    if len(rb):
        kpi(k4, f"매출 ({int(rb.year.iloc[-1])})", f"{rb['revenue_억원'].iloc[-1]:,.0f}억", "공시·기사 기준")
    else:
        kpi(k4, "매출", "비공개", "비상장")

    if story is not None:
        r = story.set_index("brand").loc[b]
        st.markdown(f'<div class="insight"><b>{r.archetype}</b> · 대표상품 <b>{r.hero_product}</b> ({r.hero_evidence})<br>'
                    f'{r.identity}. 성장 방식: {r.growth}.<br><b>기회</b> {r.opportunity} · <b>위험</b> {r.risk}</div>', unsafe_allow_html=True)
    st.write("")
    left, right = st.columns([1.6, 1], gap="large")
    with left:
        s = mon[mon.brand == b].copy()
        s["index"] = s["index"] / s["index"].max() * 100
        s["sm"] = s["index"].rolling(3, min_periods=1).mean()
        first = s[s["index"] > 1].month.min()
        s = s[s.month >= first]
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=s.month, y=s["index"], mode="lines", line=dict(color=c, width=1), opacity=0.35,
                                 name="월별", hovertemplate="%{x} %{y:.1f}<extra></extra>"))
        fig.add_trace(go.Scatter(x=s.month, y=s.sm, mode="lines", line=dict(color=c, width=2.5), name="3개월 평균",
                                 fill="tozeroy", fillcolor=rgba(c, 0.10),
                                 hovertemplate="%{x} 3개월 평균 %{y:.1f}<extra></extra>"))
        evb = d["events"][(d["events"].brand == b)].dropna(subset=["month"]).merge(s[["month", "sm"]], on="month", how="left")
        evb = evb.dropna(subset=["sm"])
        if len(evb):
            fig.add_trace(go.Scatter(x=evb.month, y=evb.sm, mode="markers", showlegend=False,
                                     marker=dict(size=12, color=c, symbol=[EVENT_SYMBOL[t] for t in evb.event_type],
                                                 line=dict(color=SURFACE, width=2)),
                                     customdata=evb[["event_type", "description"]],
                                     hovertemplate="%{customdata[0]}: %{customdata[1]}<extra></extra>"))
        style(fig, height=380, ytitle="검색 지수 (브랜드 최고=100)", hover="closest")
        chart(fig)
    with right:
        items = d["events"][d["events"].brand == b].sort_values("date", ascending=False)
        st.markdown(f"**타임라인** · {len(items)}건")
        html = "".join(
            f'<div class="it" style="--c:{c}"><span class="d">{r.date if pd.notna(r.date) else "날짜 미상"}</span>'
            f'<span class="t">{r.event_type}</span><br>{r.description} <a href="{r.source}" target="_blank" style="color:{MUTED};font-size:.75rem">출처</a></div>'
            for r in items.itertuples())
        st.markdown(f'<div class="tl">{html}</div>', unsafe_allow_html=True)

# ── 데이터·방법 ──────────────────────────────────────
with T["데이터·방법"]:
    st.markdown("### 데이터와 방법")
    st.markdown(
        f"""
| 데이터 | 출처 | 기간·규모 | 쓰임 |
|---|---|---|---|
| 검색어 트렌드 | 네이버 데이터랩 | 2016.01–2026.10 월별, 성별·연령 4구간 | 고객층, 검색 점유율, 계절성, 이벤트 효과 |
| 주간 검색 | 네이버 데이터랩 | 2025.01–2026.10 | 김동현 모델 사례 |
| 상품 가격 | 무신사 브랜드 상품 목록 | 2026.11.25, {len(pr)}개 상품 | 가격·할인 포지셔닝 |
| 매출 | 공시 인용 기사, 증권사 리포트 | 2018–2025, 3개 브랜드 | 성장 규모, 검색 지수 검증 |
| 이벤트 | 언론 기사, 기업정보 | {len(d['events'])}건 (월까지 확인된 {n_eff}건으로 효과 계산) | 어떻게 컸나 |
| 운동 참여 | 문체부 국민생활체육조사 | 2019–2025 | 시장 배경 |
| 브랜드 움직임 | 언론 보도·브랜드 발표 | 2019–2026, {len(d['brand_moves']) if d.get('brand_moves') is not None else 0}건 추가 | 다음은 어디로(러닝·성별 확장) |
| 상품 구성 | 무신사 검색 결과 수(성별 필터) | 2026.12.1, 4개 브랜드 | 다음은 어디로(성별·러닝 상품 비중) |

**근거 표기**
- 화면의 꼬리표는 근거의 종류예요. **데이터**는 우리가 모은 수치로 계산한 것, **보도**는 회사 발표·기사 인용, **가설**은 데이터와 시장 흐름을 엮은 해석이에요.
- ③의 '해석·지향점'과 '정리'는 날짜가 있는 움직임 기록에서 읽은 해석이에요. 어느 브랜드가 이길지에 대한 예측은 하지 않았어요.

**검증과 한계**
- **검색 지수는 상대값이에요.** 실제 검색 횟수가 아니라 조회 안에서 최고값을 100으로 놓은 값이에요. 5개씩 나눠 조회했고, 압도는 HDEX를 공통 기준으로 같은 척도에 옮겼어요.
- **검색이 매출을 대변하는지 확인했어요.** 매출이 공개된 3개 브랜드의 연평균 검색 지수와 연매출의 상관은 {r_all:.2f}예요. 다만 이는 브랜드 크기 차이가 만든 부분이 크고, 브랜드 안에서 해마다의 증감끼리는 0.33으로 약해요. 그래서 검색은 '관심'의 지표로만 썼어요.
- **이벤트 효과는 평소 변동과 비교했어요.** 계절성을 걷어낸 뒤 전후 3개월 변화를 구하고, 같은 계산을 모든 달에 해서 얻은 10–90 백분위(평소 범위)를 벗어났는지 봤어요. 인과가 아니라 동반된 변화예요. 사건 {len(d['events'])}건 중 {len(d['events']) - n_eff}건은 계산에서 뺐어요: 데이터(2016년~)보다 앞선 창업 3건, 한 시점이 아닌 기간 사건 3건, 날짜를 모르는 압도 2건, 출시 달을 확인하지 못한 젝시믹스 360N 1건.
- 검색어: 본투윈(본투윈, borntowin) · 젝시믹스(젝시믹스, xexymix) · 안다르(안다르, andar) · 뮬라웨어(뮬라웨어, 뮬라 레깅스) · HDEX(HDEX, 에이치덱스) · 압도(압도 짐웨어·반팔·후드·브랜드). '안다르', '압도'처럼 일반 단어와 겹치는 이름은 다른 뜻의 검색이 섞였을 수 있어요.
- 고객층은 네이버 검색 이용자 기준이라 무신사·인스타그램 안의 관심은 잡히지 않아요. 가격은 하루치 표본이에요.
- **브랜드 움직임은 기사로 확인한 것만** 담았어요. 기사로 못 찾았다고 그 활동이 없다는 뜻은 아니에요. 무신사 상품 수는 검색 결과 수라 태그로 걸린 상품이 섞일 수 있어요. 뮬라웨어는 무신사에서 판매한 적이 없어 상품 구성에서 뺐어요.
- 로고와 상품 사진은 각 브랜드의 상표·저작물이며, 학습·포트폴리오 목적의 식별 용도로만 사용했어요.
"""
    )
    with st.expander("매출 원자료"):
        st.dataframe(rev, width="stretch", hide_index=True,
                     column_config={"source": st.column_config.LinkColumn("출처")})
    if d.get("brand_moves") is not None:
        with st.expander("브랜드 움직임 원자료 (③)"):
            st.dataframe(d["brand_moves"], width="stretch", hide_index=True,
                         column_config={"source": st.column_config.LinkColumn("출처")})
    if d.get("musinsa_catalog") is not None:
        with st.expander("무신사 상품 구성 원자료 (③)"):
            st.dataframe(d["musinsa_catalog"], width="stretch", hide_index=True)
    with st.expander("이벤트 원자료"):
        st.dataframe(d["events"][["brand", "date", "event_type", "description", "source"]], width="stretch",
                     hide_index=True, column_config={"source": st.column_config.LinkColumn("출처")})
    if eff is not None:
        with st.expander("이벤트 효과 계산 결과"):
            st.dataframe(eff, width="stretch", hide_index=True)
    if pr is not None:
        with st.expander("무신사 상품 원자료"):
            st.dataframe(pr, width="stretch", hide_index=True)

st.markdown('<div class="foot">대한민국 웰니스 브랜드 6 심층 비교 · 산업데이터 시각화 개인 프로젝트 · 공개 데이터 기반, 2026.11 작성</div>',
            unsafe_allow_html=True)
