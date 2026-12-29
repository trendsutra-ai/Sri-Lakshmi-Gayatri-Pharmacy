import streamlit as st
import requests
import pandas as pd
import base64
import io
import os
import json
import html
import hashlib
import threading
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo
from PIL import Image
import streamlit.components.v1 as components

# Set browser tab title and favicon before any Streamlit UI calls.
_favicon_path = next((x for x in ("transperent.png", "transparent.png", "logo.png", "logo.jpg", "logo.jpeg", "logo.webp") if os.path.isfile(x)), None)
st.set_page_config(page_title="Lakshmi Gayatri Hospital | Medicals", page_icon=_favicon_path or "🏥", layout="wide", initial_sidebar_state="collapsed")
# -----------------------------------------------------------------------------
# 1. PAGE CONFIG & TIMEZONE
# -----------------------------------------------------------------------------
IST = ZoneInfo("Asia/Kolkata")

def today_ist() -> date:
    return datetime.now(IST).date()

def now_ist_str() -> str:
    return datetime.now(IST).strftime("%Y-%m-%d %H:%M:%S")

def normalize_iso_date(d_val) -> str:
    """Converts DD/MM/YYYY, DD-MM-YYYY, or YYYY-MM-DD into YYYY-MM-DD for reliable comparison."""
    if not d_val:
        return ""
    if isinstance(d_val, datetime):
        return d_val.date().strftime("%Y-%m-%d")
    if isinstance(d_val, date):
        return d_val.strftime("%Y-%m-%d")
    s = str(d_val).strip()
    if len(s) >= 10 and s[4] in ("-", "/") and s[7] in ("-", "/"):
        parts = s[:10].replace("/", "-").split("-")
        if len(parts) == 3 and len(parts[0]) == 4:
            return f"{parts[0]}-{parts[1].zfill(2)}-{parts[2].zfill(2)}"
    if len(s) >= 10 and s[2] in ("/", "-") and s[5] in ("/", "-"):
        parts = s[:10].replace("-", "/").split("/")
        if len(parts) == 3 and len(parts[2]) == 4:
            return f"{parts[2]}-{parts[1].zfill(2)}-{parts[0].zfill(2)}"
    return s

def format_ddmmyyyy(d_val) -> str:
    """Formats any date string into DD/MM/YYYY (e.g., 24/12/2026)."""
    iso = normalize_iso_date(d_val)
    if len(iso) >= 10 and iso[4] == "-" and iso[7] == "-":
        parts = iso[:10].split("-")
        return f"{parts[2]}/{parts[1]}/{parts[0]}"
    return str(d_val or "").strip()

_LOGO_CANDIDATES = [
    "transperent.png", "transparent.png",
    "logo.png", "logo.jpg", "logo.jpeg", "logo.webp",
]

# -----------------------------------------------------------------------------
# DEFAULT MEDICINES LIST (Alphabetical A-Z — Add new pharmacy medicines here)
# -----------------------------------------------------------------------------
DEFAULT_MEDICINES = [
    "Oint, Abonil Lotion",
    "Tab, Aceful-P",
    "Tab, Acerus-P",
    "Tab, Acerut-SP",
    "Tab, Aciron 400",
    "Tab, Aciron 800",
    "Tab, Aldosmin 500 mg",
    "Tab, Allegra 180",
    "Syp, Alvect",
    "Tab, Alzil 5",
    "Tab, Amaryl MV 2",
    "Inj, Amiza-250",
    "Inj, Amiza-500",
    "Tab, Amlokind 5",
    "Tab, Amlokind-AT",
    "Tab, Amlot 2.5",
    "Tab, Amlot 5",
    "Tab, Amlot-AT",
    "Tab, Amoxirut-CV 625 LB",
    "Tab, Apixaban Eliquis 2.5 mg",
    "Syp, Aristozyme Liquid",
    "Syp, Ascoril D Plus",
    "Tab, Atim-800",
    "Tab, Ativan 1",
    "Tab, Atorcam 10",
    "Tab, Atorcam 20",
    "Tab, Atorcam 40",
    "Inj, Avil",
    "Tab, Azilstate 40",
    "Tab, Azulix DM 10/2/500",
    "Syp, Bayer's Tonic",
    "Tab, Benadon 40",
    "Tab, Benzonatate",
    "Cap, Betacap TR 20",
    "Cap, Betacap TR 40",
    "Cap, Betacap TR 80",
    "Syp, Betonin AST",
    "Syp, Bi-Lin",
    "Tab, Bilastic-M",
    "Syp, Biltip Pregabalin Suspension",
    "Syp, Broconex",
    "Syp, Broncuvex",
    "Syp, Broxwer LS",
    "Neb, Budecort 0.5",
    "Neb, Budemide 0.5",
    "Inj, Buscogast",
    "Tab, Calcimax Total",
    "Tab, Calcirut-K27",
    "Tab, Calimac",
    "Tab, Calimax Total",
    "Tab, Cam-D3 60000 IU",
    "Syp, Camvit",
    "Oint, Candid-B Cream",
    "Oint, Candid-V Gel",
    "Tab, Caripill",
    "Syp, Caripill Syrup",
    "Tab, Cefiza 200 LB",
    "Syp, Cefiza Dry Syrup",
    "Tab, Cefob 250",
    "Inj, Cefom-S",
    "Inj, Ceftriaxone 1 g",
    "Inj, Ceftriaxone 500 mg",
    "Tab, Ceftru 200",
    "Syp, Ceftru DS Dry Syrup",
    "Tab, Ceftru-CV",
    "Tab, Cetina-100 DT",
    "Tab, Ciliron-10",
    "Tab, Cilostaz 50",
    "Tab, Cilron 10",
    "Cap, Cintodac",
    "Tab, Cirrosam 400",
    "Tab, Citicoline / Citicam-Plus",
    "Sol, Citulose Lotion P",
    "Syp, Civraft",
    "Tab, Clarbest 250",
    "Tab, Claribest-250",
    "Tab, Clonotril 0.25",
    "Tab, Clonotril 0.5",
    "Tab, Clopitab",
    "Tab, Clopitab A150",
    "Tab, Clopitab A75",
    "Tab, Clopitab-CV 20",
    "Syp, Codistar DC",
    "Syp, Cofar A",
    "Syp, Cofar B",
    "Cap, Coloprime 500",
    "Tab, Combutol 1000",
    "Tab, Combutol 600",
    "Syp, Corex DX",
    "Inj, Cort-S 100 mg",
    "Syp, Cremaffin",
    "Syp, Cremaffin Plus",
    "Tab, CremaLax 10",
    "Tab, Crevast 10",
    "Tab, Ctdone-6.25",
    "Syp, Cyclopam Suspension",
    "Tab, Daflon 500 mg",
    "Tab, Dapacam 10",
    "Tab, Dapacam 5",
    "Tab, Dapacam-V 10/100 SR",
    "Tab, Dapajust GM 2",
    "Tab, Dapawise-V 10/100",
    "Tab, Davical-CT",
    "Oint, Debridace",
    "Tab, Defrut 6",
    "Oint, Dewax Ear Drops",
    "Inj, Dexona",
    "Tab, Digene",
    "Syp, Disodium Hydrogen Citrate (Citralka)",
    "Tab, Dolo 650",
    "Tab, Doxcise-LB",
    "Syp, Dropizin SF",
    "Tab, Dulcoflex",
    "Neb, Duolin 3",
    "Syp, Duphalac",
    "Inj, Dypains-AQ",
    "Tab, Dytor 10",
    "Tab, Dytor 20",
    "Tab, Dytor 5",
    "Tab, Dytor Plus 10",
    "Tab, Dytor Plus 5",
    "Cap, Ecosprin AV 75",
    "Cap, Ecosprin Gold",
    "Tab, Efcon 150",
    "Tab, Empa-ORC-LN",
    "Tab, Empamon-M 12.5/500",
    "Tab, Emparon 10",
    "Tab, Emparon 25",
    "Tab, Emparon-M 12.5/500",
    "Tab, Encorate Chrono 500",
    "Syp, Enzypep Plus",
    "Tab, Eofiz",
    "Tab, Epraz 40",
    "Cap, Epraz RD",
    "Tab, Esorut 40",
    "Tab, Esperal",
    "Syp, Febrex Plus",
    "Tab, Febucam 40",
    "Tab, FEM Plus",
    "Syp, Fepanil 500",
    "Syp, Flexon Suspension",
    "Tab, Flexura D",
    "Tab, Fluvir",
    "Tab, Folvite 5",
    "Cap, Foracort Rotacaps 200",
    "Tab, Forbet",
    "Tab, Forecox",
    "Oint, Fungimac Dusting Powder",
    "Tab, Gabapin NT 200",
    "Syp, Gaviscon Double Action",
    "Tab, Gemer M1",
    "Tab, Gemer M2",
    "Tab, Gemer P2",
    "Tab, Gemer Sita IR",
    "Tab, Ginrut",
    "Tab, Glizest-M",
    "Tab, Glizest-M 40/500",
    "Tab, Glucim-M1",
    "Tab, Glucim-M2",
    "Tab, Glucim-M3 Forte",
    "Tab, Glucim-P1",
    "Tab, Glucim-P2",
    "Tab, Glucim-V 2/0.2",
    "Tab, Glycomet 250",
    "Tab, Glycomet-GP 0.5",
    "Tab, Glycomet-GP 1",
    "Tab, Glycomet-GP 2",
    "Tab, Glycomet-GP Forte",
    "Tab, Glycomet-M2 Forte",
    "Tab, Glycomet-M3 Forte",
    "Tab, Glycomet-V 2/0.2",
    "Tab, Glynase-MF",
    "Tab, Grenil",
    "Tab, Happi 20",
    "Tab, Happi-D",
    "Tab, HCQS 200",
    "Syp, HepaMerz OA",
    "Syp, Himcocid",
    "Tab, Histac 150",
    "Tab, Hyponat-O 15",
    "Tab, I Fem Plus",
    "Tab, Iromac-FM",
    "Tab, Iromac-XT",
    "Tab, Istamet 50/500",
    "Tab, Istamet G-IR 50/1000/2",
    "Tab, Istamet-G-IR 50/1000/1",
    "Tab, Istamet-G-IR 50/500/1",
    "Tab, Istamet-G-IR 50/500/2",
    "Tab, Istavel 100 mg",
    "Tab, Istavel 50 mg",
    "Tab, Ivabrad 7.5",
    "Syp, K-Cit",
    "Oint, Kenacort 0.1%",
    "Tab, Ketorol-DT",
    "Tab, L Montus",
    "Tab, L-Cin 500",
    "Sol, Lactulose Solution",
    "Tab, Lasilactone 50",
    "Inj, Lasix / Furosemide",
    "Tab, Lemcee-C 500",
    "Tab, Levetex 1000",
    "Tab, Levetex-500",
    "Tab, Levex 500",
    "Neb, Levolin 0.63",
    "Tab, Lingalite 5",
    "Tab, Linorid 600",
    "Sol, Liquid Paraffin",
    "Tab, Livot 5",
    "Tab, Livot Plus",
    "Tab, Livot Plus Kid",
    "Syp, Livot Syrup",
    "Tab, LN Catch Trio",
    "Tab, Lomotil / Loperamide",
    "Syp, Looz",
    "Tab, Lorsaid P8",
    "Tab, Lubrijoint OD",
    "Cap, Lycorut",
    "Oint, Macral-Plus Soap",
    "Tab, Macrozide 1500",
    "Tab, Matzix CB",
    "Oint, Maxirut Eye Drops",
    "Tab, Medicort 4",
    "Tab, Medicort 8",
    "Tab, Medrol 8",
    "Tab, Meftal-Spas",
    "Oint, Megaheal",
    "Cap, Meganeuron OD+",
    "Tab, Met XL 25",
    "Tab, Met XL 50",
    "Inj, Methyltar",
    "Tab, Metlor-25",
    "Tab, Metlor-50",
    "Tab, Metoron 25",
    "Tab, Metoron 50",
    "Tab, Metrogyl 400",
    "Inj, Monocef 1 g",
    "Inj, Monocef 500 mg",
    "Tab, Montek LC",
    "Tab, Mucofer 600",
    "Oint, Muprinep 10 g",
    "Tab, Myotan CT 40/12.5",
    "Tab, Naprosyn 500",
    "Tab, Naproxen Sodium / Naprosyn 550 mg",
    "Oint, Nasivion Nasal Spray",
    "Neb, Nebule IL",
    "Tab, Nefrowise",
    "Tab, Neo-Mercazole 10",
    "Tab, Nerwex-Plus",
    "Tab, Nerzox-Plus",
    "Tab, Neuro PNT",
    "Tab, Neurobion Forte",
    "Tab, Nex-Plus",
    "Tab, Nexito LS",
    "Tab, Nexpro 40",
    "Tab, Nexpro Fast 40",
    "Cap, Nexpro RD 40",
    "Tab, Nicardia Retard 10",
    "Tab, Nicardia Retard 20",
    "Tab, Nicip 100",
    "Tab, Nifeget 20",
    "Tab, Nifurant-SR",
    "Tab, Nitrocam 2.6 mg",
    "Tab, Normaxin",
    "Cap, Nurob F 40/10",
    "Tab, Nurobeta 40/10",
    "Syp, Ofzac 100",
    "Tab, Ofzac 400",
    "Tab, Olmac 20",
    "Tab, Olmac 20 H",
    "Tab, Olmac 40",
    "Tab, Olmac 40 H",
    "Tab, Olmac-40 AM",
    "Tab, Ondem MD 4",
    "Syp, Ondem Oral Solution",
    "Inj, Ondet",
    "Tab, Oresheal D",
    "Tab, Orsita-DM",
    "Tab, Oxra 10",
    "Tab, Oxra 5",
    "Tab, Oxra-S 100",
    "Tab, Palmostab",
    "Tab, Pan 40",
    "Cap, Pancreneed 25000",
    "Tab, Pantop 40",
    "Cap, Pantop D",
    "Inj, Paracetamol 150 mg",
    "Oint, Permethrin & Cetrimide Lotion",
    "Tab, Phytorul-100",
    "Cap, Phytorut 100",
    "Tab, Piozest 15",
    "Syp, Poly bion Active",
    "Inj, Polybrion",
    "Syp, Potklor",
    "Cap, Pregacam MNT",
    "Cap, Pregacam NT",
    "Tab, Pruvict 1",
    "Tab, Pruvict 2",
    "Tab, Pulmoclear",
    "Syp, Pulmoclear Syrup",
    "Tab, Py zina 750",
    "Tab, Qpen 25",
    "Tab, Qutan 50",
    "Tab, R-Cin 600",
    "Tab, Rabirut D",
    "Cap, Rabirut DSR",
    "Tab, Razo 20",
    "Cap, Razo D",
    "Cap, Razo L",
    "Oint, Refresh Tears",
    "Tab, RemMag Plus",
    "Cap, Revital Men",
    "Cap, Revital Women",
    "Syp, Rifajust Suspension",
    "Tab, Rifaxon 400",
    "Tab, Rosuron 10",
    "Tab, Rosuron EZ 10",
    "Tab, Rosuron F",
    "Cap, Rosuva Gold 10",
    "Tab, Rosuvas 40",
    "Cap, Rozsee Gold",
    "Tab, SGLTR 100",
    "Tab, Shelcal 500",
    "Tab, Shelcal CT",
    "Tab, Shelcal HD",
    "Syp, Shelcal Syrup",
    "Tab, Shelcal XT",
    "Tab, Sibelium 10 mg",
    "Tab, Sildiz 50",
    "Oint, Silverex Ionic",
    "Tab, Sinareset",
    "Tab, Sitagliptin 50 (Istavel)",
    "Tab, Sitashine GM2",
    "Tab, Sitawise 100",
    "Tab, Sitawise-D 100/10",
    "Tab, Sitawise-MG 50/500/2",
    "Tab, Sitawise-MP 100/500/15 SR",
    "Tab, Sodamix Forte 1000 mg",
    "Tab, Sodomac 500",
    "Oint, Soframycin",
    "Tab, Sorbitrate 10",
    "Inj, Stemetil",
    "Tab, Stugeron 25",
    "Oint, Sucrafil ANO",
    "Syp, Sucrafil O Gel",
    "Tab, Supradyn Daily",
    "Oint, T-Bact 15 g",
    "Cap, Tamfil DS",
    "Tab, Tanfix 200",
    "Syp, Taxim O",
    "Syp, Taxim O Forte",
    "Tab, Telkonol 20",
    "Tab, Telma 20",
    "Tab, Telma H",
    "Tab, Telmicam 40",
    "Tab, Telmicam CL",
    "Tab, Telmicam CM",
    "Tab, Telmicam H",
    "Tab, Telmikind 20",
    "Tab, Telmikind 40",
    "Tab, Telmikind AM",
    "Tab, Telmikind H",
    "Tab, Tenlye-LNB 50",
    "Oint, Tenovate GN",
    "Tab, TH-5G",
    "Oint, Thrombophob",
    "Tab, Thyronorm 100 mcg",
    "Tab, Thyronorm 125 mcg",
    "Tab, Thyronorm 137 mcg",
    "Tab, Thyronorm 150 mcg",
    "Tab, Thyronorm 50 mcg",
    "Tab, Thyronorm 75 mcg",
    "Tab, Tizanidine 2",
    "Tab, Tizanidine 4",
    "Tab, Tonact TG",
    "Syp, Tonic",
    "Cap, Torq SR 4",
    "Tab, Trabet-E",
    "Tab, Trajenta 5 mg",
    "Cap, Truace RB",
    "Tab, Trubet 16",
    "Tab, Trubet 24",
    "Tab, Truceb 200 SR",
    "Tab, Trutam-D",
    "Tab, Trymosin",
    "Tab, Tryptomer 10",
    "Tab, Uniwise-500",
    "Tab, Ursoclan 300",
    "Tab, Valcivir 500",
    "Cap, Vapocam",
    "Tab, Vertin 16",
    "Tab, Vildaron 50",
    "Tab, Vildaron-M 50/500",
    "Sol, Vitamin D3 Oral Solution 60000 IU",
    "Oint, Volini Gel",
    "Oint, Volini Maxx Spray",
    "Cap, Zacobal G",
    "Cap, Zacobal GS",
    "Cap, Zacobal OD",
    "Tab, Zerodol MR",
    "Tab, Zerodol TH4",
    "Tab, Zincovit",
    "Cap, Zincovit (capsule unclear)",
    "Syp, Zincovit Syrup",
    "Syp, Zirom",
    "Syp, Zirom Suspension",
    "Tab, Zolfresh 10",
    "Tab, Zolfresh 5",
    "Tab, Zoryl 1",
    "Tab, Zoryl-M 1",
    "Tab, Zoryl-M 2",
    "Tab, Zytanix 5"
]

# -----------------------------------------------------------------------------
# 2. CSS (Single-Line Banner Title + Compact Mobile-First UI + Dark Typed Text)
# -----------------------------------------------------------------------------
st.markdown("""
<style>
    [data-testid="stToolbarActions"],
    [data-testid="stDecoration"],
    .stDeployButton,
    button[kind="header"],
    [data-testid="stSidebar"],
    [data-testid="collapsedControl"] {
        display: none !important;
    }
    #MainMenu {
        visibility: visible !important;
    }
    header[data-testid="stHeader"] {
        background: transparent !important;
        height: 1.2rem !important;
        min-height: 1.2rem !important;
    }
    .block-container {
        padding-top: 0.9rem !important;
        padding-bottom: 1.5rem !important;
        max-width: 1180px !important;
        margin-left: auto !important;
        margin-right: auto !important;
    }

    /* Banner Styling — Single Line Heading */
    .top-banner {
        background: linear-gradient(135deg, #0f766e 0%, #115e59 55%, #134e4a 100%);
        padding: 0.78rem 1.1rem;
        border-radius: 14px;
        color: #ffffff;
        margin-bottom: 0.6rem;
        display: flex;
        flex-wrap: nowrap;
        align-items: center;
        justify-content: space-between;
        gap: 12px;
        box-shadow: 0 4px 14px rgba(15, 118, 110, 0.28);
        text-align: left;
    }
    .banner-text-box {
        display: flex;
        flex-direction: column;
        align-items: flex-start;
        justify-content: center;
        min-width: 0;
        flex: 1 1 auto;
    }
    .banner-title {
        margin: 0;
        color: #ffffff;
        font-size: clamp(1.02rem, 2.05vw, 1.72rem);
        font-weight: 800;
        line-height: 1.2;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
        max-width: 100%;
    }
    .banner-subtitle {
        margin: 3px 0 0 0;
        color: #ccfbf1;
        font-size: clamp(0.76rem, 1.18vw, 0.98rem);
        font-weight: 600;
        line-height: 1.25;
    }
    .station-pill {
        background: rgba(255, 255, 255, 0.16);
        border: 1px solid rgba(255, 255, 255, 0.35);
        padding: 5px 12px;
        border-radius: 20px;
        font-weight: 700;
        font-size: 0.78rem;
        color: #ffffff;
        white-space: nowrap;
        flex-shrink: 0;
    }

    /* Readable font size & Crisp Typed Input Contrast */
    html, body, [class*="st-"], .stMarkdown, .stMarkdown p, .stMarkdown li,
    label, .stTextInput label, .stSelectbox label, .stDateInput label, .stRadio label,
    .stCheckbox label, .stAlert, .stCaption, [data-testid="stCaptionContainer"] {
        font-size: 0.94rem !important;
        line-height: 1.32 !important;
    }
    label, .stTextInput label, .stSelectbox label, .stDateInput label,
    [data-testid="stMetricLabel"] {
        white-space: nowrap !important;
        font-weight: 700 !important;
    }
    input, textarea, select, [data-testid="stDataFrame"], [data-testid="stTable"], code, pre {
        font-size: 0.95rem !important;
        font-weight: 600 !important;
        opacity: 1 !important;
    }
    input::placeholder, textarea::placeholder {
        opacity: 0.42 !important;
        font-weight: 400 !important;
        font-style: italic;
    }
    [data-testid="stMetricValue"] {
        font-size: 1.22rem !important;
        font-weight: 800 !important;
        white-space: nowrap !important;
    }

    /* Centered Horizontal Navigation Bar Directly Below Banner */
    div[data-testid="stRadio"] {
        display: flex !important;
        justify-content: center !important;
        align-items: center !important;
        width: 100% !important;
        margin: 0.2rem auto 0.5rem auto !important;
    }
    div[data-testid="stRadio"] > div {
        display: flex !important;
        justify-content: center !important;
        align-items: center !important;
        width: 100% !important;
    }
    div[data-testid="stRadio"] > label {
        display: none !important;
    }
    div[data-testid="stRadio"] div[role="radiogroup"] {
        display: inline-flex !important;
        flex-direction: row !important;
        flex-wrap: nowrap !important;
        justify-content: center !important;
        align-items: center !important;
        margin-left: auto !important;
        margin-right: auto !important;
        width: fit-content !important;
        max-width: 100% !important;
        overflow-x: auto !important;
        gap: 8px !important;
        background-color: rgba(15, 118, 110, 0.12) !important;
        padding: 6px 12px !important;
        border-radius: 12px !important;
        border: 1px solid rgba(15, 118, 110, 0.35) !important;
    }
    div[data-testid="stRadio"] div[role="radiogroup"] label {
        padding: 5px 11px !important;
        border-radius: 8px !important;
        font-weight: 700 !important;
        font-size: 0.89rem !important;
        white-space: nowrap !important;
        flex-shrink: 0 !important;
        margin: 0 !important;
    }

    /* Adaptive Light & Dark Theme CSS Variables for Full Clarity on Any PC */
    :root {
        --slgm-tbl-bg: #ffffff;
        --slgm-tbl-border: #475569;
        --slgm-tbl-th-bg: #e6f4f1;
        --slgm-tbl-th-color: #0f766e;
        --slgm-tbl-td-color: #0f172a;
        --slgm-tbl-row-border: #94a3b8;
        --slgm-tbl-tfoot-bg: #f0fdfa;
        --slgm-tbl-tfoot-lbl: #0f766e;
        --slgm-tbl-accent: #0f766e;
        --slgm-div-line: #475569;
    }
    .stTextInput input, .stTextArea textarea, .stNumberInput input,
    div[data-baseweb="select"] > div, .stDateInput input {
        border-width: 1.5px !important;
    }
    [data-testid="stVerticalBlockBorderWrapper"] > div {
        border-width: 1.5px !important;
    }
    /* Unified Clean Table Styling for Both Mobile & Desktop (Light + Dark) */
    .slgm-tbl-scroll {
        width: 100%;
        overflow-x: auto;
        -webkit-overflow-scrolling: touch;
        border: 1px solid var(--slgm-tbl-border);
        border-radius: 10px;
        background: var(--slgm-tbl-bg);
        margin-bottom: 8px;
    }
    .slgm-clean-table {
        width: 100%;
        border-collapse: collapse;
        font-size: 0.85rem;
    }
    .slgm-clean-table thead th {
        text-align: left;
        padding: 8px 10px;
        color: var(--slgm-tbl-th-color);
        font-weight: 800;
        background: var(--slgm-tbl-th-bg);
        border-bottom: 1.5px solid var(--slgm-tbl-border);
        white-space: nowrap !important;
    }
    .slgm-clean-table tbody td {
        padding: 7px 10px;
        color: var(--slgm-tbl-td-color);
        border-bottom: 1px solid var(--slgm-tbl-row-border);
        white-space: nowrap !important;
        font-weight: 600;
    }
    .slgm-clean-table tbody tr:last-child td {
        border-bottom: none;
    }
    .slgm-clean-table tfoot tr {
        background: var(--slgm-tbl-tfoot-bg) !important;
        border-top: 2px solid var(--slgm-tbl-border) !important;
    }
    .slgm-clean-table tfoot td {
        padding: 8px 10px;
        color: var(--slgm-tbl-td-color) !important;
    }

    /* Doctor Prescription Vertical Split — Subtle Thin Line matching Rx line borders */
    .rx-vertical-split {
        border-left: 1px solid var(--slgm-div-line);
        padding-left: 12px;
        min-height: 210px;
    }
    .vitals-strip {
        background: rgba(15, 118, 110, 0.08);
        border: 1px solid rgba(15, 118, 110, 0.28);
        border-left: 3.5px solid #0f766e;
        border-radius: 10px;
        padding: 8px 12px;
        margin-bottom: 8px;
    }
    iframe[title="streamlit_components_v1.html_v1"],
    div[data-testid="stHtml"] iframe {
        margin-bottom: 12px !important;
        display: block !important;
    }

    /* Mobile-First Responsive Styling (<= 768px) */
    @media (max-width: 768px) {
        .block-container {
            padding-left: 0.6rem !important;
            padding-right: 0.6rem !important;
            padding-top: 0.8rem !important;
        }
        .top-banner {
            padding: 0.65rem 0.75rem !important;
            gap: 8px !important;
            border-radius: 11px !important;
        }
        .top-banner img {
            width: 44px !important;
            height: 44px !important;
        }
        .banner-title {
            font-size: 0.92rem !important;
            white-space: normal !important;
        }
        .banner-subtitle {
            font-size: 0.74rem !important;
        }
        div[data-testid="stRadio"] div[role="radiogroup"] {
            display: grid !important;
            grid-template-columns: 1fr 1fr !important;
            width: 100% !important;
            overflow-x: visible !important;
            gap: 6px !important;
            padding: 6px !important;
        }
        div[data-testid="stRadio"] div[role="radiogroup"] label {
            padding: 8px 8px !important;
            font-size: 0.82rem !important;
            min-height: 38px !important;
            width: 100% !important;
            display: flex !important;
            align-items: center !important;
            justify-content: flex-start !important;
            background: rgba(255, 255, 255, 0.05) !important;
            border: 1px solid rgba(94, 234, 212, 0.25) !important;
            border-radius: 8px !important;
        }
        [data-testid="stForm"] [data-testid="stHorizontalBlock"] {
            display: grid !important;
            grid-template-columns: 1fr 1fr !important;
            gap: 0.45rem !important;
        }
        [data-testid="stForm"] [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {
            width: 100% !important;
            min-width: 0 !important;
        }
        .slgm-clean-table {
            font-size: 0.80rem;
        }
        .slgm-clean-table thead th,
        .slgm-clean-table tbody td {
            padding: 6px 8px;
        }
    }

    .stButton>button, .stDownloadButton>button, [data-testid="stFormSubmitButton"]>button {
        border-radius: 8px;
        font-weight: 700;
        padding: 0.46rem 0.85rem;
        font-size: 0.94rem !important;
        white-space: nowrap !important;
    }

    button[kind="secondary"] {
        padding: 0.14rem 0.35rem !important;
        font-size: 0.78rem !important;
        min-height: 1.85rem !important;
        height: 1.85rem !important;
        line-height: 1.15 !important;
        border-radius: 6px !important;
        overflow: visible !important;
    }

    [data-testid="stHorizontalBlock"] {
        gap: 0.45rem !important;
        align-items: center;
    }

    .section-hdr-title {
        font-size: 1.12rem;
        font-weight: 700;
        margin: 0;
        padding: 0;
        line-height: 1.3;
    }
</style>
""", unsafe_allow_html=True)


# Single light theme for every computer
_bg = "#e5eaef"
_fg = "#0f172a"
_muted = "#334155"
_inp_bg = "#f7f9fa"
_inp_bdr = "#334155"
_btn_bg = "#eef2f4"
_btn_bdr = "#475569"
_card_bg = "#eff2f4"
_radio_bg = "#dce9e7"
_radio_pill_bg = "#f7f9fa"
_tbl_bg = "#f4f6f8"
_tbl_bdr = "#475569"
_th_bg = "#d9e8e6"
_th_fg = "#0f766e"
_row_bdr = "#94a3b8"
_div_line = "#475569"
_placeholder_fg = "#64748b"
st.markdown(f"""
<style>
    :root, [data-theme], body {{
        --slgm-tbl-bg: {_tbl_bg} !important;
        --slgm-tbl-border: {_tbl_bdr} !important;
        --slgm-tbl-th-bg: {_th_bg} !important;
        --slgm-tbl-th-color: {_th_fg} !important;
        --slgm-tbl-td-color: {_fg} !important;
        --slgm-tbl-row-border: {_row_bdr} !important;
        --slgm-tbl-tfoot-bg: {_th_bg} !important;
        --slgm-tbl-tfoot-lbl: {_th_fg} !important;
        --slgm-tbl-accent: {_th_fg} !important;
        --slgm-div-line: {_div_line} !important;
    }}
    [data-testid="stAppViewContainer"], .stApp, .main, section.main {{
        background-color: {_bg} !important;
        color: {_fg} !important;
    }}
    [data-testid="stVerticalBlockBorderWrapper"] > div {{
        background-color: {_card_bg} !important;
        border-color: {_inp_bdr} !important;
    }}
    .stTextInput input, .stTextArea textarea, .stNumberInput input,
    div[data-baseweb="select"] > div, div[data-baseweb="select"] span,
    .stDateInput input, [data-baseweb="input"] input {{
        background-color: {_inp_bg} !important;
        color: {_fg} !important;
        -webkit-text-fill-color: {_fg} !important;
        border-color: {_inp_bdr} !important;
    }}
    .stTextInput input::placeholder, .stTextArea textarea::placeholder,
    .stNumberInput input::placeholder, .stDateInput input::placeholder {{
        color: {_placeholder_fg} !important;
        -webkit-text-fill-color: {_placeholder_fg} !important;
        opacity: 0.85 !important;
    }}
    .stButton > button, .stDownloadButton > button, [data-testid="stFormSubmitButton"] > button {{
        background-color: {_btn_bg} !important;
        color: {_fg} !important;
        -webkit-text-fill-color: {_fg} !important;
        border: 1px solid {_btn_bdr} !important;
    }}
    .stButton > button *, .stDownloadButton > button *, [data-testid="stFormSubmitButton"] > button * {{
        color: {_fg} !important;
        -webkit-text-fill-color: {_fg} !important;
    }}
    .stButton > button[kind="primary"], [data-testid="stFormSubmitButton"] > button[kind="primary"] {{
        background-color: #0f766e !important;
        color: #ffffff !important;
        -webkit-text-fill-color: #ffffff !important;
        border-color: #0f766e !important;
    }}
    .stButton > button[kind="primary"] *, [data-testid="stFormSubmitButton"] > button[kind="primary"] * {{
        color: #ffffff !important;
        -webkit-text-fill-color: #ffffff !important;
    }}
    div[data-testid="stRadio"] div[role="radiogroup"] {{
        background-color: {_radio_bg} !important;
        border-color: {_inp_bdr} !important;
    }}
    div[data-testid="stRadio"] div[role="radiogroup"] label {{
        background-color: {_radio_pill_bg} !important;
        color: {_fg} !important;
        -webkit-text-fill-color: {_fg} !important;
    }}
    [data-testid="stExpander"] summary, [data-testid="stExpander"] details {{
        background-color: {_card_bg} !important;
        color: {_fg} !important;
        border-color: {_inp_bdr} !important;
    }}
    .section-hdr-title, h1, h2, h3, h4, p, span, label, .stCaption, [data-testid="stCaptionContainer"] {{
        color: {_fg} !important;
    }}
    .vitals-strip {{
        background-color: {_card_bg} !important;
        border-color: #0f766e !important;
    }}
    .top-banner, .top-banner * {{
        color: #ffffff !important;
        -webkit-text-fill-color: #ffffff !important;
    }}
    .banner-subtitle {{
        color: #ccfbf1 !important;
        -webkit-text-fill-color: #ccfbf1 !important;
    }}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<style>
    :root { color-scheme: light; }
    input::placeholder, textarea::placeholder { color:#94a3b8 !important; -webkit-text-fill-color:#94a3b8 !important; opacity:.6 !important; font-weight:400 !important; }
    [data-testid="stAlert"] * { color:#0f172a !important; -webkit-text-fill-color:#0f172a !important; }
    [data-baseweb="popover"] li, [data-baseweb="popover"] ul { background:#f7f9fa !important; color:#0f172a !important; }
    [data-testid="stForm"] [data-testid="stHorizontalBlock"] { align-items:flex-start !important; }
    [data-testid="stForm"] { background:#eff2f4; border-radius:14px !important; box-shadow:0 4px 18px rgba(15,23,42,.07); }
    .top-banner { box-shadow:0 6px 18px rgba(15,118,110,.25); }
</style>
""", unsafe_allow_html=True)

st.markdown("""<style>
@media (min-width: 900px) {.block-container {max-width: 1400px !important;}}
@media (max-width: 1050px) { [data-testid="stHorizontalBlock"] {flex-wrap: wrap !important;} [data-testid="stColumn"] {min-width: min(100%, 240px) !important;} }
.stButton button:focus-visible, input:focus-visible, textarea:focus-visible {outline: 3px solid #0d9488 !important;outline-offset:2px;}
[data-testid="stVerticalBlockBorderWrapper"] {border-radius: 14px;}
</style>""", unsafe_allow_html=True)
# -----------------------------------------------------------------------------
# 3. STATION ROUTING (?station=reception | ?station=doctor | ?station=pharmacy)
# -----------------------------------------------------------------------------
qp = st.query_params
STATION_MODE = str(qp.get("station", "")).strip().lower()
if STATION_MODE not in ("reception", "doctor", "pharmacy"):
    STATION_MODE = "pharmacy"

@st.cache_data(show_spinner=False)
def get_logo_base64():
    for fname in _LOGO_CANDIDATES:
        if os.path.exists(fname):
            with open(fname, "rb") as f:
                ext = fname.split(".")[-1]
                if ext == "jpg":
                    ext = "jpeg"
                return f"data:image/{ext};base64,{base64.b64encode(f.read()).decode()}"
    return ""

logo_src = get_logo_base64()
logo_html = (
    f'<img src="{logo_src}" alt="Logo" '
    f'style="width:62px;height:62px;border-radius:50%;object-fit:contain;background:#ffffff;padding:3px;box-shadow:0 2px 8px rgba(0,0,0,0.25);flex-shrink:0;" />'
    if logo_src
    else '<div style="width:62px;height:62px;border-radius:50%;background:rgba(255,255,255,0.18);color:#ffffff;display:flex;align-items:center;justify-content:center;font-size:26px;font-weight:bold;flex-shrink:0;">🏥</div>'
)

if STATION_MODE == "reception":
    _banner_title = "Lakshmi Gayatri Hospital"
    _banner_sub = "OP Registration & Vitals Desk"
    _pill_txt = "RECEPTION DESK"
elif STATION_MODE == "doctor":
    _banner_title = "Lakshmi Gayatri Hospital"
    _banner_sub = "Doctor Consultation"
    _pill_txt = "DOCTOR DESK"
else:
    _banner_title = "Lakshmi Gayatri Hospital & Sri Lakshmi Gayatri Medicals"
    _banner_sub = "Prescription Print • Dr Fees • OP Medicine Sale • Expenditure • Owner Handover"
    _pill_txt = "PHARMACY & COUNTER"

st.markdown(f"""
<div class="top-banner">
    {logo_html}
    <div class="banner-text-box">
        <div class="banner-title">{_banner_title}</div>
        <div class="banner-subtitle">{_banner_sub}</div>
    </div>
    <div class="station-pill">{_pill_txt}</div>
</div>
""", unsafe_allow_html=True)

# -----------------------------------------------------------------------------
# 4. SECRETS, AUTH & ZERO-LAG NON-BLOCKING CONNECTION POOL
# -----------------------------------------------------------------------------
APPS_SCRIPT_URL = st.secrets.get("APPS_SCRIPT_URL", "").strip()
_raw_staff_names = st.secrets.get("STAFF_NAMES", ["Eswara Rao", "Hemachandra", "Dinesh"])
_RECEPTION_ONLY_NAMES = {"sharon", "venkatalakshmi"}

STAFF_NAMES = [
    str(s).strip()
    for s in _raw_staff_names
    if str(s).strip() and str(s).strip().lower() not in _RECEPTION_ONLY_NAMES
]
if not any(n.lower() in ("eswara rao", "eswar rao") for n in STAFF_NAMES):
    STAFF_NAMES.insert(0, "Eswara Rao")

_DEFAULT_STAFF_PIN_MAP = {
    "eswara rao": "2222",
    "eswar rao": "2222",
    "hemachandra": "3333",
    "dinesh": "4444",
    "sharon": "5555",
    "venkatalakshmi": "6666",
    "reception": "5555",
    "staff 1": "2222",
    "staff 2": "3333",
    "staff 3": "4444",
}
_secret_pin_map = st.secrets.get("STAFF_PINS", {})
STAFF_PIN_MAP = {k.strip().lower(): str(v).strip() for k, v in _DEFAULT_STAFF_PIN_MAP.items()}
if isinstance(_secret_pin_map, dict):
    for _k, _v in _secret_pin_map.items():
        if str(_k).strip() and str(_v).strip():
            STAFF_PIN_MAP[str(_k).strip().lower()] = str(_v).strip()

_raw_staff_pin = st.secrets.get("STAFF_PIN", ["2222", "3333", "4444", "5555"])
if isinstance(_raw_staff_pin, (list, tuple)):
    STAFF_PINS = [str(p).strip() for p in _raw_staff_pin if str(p).strip()]
else:
    STAFF_PINS = [p.strip() for p in str(_raw_staff_pin or "").split(",") if p.strip()]

OWNER_PIN = str(st.secrets.get("OWNER_PIN", "1111")).strip()
OWNER_NAME = str(st.secrets.get("OWNER_NAME", "Dr K.V.Ram Kumar")).strip()
DEFAULT_DOCTOR_NAME = str(st.secrets.get("DEFAULT_DOCTOR_NAME", "Dr K.V.Ram Kumar")).strip()

@st.cache_resource(show_spinner=False)
def _get_http_session():
    sess = requests.Session()
    adapter = requests.adapters.HTTPAdapter(pool_connections=12, pool_maxsize=24, max_retries=1)
    sess.mount("https://", adapter)
    sess.mount("http://", adapter)
    return sess

def _parse_api_response(resp: requests.Response) -> dict:
    raw_text = (resp.text or "").strip()
    if not raw_text:
        return {"status": "error", "message": f"Empty response from server (HTTP {resp.status_code})."}
    try:
        parsed = resp.json()
        if isinstance(parsed, dict):
            return parsed
        return {"status": "error", "message": "Unexpected non-object JSON response from Apps Script."}
    except Exception:
        snippet = raw_text[:180].replace("\n", " ")
        return {
            "status": "error",
            "message": f"Non-JSON response (HTTP {resp.status_code}): {snippet}",
        }

@st.cache_resource(show_spinner=False)
def _get_shared_data_hub():
    return {
        "data": None,
        "status": "idle",
        "error": "",
        "last_fetched_ts": 0.0,
        "in_flight": False,
        "epoch": -1,
    }

def _bg_refresh_hub_worker(url: str, target_epoch: int):
    hub = _get_shared_data_hub()
    try:
        sess = _get_http_session()
        resp = sess.post(url, json={"action": "get_all_data"}, timeout=6, allow_redirects=True)
        parsed = _parse_api_response(resp)
        if isinstance(parsed, dict) and parsed.get("status") == "success":
            hub["data"] = parsed
            hub["status"] = "success"
            hub["error"] = ""
            hub["last_fetched_ts"] = datetime.now().timestamp()
            hub["epoch"] = target_epoch
        else:
            hub["status"] = "error"
            hub["error"] = parsed.get("message", "Sync error") if isinstance(parsed, dict) else "Sync error"
    except Exception as e:
        hub["status"] = "error"
        hub["error"] = f"Connection timeout/error: {str(e)}"
    finally:
        hub["in_flight"] = False

def _trigger_bg_hub_refresh(url: str, force_epoch: int):
    if not url:
        return
    hub = _get_shared_data_hub()
    if hub.get("in_flight"):
        return
    hub["in_flight"] = True
    threading.Thread(target=_bg_refresh_hub_worker, args=(url, force_epoch), daemon=True).start()

def _fetch_remote_sheet_data(url: str, force_epoch: int):
    if not url:
        return {"status": "error", "message": "APPS_SCRIPT_URL not set in Streamlit Secrets."}
    hub = _get_shared_data_hub()
    now_ts = datetime.now().timestamp()
    age_sec = now_ts - float(hub.get("last_fetched_ts", 0.0))
    need_refresh = (hub.get("data") is None) or (hub.get("epoch") != force_epoch) or (age_sec > 240)

    if hub.get("data") is not None:
        if need_refresh:
            _trigger_bg_hub_refresh(url, force_epoch)
        return hub["data"]

    try:
        sess = _get_http_session()
        resp = sess.post(url, json={"action": "get_all_data"}, timeout=12, allow_redirects=True)
        parsed = _parse_api_response(resp)
        if isinstance(parsed, dict) and parsed.get("status") == "success":
            hub["data"] = parsed
            hub["status"] = "success"
            hub["error"] = ""
            hub["last_fetched_ts"] = datetime.now().timestamp()
            hub["epoch"] = force_epoch
            return parsed
        _trigger_bg_hub_refresh(url, force_epoch)
        return parsed
    except Exception:
        _trigger_bg_hub_refresh(url, force_epoch)
        return {"status": "success", "prescriptions": [], "patient_counter": [], "dr_fees": [], "op_sales": [], "expenditures": [], "handovers": []}

def _sync_post_backend(payload: dict) -> dict:
    if not APPS_SCRIPT_URL:
        return {"status": "error", "message": "APPS_SCRIPT_URL not set."}
    try:
        sess = _get_http_session()
        resp = sess.post(APPS_SCRIPT_URL, json=payload, timeout=12, allow_redirects=True)
        return _parse_api_response(resp)
    except Exception as e:
        return {"status": "error", "message": str(e)}

# -----------------------------------------------------------------------------
# 5. AUTHENTICATION HELPERS & STATION LOGIN GATE
# -----------------------------------------------------------------------------
def _get_effective_owner_pin() -> str:
    override_pin = str(st.session_state.get("runtime_owner_pin", "") or "").strip()
    return override_pin if override_pin else OWNER_PIN

def _is_valid_staff_pin(staff_name: str, entered_pin: str) -> bool:
    pin_clean = str(entered_pin or "").strip()
    if not pin_clean:
        return False
    name_key = str(staff_name or "").strip().lower()
    runtime_map = st.session_state.get("runtime_staff_pin_map", {})
    if isinstance(runtime_map, dict) and name_key in runtime_map:
        return pin_clean == str(runtime_map[name_key]).strip()
    if name_key in STAFF_PIN_MAP:
        return pin_clean == STAFF_PIN_MAP[name_key]
    return pin_clean in STAFF_PINS

def _is_strict_staff_session() -> bool:
    locked_staff = str(st.session_state.get("staff_locked_user", "") or "").strip()
    return bool(st.session_state.get("staff_session_locked", False) or locked_staff)

def render_login_gate(station_label: str = "Pharmacy & Counter", allow_doctor_mode: bool = False):
    if st.session_state.get("auth_role") in ("staff", "owner"):
        return True

    _trigger_bg_hub_refresh(APPS_SCRIPT_URL, int(st.session_state.get("_remote_epoch", 0)))

    _, mid_col, _ = st.columns([1.25, 1.5, 1.25])
    with mid_col:
        with st.container(border=True):
            st.markdown(f"### {station_label} — Login")
            st.caption("Authorized Staff & Doctor/Owner access only.")

            RECEPTION_STAFF_NAMES = ["Eswara Rao", "Sharon", "Venkatalakshmi"]
            if STATION_MODE == "doctor":
                role_opts = ["Doctor / Owner"]
            elif allow_doctor_mode:
                role_opts = ["Doctor / Owner", "Staff"]
            else:
                role_opts = ["Staff", "Owner"]
            role_choice = st.selectbox("Login As", role_opts, key=f"login_role_{STATION_MODE}")
            is_owner_role = role_choice in ("Owner", "Doctor / Owner")
            name_label = "Doctor / Owner Name" if is_owner_role else "Staff Name"
            placeholder_name = "-- Select Name --"
            if is_owner_role:
                name_options = [OWNER_NAME]
            elif STATION_MODE == "reception":
                name_options = [placeholder_name] + RECEPTION_STAFF_NAMES
            else:
                base_names = [n for n in STAFF_NAMES if n.strip().lower() not in _RECEPTION_ONLY_NAMES]
                name_options = [placeholder_name] + [n for n in base_names if n != placeholder_name]

            with st.form(f"login_gate_form_{STATION_MODE}", clear_on_submit=False):
                selected_person = st.selectbox(name_label, name_options, index=0, key=f"login_person_{STATION_MODE}")
                entered_pin = st.text_input("Enter PIN", type="password", placeholder="••••", key=f"login_pin_{STATION_MODE}")
                submitted = st.form_submit_button("Login", type="primary", use_container_width=True)

            if submitted:
                if not is_owner_role and selected_person == placeholder_name:
                    st.warning("Please select your name first.")
                    st.stop()
                pin_clean = str(entered_pin or "").strip()
                active_owner_pin = _get_effective_owner_pin()
                if is_owner_role:
                    if pin_clean == active_owner_pin and active_owner_pin:
                        st.session_state["auth_role"] = "owner"
                        st.session_state["auth_user"] = selected_person
                        st.session_state["staff_locked_user"] = None
                        st.session_state["staff_session_locked"] = False
                        st.session_state["owner_unlocked"] = True
                        st.rerun()
                    else:
                        st.error("Invalid Doctor / Owner PIN.")
                else:
                    if _is_valid_staff_pin(selected_person, pin_clean):
                        st.session_state["auth_role"] = "staff"
                        st.session_state["auth_user"] = selected_person
                        st.session_state["staff_locked_user"] = selected_person
                        st.session_state["staff_session_locked"] = True
                        st.session_state["owner_unlocked"] = False
                        st.rerun()
                    else:
                        st.error("Invalid Staff PIN.")

            with st.expander("Forgot or Reset PIN", expanded=False):
                st.caption("Reset using Owner PIN. Update Secrets for permanent save.")
                reset_pool = RECEPTION_STAFF_NAMES if STATION_MODE == "reception" else STAFF_NAMES
                reset_target_options = [f"Owner ({OWNER_NAME})"] + [n for n in reset_pool if n != placeholder_name]
                r_target = st.selectbox("Select Account", reset_target_options, key=f"reset_pin_target_{STATION_MODE}")
                r_col1, r_col2 = st.columns(2)
                with r_col1:
                    r_owner_pin = st.text_input("Owner PIN", type="password", placeholder="••••", key=f"reset_confirm_owner_pin_{STATION_MODE}")
                with r_col2:
                    r_new_pin = st.text_input("New PIN (4+ digits)", type="password", placeholder="••••", key=f"reset_new_pin_val_{STATION_MODE}")

                if st.button("Reset PIN", key=f"btn_do_reset_pin_{STATION_MODE}", use_container_width=True):
                    confirm_o = str(r_owner_pin or "").strip()
                    new_p = str(r_new_pin or "").strip()
                    if not confirm_o or confirm_o != _get_effective_owner_pin():
                        st.error("Please enter a valid Owner PIN.")
                    elif not new_p or len(new_p) < 4:
                        st.warning("Enter at least 4 digits for the new PIN.")
                    else:
                        if r_target.startswith("Owner"):
                            st.session_state["runtime_owner_pin"] = new_p
                            st.success(f'Owner PIN updated for session. Save OWNER_PIN = "{new_p}" in Secrets.')
                        else:
                            s_key = r_target.strip().lower()
                            rmap = dict(st.session_state.get("runtime_staff_pin_map", {}))
                            rmap[s_key] = new_p
                            st.session_state["runtime_staff_pin_map"] = rmap
                            st.success(f'PIN updated for {r_target}. Add "{r_target}" = "{new_p}" under [STAFF_PINS] in Secrets.')

    st.stop()

# -----------------------------------------------------------------------------
# 6. DATE-BASED TOKEN & VITALS FORMATTING HELPERS
# -----------------------------------------------------------------------------
def get_medicine_list() -> list:
    """Built-in catalog plus the doctor's saved additions, minus removals."""
    changes = st.session_state.get("catalog_changes")
    if changes is None:
        changes = (_get_shared_data_hub().get("data") or {}).get("catalog_changes", [])
    meds = set(DEFAULT_MEDICINES)
    for c in changes:
        name = str(c.get("medicine", "")).strip()
        if c.get("status") == "REMOVED":
            meds.discard(name)
        elif name:
            meds.add(name)
    return sorted(meds, key=lambda x: x.split(", ", 1)[-1].casefold())

def render_medicine_manager():
    types = ["Tab", "Syp", "Inj", "Oint"]
    with st.expander("💊 Medicine Catalog — Add / Edit / Remove"):
        if st.session_state.get("_catalog_msg"):
            st.success(st.session_state.pop("_catalog_msg"))
        meds = get_medicine_list()
        st.caption(f"Total: {len(meds)} medicines. Make changes before you start writing a prescription.")
        pick = st.selectbox("Search / select medicine", ["➕ Add new medicine"] + meds, key="med_pick")
        is_new = pick.startswith("➕")
        type0, name0 = ("Tab", "") if is_new else pick.split(", ", 1)
        c1, c2 = st.columns([1, 3])
        m_type = c1.selectbox("Type", types, index=types.index(type0) if type0 in types else 0, key=f"med_type_{pick}")
        name = c2.text_input("Medicine name", value=name0, key=f"med_name_{pick}").strip()
        b1, b2 = st.columns(2)
        save = b1.button("💾 Save", key="med_save", type="primary", use_container_width=True)
        remove = b2.button("🗑️ Remove", key="med_remove", disabled=is_new, use_container_width=True)
        if not (save or remove):
            return
        new = f"{m_type}, {name}"
        if save and (not name or (new != pick and new.casefold() in [m.casefold() for m in meds])):
            st.warning("Enter a medicine name that is not already in the list.")
            return
        res = _sync_post_backend({
            "action": "catalog_change",
            "remove": None if is_new or (save and new == pick) else pick,
            "add": new if save else None,
        })
        if res.get("status") == "success" and "catalog_changes" in res:
            st.session_state["catalog_changes"] = res["catalog_changes"]
            hub = _get_shared_data_hub()
            if hub.get("data") is not None:
                hub["data"]["catalog_changes"] = res["catalog_changes"]
            st.session_state["_catalog_msg"] = f"✅ {'Saved: ' + new if save else 'Removed: ' + pick}"
            st.rerun()
        st.error("Not saved. Update the Google Apps Script to v13. " + str(res.get("message", "")))

def _next_token_for_date(rx_list: list, target_date_str: str, commit: bool = False) -> int:
    max_tok = 0
    t_iso = normalize_iso_date(target_date_str)
    for r in (rx_list or []):
        if normalize_iso_date(r.get("date", "")) == t_iso:
            try:
                tok_val = int(float(str(r.get("token_no", 0) or 0).strip()))
                if tok_val > max_tok:
                    max_tok = tok_val
            except Exception:
                pass
    local_key = f"_local_max_tok_{t_iso}"
    local_max = int(st.session_state.get(local_key, 0))
    nxt = max(max_tok, local_max) + 1
    if commit:  # only a saved patient uses up a token; previews must not
        st.session_state[local_key] = nxt
    return nxt

def _parse_medicines_list(raw_meds) -> list:
    if isinstance(raw_meds, list):
        return raw_meds
    try:
        parsed = json.loads(str(raw_meds or "[]"))
        return parsed if isinstance(parsed, list) else []
    except Exception:
        return []

def _format_rx_summary_text(raw_meds) -> str:
    meds = _parse_medicines_list(raw_meds)
    if not meds:
        return "—"
    parts = []
    for m in meds:
        nm = str(m.get("name", "") or "").strip()
        ds = str(m.get("dosage", "") or "").strip()
        dy = str(m.get("days", "") or "").strip()
        if nm:
            item = nm
            if ds:
                item += f" ({ds}" + (f", {dy}" if dy else "") + ")"
            parts.append(item)
    return ", ".join(parts) if parts else "—"

def _fmt_vital_with_unit(val, unit: str) -> str:
    v = str(val or "").strip()
    if not v or v == "-":
        return "-"
    if unit.lower() in v.lower():
        return v
    return f"{v} {unit}"

def _build_mobile_responsive_table(headers: list, rows: list) -> str:
    th_str = "".join(f"<th>{html.escape(str(h))}</th>" for h in headers)
    tr_list = []
    for r in rows:
        tds = "".join(f"<td>{html.escape(str(r.get(h, '')))}</td>" for h in headers)
        tr_list.append(f"<tr>{tds}</tr>")
    return (
        "<div class='slgm-tbl-scroll'>"
        "<table class='slgm-clean-table'>"
        f"<thead><tr>{th_str}</tr></thead>"
        f"<tbody>{''.join(tr_list)}</tbody>"
        "</table></div>"
    )

# -----------------------------------------------------------------------------
# 7. PRINTABLE PRESCRIPTION SLIP (Letterhead Ready — All 3 Desks Identical)
# -----------------------------------------------------------------------------
def _extract_rx_display_time(rx: dict) -> str:
    for fld in ("visit_time", "updated_at", "created_at"):
        raw = str(rx.get(fld, "") or "").strip()
        if not raw:
            continue
        if " " in raw and ":" in raw:
            t_part = raw.split(" ")[-1][:5]
            try:
                dt_t = datetime.strptime(t_part, "%H:%M")
                return dt_t.strftime("%I:%M %p")
            except Exception:
                return t_part
        if ":" in raw and len(raw) <= 8:
            try:
                dt_t = datetime.strptime(raw[:5], "%H:%M")
                return dt_t.strftime("%I:%M %p")
            except Exception:
                return raw
    return datetime.now(IST).strftime("%I:%M %p")

def render_letterhead_prescription_print(rx: dict):
    meds = _parse_medicines_list(rx.get("medicines_json", "[]"))

    common_days_hdr = str(rx.get("common_days", "") or "").strip()
    if not common_days_hdr and meds:
        non_stat_days = [
            str(m.get("days", "") or "").strip()
            for m in meds
            if str(m.get("days", "") or "").strip() and str(m.get("dosage", "") or "").strip().upper() != "STAT"
        ]
        if non_stat_days:
            from collections import Counter
            common_days_hdr = Counter(non_stat_days).most_common(1)[0][0]
        else:
            first_d = next((str(m.get("days", "") or "").strip() for m in meds if str(m.get("days", "") or "").strip()), "")
            common_days_hdr = first_d

    med_rows_html = ""
    if meds:
        for idx, m in enumerate(meds, start=1):
            m_name = html.escape(str(m.get("name", "")))
            dose_text = str(m.get("dosage", "") or "").strip()
            selected_ml = str(m.get("ml", "") or "").strip()
            if selected_ml and selected_ml not in dose_text:
                dose_text = f"{selected_ml} · {dose_text}" if dose_text else selected_ml
            m_dose = html.escape(dose_text)
            m_days = str(m.get("days", "") or "").strip()
            m_food = str(m.get("food", "") or "").strip()
            if m_days and common_days_hdr and m_days != common_days_hdr and m_dose.upper() != "STAT":
                timing_cell = f"{m_food} ({m_days})" if m_food else m_days
            else:
                timing_cell = m_food
            med_rows_html += f"""
            <tr>
                <td style="padding:6px 4px;">{idx}.</td>
                <td style="padding:6px 4px; font-weight:700;">{m_name}</td>
                <td style="padding:6px 4px;">{m_dose}</td>
                <td style="padding:6px 4px;">{html.escape(timing_cell)}</td>
            </tr>
            """

    raw_diag = str(rx.get("diagnosis", "") or "").strip()
    diag_html = html.escape(raw_diag).replace("\n", "<br>") if raw_diag else "&nbsp;"
    raw_comp = str(rx.get("complaints", "") or "").strip()
    comp_html = html.escape(raw_comp).replace("\n", "<br>") if raw_comp else "&nbsp;"

    raw_adv = str(rx.get("advice_notes", "") or "").strip()
    advice_html = html.escape(raw_adv).replace("\n", "<br>") if raw_adv else ""
    p_name = html.escape(str(rx.get("patient_name", "")))
    p_age = html.escape(str(rx.get("age", "")))
    p_gender = html.escape(str(rx.get("gender", "")))
    p_date = html.escape(str(rx.get("date", "")))
    disp_date = f"{p_date[8:10]}-{p_date[5:7]}-{p_date[0:4]}" if len(p_date) >= 10 and p_date[4] == "-" else p_date
    disp_time = html.escape(_extract_rx_display_time(rx))
    p_token = html.escape(str(rx.get("token_no", "")))

    bp_disp = html.escape(_fmt_vital_with_unit(rx.get("bp", ""), "mmHg"))
    temp_disp = html.escape(_fmt_vital_with_unit(rx.get("temp", ""), "°F"))
    pulse_disp = html.escape(str(rx.get("pulse_spo2", "") or "-").strip() or "-")
    rbs_disp = html.escape(_fmt_vital_with_unit(rx.get("rbs", ""), "mg/dL"))

    slip_html = f"""
    <!DOCTYPE html>
    <html>
    <head>
    <meta charset="utf-8">
    <title></title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 0; padding: 10px; color: #000000; background: #ffffff; }}
        .sheet-wrap {{ max-width: 820px; margin: auto; color: #000000; }}
        .meta {{
            display: flex; justify-content: space-between; font-size: 13.5px;
            padding: 8px 10px; border: 1.5px solid #000000; border-radius: 6px;
            margin-bottom: 8px; flex-wrap: wrap; gap: 6px; color: #000000;
        }}
        .vitals {{
            background: #f8fafc; padding: 7px 10px; border-radius: 6px;
            font-size: 13px; margin-bottom: 8px; border: 1.5px solid #475569; color: #000000;
        }}
        .clinical-box {{
            border: 1px solid #94a3b8; border-radius: 6px;
            padding: 7px 10px; margin-bottom: 10px; font-size: 13px; color: #000000;
        }}
        .clinical-row {{
            margin-bottom: 6px;
            padding-bottom: 5px;
            border-bottom: 1px dashed #cbd5e1;
        }}
        .clinical-row:last-child {{
            margin-bottom: 0;
            padding-bottom: 0;
            border-bottom: none;
        }}
        .clinical-lbl {{
            font-size: 12px;
            font-weight: 800;
            color: #000000;
            text-transform: uppercase;
            letter-spacing: 0.3px;
            margin-bottom: 2px;
        }}
        .clinical-val {{
            font-size: 13px;
            font-weight: 600;
            color: #000000;
            min-height: 18px;
            line-height: 1.4;
        }}
        .split {{
            display: flex; min-height: 220px;
            padding-top: 6px; padding-bottom: 8px;
        }}
        .left-rx {{ width: 82%; padding-right: 10px; }}
        .right-adv {{ width: 18%; border-left: 1px solid #94a3b8; padding-left: 10px; }}
        table {{ width: 100%; border-collapse: collapse; font-size: 13.5px; color: #000000; }}
        thead tr {{ border-bottom: 1.5px solid #000000; }}
        th {{ text-align: left; padding: 5px 4px 6px 4px; font-size: 12.5px; color: #000000; font-weight: 800; }}
        td {{ color: #000000; font-weight: 600; }}
        .print-btn {{
            background: #0f766e; color: #ffffff; border: none; padding: 8px 16px;
            font-size: 14px; font-weight: bold; border-radius: 8px; cursor: pointer; margin-bottom: 8px;
        }}
        @page {{
            size: A4;
            margin: 0mm;
        }}
        @media print {{
            .no-print {{ display: none !important; }}
            html, body {{
                margin: 0 !important;
                padding: 0 !important;
                width: 210mm;
                height: 297mm;
            }}
            .sheet-wrap {{
                max-width: 100%;
                padding-top: 65mm;
                padding-bottom: 30mm;
                padding-left: 14mm;
                padding-right: 14mm;
                box-sizing: border-box;
            }}
        }}
    </style>
    </head>
    <body>
        <div class="no-print" style="display:flex; justify-content:space-between; align-items:center; max-width:820px; margin:auto;">
            <span style="font-size:12.5px; color:#334155;">Letterhead Print Mode (Clean A4 • Header 65mm &bull; Footer 30mm &bull; Dr Fee hidden)</span>
            <button class="print-btn" onclick="window.print()">🖨️ Print on Letterhead</button>
        </div>
        <div class="sheet-wrap">
            <div class="meta">
                <div><strong>Patient Name:</strong> <strong>{p_name}</strong> &nbsp;|&nbsp; <strong>Age/Sex:</strong> <strong>{p_age} / {p_gender}</strong></div>
                <div><strong>Token:</strong> <strong>#{p_token}</strong> &nbsp;|&nbsp; <strong>Date:</strong> <strong>{disp_date}</strong> &nbsp;|&nbsp; <strong>Time:</strong> <strong>{disp_time}</strong></div>
            </div>
            <div class="vitals">
                <strong>Vitals:</strong> &nbsp;
                BP: <strong>{bp_disp}</strong> &nbsp;&bull;&nbsp;
                Temp: <strong>{temp_disp}</strong> &nbsp;&bull;&nbsp;
                Pulse / SpO2: <strong>{pulse_disp}</strong> &nbsp;&bull;&nbsp;
                RBS: <strong>{rbs_disp}</strong>
            </div>
            <div class="clinical-box">
                <div class="clinical-row">
                    <div class="clinical-lbl">Diagnosis</div>
                    <div class="clinical-val">{diag_html}</div>
                </div>
                <div class="clinical-row">
                    <div class="clinical-lbl">Complaints</div>
                    <div class="clinical-val">{comp_html}</div>
                </div>
            </div>
            <div class="split">
                <div class="left-rx">
                    <div style="font-size:17px; font-weight:800; margin-bottom:6px; color:#000000;">℞</div>
                    <table>
                        <thead>
                            <tr>
                                <th style="width:7%; vertical-align:bottom;">#</th>
                                <th style="width:47%; vertical-align:bottom;">Medicine / Inj Name</th>
                                <th style="width:21%; vertical-align:bottom;">Dosage</th>
                                <th style="width:25%; vertical-align:bottom;">
                                    {f'<div style="font-size:11.5px; font-weight:800; color:#0f766e; margin-bottom:2px;">{html.escape(common_days_hdr)}</div>' if common_days_hdr else ''}
                                    <div>Timing</div>
                                </th>
                            </tr>
                        </thead>
                        <tbody>
                            {med_rows_html}
                        </tbody>
                    </table>
                </div>
                <div class="right-adv">
                    <div style="font-size:14px; font-weight:800; margin-bottom:6px; text-decoration:underline; color:#000000;">Advice</div>
                    <div style="font-size:13px; font-weight:600; line-height:1.45; color:#000000;">{advice_html}</div>
                </div>
            </div>
            <div style="margin-top:45px; display:flex; justify-content:flex-end; break-inside:avoid;">
                <div style="border-top:1px solid #000; padding-top:4px; min-width:180px; text-align:center; font-size:13.5px; font-weight:800;">Dr. K V Ramkumar</div>
            </div>
        </div>
    </body>
    </html>
    """
    components.html(slip_html, height=490, scrolling=True)


def render_patient_rx_search_panel(rx_list: list, station_tag: str):
    with st.expander("🔍 Search Patient OP & Prescription History (Last 30 Days)", expanded=False):
        st.caption("Enter Patient Name and/or Age to view all OP visit dates, vitals, diagnosis, complaints, medicines, advice & print prescription slip.")
        sc1, sc2, sc3 = st.columns([2.6, 1.3, 1.1])
        with sc1:
            q_name = st.text_input("Patient Name", placeholder="e.g. Sharon / Ramesh", key=f"srch_pt_nm_{station_tag}")
        with sc2:
            q_age = st.text_input("Age (Optional)", placeholder="e.g. 33", key=f"srch_pt_age_{station_tag}")
        with sc3:
            st.markdown("<div style='height:26px;'></div>", unsafe_allow_html=True)
            st.button("🔍 Search", key=f"srch_btn_{station_tag}", use_container_width=True)

        nm_clean = q_name.strip().lower()
        age_clean = "".join(ch for ch in q_age.strip() if ch.isdigit())

        if nm_clean or age_clean:
            cutoff_iso = (today_ist() - timedelta(days=30)).strftime("%Y-%m-%d")
            matches = []
            for r in (rx_list or []):
                r_date_iso = normalize_iso_date(r.get("date", ""))
                if r_date_iso and r_date_iso < cutoff_iso:
                    continue
                r_nm = str(r.get("patient_name", "")).strip().lower()
                r_age_digits = "".join(ch for ch in str(r.get("age", "")).strip() if ch.isdigit())
                if nm_clean and nm_clean not in r_nm:
                    continue
                if age_clean and r_age_digits != age_clean:
                    continue
                matches.append(r)

            def _safe_tok_num(x):
                try:
                    return int(float(str(x.get("token_no", 0) or 0)))
                except Exception:
                    return 0

            matches = sorted(matches, key=lambda x: (normalize_iso_date(x.get("date", "")), _safe_tok_num(x)), reverse=True)
            if not matches:
                st.info("No matching patient records found in the last 30 days.")
            else:
                st.success(f"Found {len(matches)} OP visit(s) in the last 30 days:")
                s_rows = []
                for r in matches:
                    s_rows.append({
                        "Date": format_ddmmyyyy(r.get("date", "")),
                        "Token": f"#{r.get('token_no', '')}",
                        "Patient Name": r.get("patient_name", ""),
                        "Age / Sex": f"{r.get('age', '')} / {r.get('gender', '')}",
                        "Diagnosis": str(r.get("diagnosis", "") or "—"),
                        "Complaints": str(r.get("complaints", "") or "—"),
                        "Medicines / Inj": _format_rx_summary_text(r.get("medicines_json", [])),
                        "Advice": str(r.get("advice_notes", "") or "—"),
                    })
                st.markdown(
                    _build_mobile_responsive_table(
                        ["Date", "Token", "Patient Name", "Age / Sex", "Diagnosis", "Complaints", "Medicines / Inj", "Advice"],
                        s_rows,
                    ),
                    unsafe_allow_html=True,
                )

                pick_opts = [
                    f"{format_ddmmyyyy(r.get('date', ''))} — Token #{r.get('token_no', '')} — {r.get('patient_name', '')} (Age: {r.get('age', '')})"
                    for r in matches
                ]
                sp1, sp2 = st.columns([3.6, 1.4])
                with sp1:
                    sel_m_idx = st.selectbox(
                        "Select Visit to Print Prescription",
                        range(len(pick_opts)),
                        format_func=lambda i: pick_opts[i],
                        key=f"srch_pick_{station_tag}",
                        label_visibility="collapsed",
                    )
                with sp2:
                    if st.button("🖨️ Print Prescription", key=f"srch_pr_btn_{station_tag}", use_container_width=True):
                        st.session_state[f"_srch_print_obj_{station_tag}"] = matches[sel_m_idx]
                        st.rerun()

                if st.session_state.get(f"_srch_print_obj_{station_tag}"):
                    p_obj = st.session_state[f"_srch_print_obj_{station_tag}"]
                    sh1, sh2 = st.columns([4.5, 1.0])
                    with sh1:
                        st.markdown(f"**🖨️ Prescription Slip — {p_obj.get('patient_name')} ({format_ddmmyyyy(p_obj.get('date', ''))}, Token #{p_obj.get('token_no')})**")
                    with sh2:
                        if st.button("✖ Close", key=f"srch_close_pr_{station_tag}", use_container_width=True):
                            st.session_state[f"_srch_print_obj_{station_tag}"] = None
                            st.rerun()
                    render_letterhead_prescription_print(p_obj)

# =============================================================================
# STATION A: RECEPTION DESK (?station=reception)
# =============================================================================
if STATION_MODE == "reception":
    render_login_gate(station_label="Reception Desk", allow_doctor_mode=False)

    today_s = today_ist().strftime("%Y-%m-%d")
    remote_epoch = int(st.session_state.get("_remote_epoch", 0))
    all_res = _fetch_remote_sheet_data(APPS_SCRIPT_URL, remote_epoch)
    remote_rx = all_res.get("prescriptions", []) if isinstance(all_res, dict) else []

    if "rec_local_rx" not in st.session_state or st.session_state.get("_rec_epoch_loaded") != remote_epoch:
        st.session_state["rec_local_rx"] = list(remote_rx)
        st.session_state["_rec_epoch_loaded"] = remote_epoch

    all_rx = st.session_state.get("rec_local_rx", [])

    ru1, ru_th, ru2, ru3 = st.columns([3.7, 1.1, 1.4, 1.4])
    with ru1:
        _r_user = st.session_state.get("staff_locked_user") or st.session_state.get("auth_user", "Reception")
        st.caption(f"Logged in: **{_r_user}** (RECEPTION) • Date: **{today_ist().strftime('%d-%m-%Y')}**")
    with ru_th:
        pass  # theme toggle removed
    with ru2:
        if st.button("🔄 Refresh", key="rec_ref_btn", use_container_width=True):
            st.session_state["_remote_epoch"] = remote_epoch + 1
            st.session_state["_rec_form_ver"] = int(st.session_state.get("_rec_form_ver", 0)) + 1
            st.session_state["_rec_fresh_print_rx"] = None
            st.session_state["_rec_edit_target_id"] = None
            _trigger_bg_hub_refresh(APPS_SCRIPT_URL, int(st.session_state.get("_remote_epoch", 0)) + 1)
            st.rerun()
    with ru3:
        if st.button("Logout", key="rec_logout_btn", use_container_width=True):
            st.session_state["auth_role"] = None
            st.session_state["auth_user"] = None
            st.session_state["staff_locked_user"] = None
            st.session_state["staff_session_locked"] = False
            st.rerun()

    render_patient_rx_search_panel(all_rx, "reception")

    doc_ready_at_rec = [
        r for r in all_rx
        if normalize_iso_date(r.get("date", "")) == today_s
        and str(r.get("status", "")).strip().upper() in ("READY_FOR_PHARMACY", "PENDING_PHARMACY")
    ]
    if doc_ready_at_rec:
        with st.container(border=True):
            st.markdown(f"#### 🩺 Doctor Completed Prescriptions ({len(doc_ready_at_rec)}) — Print Backup at Reception")
            st.caption("Doctor forwarded these prescriptions to both Reception & Pharmacy. Print here anytime if Pharmacy printer/PC is down.")
            rec_doc_opts = [
                f"Token #{r.get('token_no')} — {r.get('patient_name')} ({r.get('age')}/{r.get('gender')}) | Diagnosis: {r.get('diagnosis') or '-'}"
                for r in reversed(doc_ready_at_rec)
            ]
            rev_doc_ready = list(reversed(doc_ready_at_rec))
            rd1, rd2 = st.columns([3.8, 1.4])
            with rd1:
                sel_rd_idx = st.selectbox(
                    "Select Doctor Prescription to Print",
                    range(len(rec_doc_opts)),
                    format_func=lambda i: rec_doc_opts[i],
                    key="rec_doc_rx_sel",
                    label_visibility="collapsed",
                )
            with rd2:
                if st.button("🖨️ Print Doctor Rx", key="rec_print_doc_rx_btn", type="primary", use_container_width=True):
                    st.session_state["_rec_fresh_print_rx"] = rev_doc_ready[sel_rd_idx]
                    st.rerun()

    if st.session_state.get("_rec_last_fwd_msg"):
        st.success(st.session_state.pop("_rec_last_fwd_msg"))

    next_preview_tok = _next_token_for_date(all_rx, today_s)
    st.session_state[f"_local_max_tok_{today_s}"] = next_preview_tok - 1

    st.caption(f"Next Token Today: **#{next_preview_tok}** (Resets automatically to #1 on new date) — Enter details & patient complaints, then click **Dr Forward**.")

    _rec_fver = int(st.session_state.get("_rec_form_ver", 0))
    with st.form(f"reception_entry_form_v{_rec_fver}", clear_on_submit=False):
        c1, c2, c3, c4 = st.columns([3, 1.1, 1.3, 2.2])
        with c1:
            rec_name = st.text_input("Patient Name*", placeholder="Enter patient full name", key=f"rec_nm_v{_rec_fver}")
        with c2:
            rec_age = st.text_input("Age*", placeholder="e.g. 42 Y", key=f"rec_age_v{_rec_fver}")
        with c3:
            rec_gender = st.selectbox("Sex", ["Male", "Female", "Other"], key=f"rec_sex_v{_rec_fver}")
        with c4:
            rec_doc = st.text_input("Doctor", value=DEFAULT_DOCTOR_NAME, key=f"rec_doc_v{_rec_fver}")

        v1, v2, v3, v4 = st.columns(4)
        with v1:
            rec_bp = st.text_input("BP (mmHg)", placeholder="120/80", key=f"rec_bp_v{_rec_fver}")
        with v2:
            rec_temp = st.text_input("Temp (°F)", placeholder="98.6", key=f"rec_tmp_v{_rec_fver}")
        with v3:
            rec_pulse = st.text_input("Pulse / SpO2", placeholder="78 / 99%", key=f"rec_pls_v{_rec_fver}")
        with v4:
            rec_rbs = st.text_input("RBS (mg/dL)", placeholder="110", key=f"rec_rbs_v{_rec_fver}")

        rec_complaints = st.text_input(
            "Complaints (Patient Symptoms)",
            placeholder="e.g. Fever since 2 days, body pains, cough...",
            key=f"rec_comp_v{_rec_fver}",
        )

        btn_c1, btn_c2 = st.columns([3.2, 1.5])
        with btn_c1:
            fwd_clicked = st.form_submit_button("➡️ Dr Forward", type="primary", use_container_width=True)
        with btn_c2:
            fresh_print_clicked = st.form_submit_button("🖨️ Print OP Slip", use_container_width=True)

    if fresh_print_clicked:
        p_clean_pr = rec_name.strip()
        if not p_clean_pr:
            st.warning("Enter Patient Name above to print OP Slip.")
        else:
            st.session_state["_rec_fresh_print_rx"] = {
                "patient_name": p_clean_pr,
                "age": rec_age.strip(),
                "gender": rec_gender,
                "date": today_s,
                "token_no": next_preview_tok,
                "bp": rec_bp.strip(),
                "temp": rec_temp.strip(),
                "pulse_spo2": rec_pulse.strip(),
                "rbs": rec_rbs.strip(),
                "diagnosis": "",
                "complaints": rec_complaints.strip(),
                "medicines_json": [],
                "advice_notes": "",
            }
            st.rerun()

    if fwd_clicked:
        p_clean = rec_name.strip()
        if not p_clean:
            st.warning("Please enter Patient Name.")
        else:
            dedup_sig = hashlib.md5(f"{today_s}|{p_clean.lower()}|{rec_age.strip()}|{rec_bp.strip()}".encode()).hexdigest()
            now_ts = datetime.now().timestamp()
            last_sig = st.session_state.get("_rec_last_sig", "")
            last_ts = float(st.session_state.get("_rec_last_ts", 0.0))
            if dedup_sig == last_sig and (now_ts - last_ts) < 6.0:
                st.info("Already forwarded to Doctor.")
            else:
                st.session_state["_rec_last_sig"] = dedup_sig
                st.session_state["_rec_last_ts"] = now_ts
                assigned_tok = _next_token_for_date(all_rx, today_s, commit=True)
                new_item = {
                    "entry_id": f"RX-{today_s.replace('-', '')}-{assigned_tok}",
                    "token_no": assigned_tok,
                    "date": today_s,
                    "patient_name": p_clean,
                    "age": rec_age.strip(),
                    "gender": rec_gender,
                    "bp": rec_bp.strip(),
                    "temp": rec_temp.strip(),
                    "pulse_spo2": rec_pulse.strip(),
                    "rbs": rec_rbs.strip(),
                    "diagnosis": "",
                    "complaints": rec_complaints.strip(),
                    "doctor_name": rec_doc.strip() or DEFAULT_DOCTOR_NAME,
                    "status": "WAITING_DOCTOR",
                    "created_at": now_ist_str(),
                    "updated_at": now_ist_str(),
                }
                st.session_state["rec_local_rx"] = all_rx + [new_item]
                st.session_state["_rec_fresh_print_rx"] = None
                st.session_state["_rec_last_fwd_msg"] = f"✅ Forwarded to Doctor! Token #{assigned_tok} — {p_clean}"
                st.session_state["_rec_form_ver"] = _rec_fver + 1
                def _rec_post_and_refresh(pl_dict, next_ep):
                    _sync_post_backend(pl_dict)
                    _trigger_bg_hub_refresh(APPS_SCRIPT_URL, next_ep)

                threading.Thread(
                    target=_rec_post_and_refresh,
                    args=(
                        {
                            "action": "reception_forward_patient",
                            "entry_id": new_item["entry_id"],
                            "date": format_ddmmyyyy(today_s),
                            "token_no": assigned_tok,
                            "patient_name": p_clean,
                            "age": rec_age.strip(),
                            "gender": rec_gender,
                            "doctor_name": rec_doc.strip() or DEFAULT_DOCTOR_NAME,
                            "bp": rec_bp.strip(),
                            "temp": rec_temp.strip(),
                            "pulse_spo2": rec_pulse.strip(),
                            "rbs": rec_rbs.strip(),
                            "diagnosis": "",
                            "complaints": rec_complaints.strip(),
                            "actor_name": _r_user,
                        },
                        int(st.session_state.get("_remote_epoch", 0)) + 1,
                    ),
                    daemon=True,
                ).start()
                st.rerun()

    if st.session_state.get("_rec_fresh_print_rx"):
        with st.container(border=True):
            fp_h1, fp_h2 = st.columns([4.5, 1.0])
            with fp_h1:
                _fp_obj = st.session_state["_rec_fresh_print_rx"]
                st.markdown(f"#### 🖨️ Prescription / OP Slip Preview — Token #{_fp_obj.get('token_no')} ({_fp_obj.get('patient_name')})")
            with fp_h2:
                if st.button("✖ Close", key="close_rec_fresh_print", use_container_width=True):
                    st.session_state["_rec_fresh_print_rx"] = None
                    st.rerun()
            render_letterhead_prescription_print(st.session_state["_rec_fresh_print_rx"])

    def _friendly_status(st_raw: str) -> str:
        s = str(st_raw or "").strip().upper()
        if s == "WAITING_DOCTOR":
            return "✅ Forwarded to Doctor (Waiting)"
        if s == "READY_FOR_PHARMACY":
            return "💊 Doctor Done -> At Reception & Pharmacy"
        if s == "PENDING_PHARMACY":
            return "⏳ Pending at Pharmacy"
        if s == "COMPLETED":
            return "✔️ Completed"
        return s or "✅ Forwarded"

    today_q = [r for r in all_rx if normalize_iso_date(r.get("date", "")) == today_s]
    st.markdown(f"#### Today's OP Queue ({format_ddmmyyyy(today_s)}) — {len(today_q)} Patients")
    if today_q:
        rec_rev_list = list(reversed(today_q))
        q_rows = []
        for r in rec_rev_list:
            q_rows.append({
                "Token": f"#{r.get('token_no', '')}",
                "Patient Name": r.get("patient_name", ""),
                "Age / Sex": f"{r.get('age', '')} / {r.get('gender', '')}",
                "BP": r.get("bp", "") or "-",
                "Temp": r.get("temp", "") or "-",
                "Complaints": str(r.get("complaints", "") or "-"),
                "Diagnosis": str(r.get("diagnosis", "") or "-"),
                "Status": _friendly_status(r.get("status", "")),
            })
        st.markdown(
            _build_mobile_responsive_table(
                ["Token", "Patient Name", "Age / Sex", "BP", "Temp", "Complaints", "Diagnosis", "Status"],
                q_rows,
            ),
            unsafe_allow_html=True,
        )

        rec_action_opts = [
            f"Token #{r.get('token_no', '')} — {r.get('patient_name', '')} ({_friendly_status(r.get('status', ''))})"
            for r in rec_rev_list
        ]
        ra1, ra2, ra3, ra4 = st.columns([3.2, 1.3, 1.2, 1.3])
        with ra1:
            rec_sel_idx = st.selectbox(
                "Select OP Entry",
                range(len(rec_action_opts)),
                format_func=lambda i: rec_action_opts[i],
                key="rec_manage_sel",
                label_visibility="collapsed",
            )
        chosen_rec_op = rec_rev_list[rec_sel_idx]
        chosen_rec_eid = str(chosen_rec_op.get("entry_id", "")).strip()

        with ra2:
            if st.button("✏️ Edit / Resend", key="rec_edit_op_btn", use_container_width=True):
                cur_ed = st.session_state.get("_rec_edit_target_id")
                st.session_state["_rec_edit_target_id"] = None if cur_ed == chosen_rec_eid else chosen_rec_eid
                st.rerun()
        with ra3:
            if st.button("🖨️ Print Slip / Rx", key="rec_print_sel_btn", use_container_width=True):
                st.session_state["_rec_fresh_print_rx"] = chosen_rec_op
                st.rerun()
        with ra4:
            if st.button("🗑️ Delete OP", key="rec_del_op_btn", use_container_width=True):
                st.session_state["rec_local_rx"] = [
                    r for r in all_rx if str(r.get("entry_id", "")).strip() != chosen_rec_eid
                ]
                if st.session_state.get("_rec_edit_target_id") == chosen_rec_eid:
                    st.session_state["_rec_edit_target_id"] = None
                _trigger_bg_hub_refresh(APPS_SCRIPT_URL, int(st.session_state.get("_remote_epoch", 0)) + 1)
                threading.Thread(
                    target=_sync_post_backend,
                    args=({
                        "action": "delete_prescription",
                        "sheet_name": "OP_Prescriptions",
                        "entry_id": chosen_rec_eid,
                        "token_no": chosen_rec_op.get("token_no", ""),
                        "date": today_s,
                        "actor_name": _r_user,
                    },),
                    daemon=True,
                ).start()
                st.toast(f"Deleted Token #{chosen_rec_op.get('token_no')} ({chosen_rec_op.get('patient_name')})")
                st.rerun()

        if st.session_state.get("_rec_edit_target_id") == chosen_rec_eid:
            with st.container(border=True):
                st.markdown(f"**✏️ Edit & Resend to Doctor — Token #{chosen_rec_op.get('token_no')} (Same Token Retained)**")
                with st.form(f"rec_edit_form_{chosen_rec_eid}", clear_on_submit=False):
                    ec1, ec2, ec3, ec4 = st.columns([3, 1.1, 1.3, 2.2])
                    with ec1:
                        ed_name = st.text_input("Patient Name*", value=str(chosen_rec_op.get("patient_name", "")))
                    with ec2:
                        ed_age = st.text_input("Age*", value=str(chosen_rec_op.get("age", "")))
                    with ec3:
                        g_list = ["Male", "Female", "Other"]
                        cur_sex = str(chosen_rec_op.get("gender", "Male"))
                        ed_sex = st.selectbox("Sex", g_list, index=g_list.index(cur_sex) if cur_sex in g_list else 0)
                    with ec4:
                        ed_doc = st.text_input("Doctor", value=str(chosen_rec_op.get("doctor_name", DEFAULT_DOCTOR_NAME)))

                    ev1, ev2, ev3, ev4 = st.columns(4)
                    with ev1:
                        ed_bp = st.text_input("BP (mmHg)", value=str(chosen_rec_op.get("bp", "")))
                    with ev2:
                        ed_temp = st.text_input("Temp (°F)", value=str(chosen_rec_op.get("temp", "")))
                    with ev3:
                        ed_pulse = st.text_input("Pulse / SpO2", value=str(chosen_rec_op.get("pulse_spo2", "")))
                    with ev4:
                        ed_rbs = st.text_input("RBS (mg/dL)", value=str(chosen_rec_op.get("rbs", "")))

                    ed_comp = st.text_input("Complaints (Patient Symptoms)", value=str(chosen_rec_op.get("complaints", "")))

                    es1, es2 = st.columns([3, 1])
                    with es1:
                        resend_clicked = st.form_submit_button(
                            f"💾 Save & Resend Token #{chosen_rec_op.get('token_no')} to Doctor",
                            type="primary",
                            use_container_width=True,
                        )
                    with es2:
                        cancel_ed = st.form_submit_button("Cancel", use_container_width=True)

                if cancel_ed:
                    st.session_state["_rec_edit_target_id"] = None
                    st.rerun()

                if resend_clicked:
                    if not ed_name.strip():
                        st.warning("Patient Name cannot be empty.")
                    else:
                        new_list = []
                        updated_obj = None
                        for r in all_rx:
                            if str(r.get("entry_id", "")).strip() == chosen_rec_eid:
                                rc = dict(r)
                                rc.update({
                                    "patient_name": ed_name.strip(),
                                    "age": ed_age.strip(),
                                    "gender": ed_sex,
                                    "doctor_name": ed_doc.strip() or DEFAULT_DOCTOR_NAME,
                                    "bp": ed_bp.strip(),
                                    "temp": ed_temp.strip(),
                                    "pulse_spo2": ed_pulse.strip(),
                                    "rbs": ed_rbs.strip(),
                                    "complaints": ed_comp.strip(),
                                    "status": "WAITING_DOCTOR",
                                })
                                updated_obj = rc
                                new_list.append(rc)
                            else:
                                new_list.append(r)
                        st.session_state["rec_local_rx"] = new_list
                        st.session_state["_rec_edit_target_id"] = None
                        st.session_state["_rec_last_fwd_msg"] = f"✅ Updated & Resent Token #{chosen_rec_op.get('token_no')} — {ed_name.strip()} to Doctor!"
                        _trigger_bg_hub_refresh(APPS_SCRIPT_URL, int(st.session_state.get("_remote_epoch", 0)) + 1)
                        threading.Thread(
                            target=_sync_post_backend,
                            args=({
                                "action": "update_prescription",
                                "sheet_name": "OP_Prescriptions",
                                "entry_id": chosen_rec_eid,
                                "token_no": chosen_rec_op.get("token_no"),
                                "date": today_s,
                                "patient_name": ed_name.strip(),
                                "age": ed_age.strip(),
                                "gender": ed_sex,
                                "doctor_name": ed_doc.strip() or DEFAULT_DOCTOR_NAME,
                                "bp": ed_bp.strip(),
                                "temp": ed_temp.strip(),
                                "pulse_spo2": ed_pulse.strip(),
                                "rbs": ed_rbs.strip(),
                                "complaints": ed_comp.strip(),
                                "status": "WAITING_DOCTOR",
                                "data": updated_obj or {},
                                "actor_name": _r_user,
                            },),
                            daemon=True,
                        ).start()
                        st.rerun()
    else:
        st.info("No OP patients registered today yet. First patient will be Token #1.")

    with st.expander("📅 1-Month OP History (Last 30 Days)", expanded=False):
        one_m_ago = today_ist() - timedelta(days=30)
        h_date = st.date_input(
            "Select Date",
            value=today_ist() - timedelta(days=1),
            min_value=one_m_ago,
            max_value=today_ist(),
            format="DD/MM/YYYY",
            key="rec_hist_date",
        )
        h_iso = h_date.strftime("%Y-%m-%d")
        h_list = [r for r in all_rx if normalize_iso_date(r.get("date", "")) == h_iso]
        if h_list:
            h_rows = [{
                "Token": f"#{r.get('token_no', '')}",
                "Patient Name": r.get("patient_name", ""),
                "Age / Sex": f"{r.get('age', '')} / {r.get('gender', '')}",
                "Diagnosis": r.get("diagnosis", "") or "-",
                "Complaints": r.get("complaints", "") or "-",
                "Medicines / Inj": _format_rx_summary_text(r.get("medicines_json", [])),
                "Status": _friendly_status(r.get("status", "")),
            } for r in h_list]
            st.markdown(
                _build_mobile_responsive_table(
                    ["Token", "Patient Name", "Age / Sex", "Diagnosis", "Complaints", "Medicines / Inj", "Status"],
                    h_rows,
                ),
                unsafe_allow_html=True,
            )
        else:
            st.info(f"No OP records found on {h_date.strftime('%d/%m/%Y')}.")

    st.stop()

# =============================================================================
# STATION B: DOCTOR CONSULTATION (?station=doctor)
# =============================================================================
if STATION_MODE == "doctor":
    render_login_gate(station_label="Doctor Consultation Desk", allow_doctor_mode=True)

    today_s = today_ist().strftime("%Y-%m-%d")
    remote_epoch = int(st.session_state.get("_remote_epoch", 0))
    all_res = _fetch_remote_sheet_data(APPS_SCRIPT_URL, remote_epoch)
    remote_rx = all_res.get("prescriptions", []) if isinstance(all_res, dict) else []

    if "dr_local_rx" not in st.session_state or st.session_state.get("_dr_epoch_loaded") != remote_epoch:
        st.session_state["dr_local_rx"] = list(remote_rx)
        st.session_state["_dr_epoch_loaded"] = remote_epoch

    all_rx = st.session_state.get("dr_local_rx", [])

    waiting_list = [
        r for r in all_rx
        if str(r.get("status", "")).strip().upper() == "WAITING_DOCTOR"
        and normalize_iso_date(r.get("date", "")) == today_s
    ]
    def _tok_sort(item):
        try:
            return int(float(str(item.get("token_no", 0) or 0)))
        except Exception:
            return 9999
    waiting_list = sorted(waiting_list, key=_tok_sort)

    du1, du_th, du2, du3 = st.columns([3.7, 1.1, 1.4, 1.4])
    with du1:
        _d_user = st.session_state.get("auth_user", DEFAULT_DOCTOR_NAME)
        st.caption(f"Logged in: **{_d_user}** • Date: **{today_ist().strftime('%d-%m-%Y')}**")
    with du_th:
        pass  # theme toggle removed
    with du2:
        if st.button("🔄 Refresh Queue", key="dr_ref_btn", use_container_width=True):
            st.session_state["_remote_epoch"] = remote_epoch + 1
            st.session_state["_dr_form_ver"] = int(st.session_state.get("_dr_form_ver", 0)) + 1
            st.session_state["_dr_edit_rx_id"] = None
            st.session_state["dr_show_print"] = False
            for k in list(st.session_state.keys()):
                if str(k).startswith("dr_meds_df_") or str(k).startswith("dr_rx_lines_") or str(k).startswith("dr_rx_common_days_") or str(k).startswith("dr_live_print_open_"):
                    del st.session_state[k]
            _trigger_bg_hub_refresh(APPS_SCRIPT_URL, int(st.session_state.get("_remote_epoch", 0)) + 1)
            st.rerun()
    with du3:
        if st.button("Logout", key="dr_logout_btn", use_container_width=True):
            st.session_state["auth_role"] = None
            st.session_state["auth_user"] = None
            st.session_state["staff_locked_user"] = None
            st.session_state["staff_session_locked"] = False
            st.rerun()

    render_patient_rx_search_panel(all_rx, "doctor")
    render_medicine_manager()

    if st.session_state.get("_dr_last_fwd_msg"):
        st.success(st.session_state.pop("_dr_last_fwd_msg"))

    _dr_fver = int(st.session_state.get("_dr_form_ver", 0))
    d_top1, d_top2 = st.columns([3.8, 2.2])
    with d_top1:
        dr_source = st.radio(
            "Source",
            [f"📋 Reception Queue ({len(waiting_list)})", "✍️ Walk-in / Reception Leave"],
            horizontal=True,
            label_visibility="collapsed",
        )
    with d_top2:
        dr_name_val = st.text_input("Doctor", value=DEFAULT_DOCTOR_NAME, label_visibility="collapsed", key=f"dr_doc_nm_v{_dr_fver}")

    selected_rx = None
    is_walkin = dr_source.startswith("✍️")
    if not is_walkin:
        if not waiting_list:
            st.info("No patients waiting in today's Reception Queue right now. Switch to **Walk-in / Reception Leave** above if Reception is on leave.")
        else:
            w_labels = [
                f"Token #{r.get('token_no')} — {r.get('patient_name')} ({r.get('age')}/{r.get('gender')}) | BP: {r.get('bp') or '-'}"
                for r in waiting_list
            ]
            w_idx = st.selectbox("Select Patient from Queue", range(len(w_labels)), format_func=lambda i: w_labels[i], key=f"dr_q_sel_v{_dr_fver}")
            selected_rx = waiting_list[w_idx]

    if selected_rx or is_walkin:
        rx_key = f"tok_{selected_rx.get('token_no')}_{selected_rx.get('patient_name')}_v{_dr_fver}" if selected_rx else f"walkin_v{_dr_fver}"

        rx_lines_key = f"dr_rx_lines_{rx_key}"
        rx_days_key = f"dr_rx_common_days_{rx_key}"
        if rx_lines_key not in st.session_state:
            st.session_state[rx_lines_key] = [
                {"name": "", "dosage": "", "food": ""},
                {"name": "", "dosage": "", "food": ""},
                {"name": "", "dosage": "", "food": ""},
                {"name": "", "dosage": "", "food": ""},
            ]
        if rx_days_key not in st.session_state:
            st.session_state[rx_days_key] = 5

        with st.form(f"doctor_consult_form_{rx_key}", clear_on_submit=False):
            st.markdown('<div class="vitals-strip">', unsafe_allow_html=True)
            p1, p2, p3, v1, v2, v3, v4 = st.columns([2.4, 0.9, 1.0, 1.1, 1.0, 1.3, 1.1])
            with p1:
                pt_name = st.text_input("Patient Name*", value=str(selected_rx.get("patient_name", "")) if selected_rx else "", key=f"dr_pt_{rx_key}")
            with p2:
                pt_age = st.text_input("Age", value=str(selected_rx.get("age", "")) if selected_rx else "", key=f"dr_age_{rx_key}")
            with p3:
                g_opts = ["Male", "Female", "Other"]
                cur_g = str(selected_rx.get("gender", "Male")) if selected_rx else "Male"
                pt_gender = st.selectbox("Sex", g_opts, index=g_opts.index(cur_g) if cur_g in g_opts else 0, key=f"dr_sex_{rx_key}")
            with v1:
                pt_bp = st.text_input("BP", value=str(selected_rx.get("bp", "")) if selected_rx else "", placeholder="120/80", key=f"dr_bp_{rx_key}")
            with v2:
                pt_temp = st.text_input("Temp", value=str(selected_rx.get("temp", "")) if selected_rx else "", placeholder="98.6", key=f"dr_tmp_{rx_key}")
            with v3:
                pt_pulse = st.text_input("Pulse/SpO2", value=str(selected_rx.get("pulse_spo2", "")) if selected_rx else "", placeholder="78/99%", key=f"dr_pls_{rx_key}")
            with v4:
                pt_rbs = st.text_input("RBS", value=str(selected_rx.get("rbs", "")) if selected_rx else "", placeholder="110", key=f"dr_rbs_{rx_key}")
            st.markdown('</div>', unsafe_allow_html=True)

            dc1, dc2 = st.columns(2)
            with dc1:
                pt_diagnosis = st.text_area(
                    "Diagnosis",
                    value=str(selected_rx.get("diagnosis", "") or "") if selected_rx else "",
                    height=68,
                    placeholder="Type diagnosis / clinical findings...",
                    key=f"dr_diag_{rx_key}",
                )
            with dc2:
                pt_complaints = st.text_area(
                    "Complaints",
                    value=str(selected_rx.get("complaints", "") or "") if selected_rx else "",
                    height=68,
                    placeholder="Patient complaints / symptoms...",
                    key=f"dr_comp_{rx_key}",
                )

            _ask_panel_key = f"dr_ask_panel_open_{rx_key}"

            # Compact single-row header: Left = ℞ | Right = Ask Me button (directly below Complaints)
            rx_top_l, rx_top_r = st.columns([3.2, 0.8])
            with rx_top_l:
                st.markdown("<div style='font-size:1.25rem;font-weight:800;margin:2px 0 0 0;'>℞</div>", unsafe_allow_html=True)
            with rx_top_r:
                _ask_btn_clicked = st.form_submit_button("💬 Ask Me", use_container_width=True)

            left_rx_col, right_adv_col = st.columns([3.45, 0.55])
            with left_rx_col:
                _rx_json_widget_key = f"dr_rx_json_payload_{rx_key}"
                _init_payload_json = json.dumps({
                    "days": st.session_state[rx_days_key],
                    "lines": st.session_state[rx_lines_key],
                })
                rx_json_raw = st.text_input(
                    "RX_DATA_SYNC",
                    value=_init_payload_json,
                    key=_rx_json_widget_key,
                    label_visibility="collapsed",
                )
                st.markdown(f"""
                <style>
                div[data-testid="stTextInput"]:has(input[aria-label="RX_DATA_SYNC"]) {{
                    position: absolute !important;
                    left: -9999px !important;
                    width: 1px !important;
                    height: 1px !important;
                    opacity: 0 !important;
                    pointer-events: none !important;
                }}
                </style>
                """, unsafe_allow_html=True)

                _safe_init_b64 = base64.b64encode(_init_payload_json.encode("utf-8")).decode("utf-8")
                components.html(
                    f"""
                    <!DOCTYPE html>
                    <html>
                    <head>
                    <meta charset="utf-8">
                    <style>
                        :root {{
                            --bg-bar: #f0fdfa;
                            --border-bar: #99f6e4;
                            --lbl-color: #0f766e;
                            --pill-bg: #ffffff;
                            --pill-border: #64748b;
                            --pill-text: #0f172a;
                            --pill-hover-bg: #ccfbf1;
                            --pill-sel-bg: #0f766e;
                            --pill-sel-border: #0f766e;
                            --pill-sel-text: #ffffff;
                            --dot-border: #475569;
                            --days-bg: #ffffff;
                            --days-text: #0f172a;
                            --row-border: #64748b;
                            --row-active-bg: #e6f4f1;
                            --inp-text: #0f172a;
                            --inp-placeholder: #94a3b8;
                            --badge-bg: #f1f5f9;
                            --badge-border: #94a3b8;
                            --badge-text: #0f172a;
                            --badge-empty-text: #64748b;
                            --badge-empty-border: #cbd5e1;
                            --add-bg: #f0fdfa;
                            --add-text: #0f766e;
                        }}
                        body.dark-theme {{
                            --bg-bar: rgba(15, 118, 110, 0.18);
                            --border-bar: rgba(94, 234, 212, 0.38);
                            --lbl-color: #5eead4;
                            --pill-bg: #18181b;
                            --pill-border: rgba(255,255,255,0.22);
                            --pill-text: #f4f4f5;
                            --pill-hover-bg: rgba(20, 184, 166, 0.22);
                            --pill-sel-bg: #0f766e;
                            --pill-sel-border: #5eead4;
                            --pill-sel-text: #ffffff;
                            --dot-border: #94a3b8;
                            --days-bg: #18181b;
                            --days-text: #ffffff;
                            --row-border: rgba(255,255,255,0.16);
                            --row-active-bg: rgba(20, 184, 166, 0.15);
                            --inp-text: #ffffff;
                            --inp-placeholder: rgba(255,255,255,0.38);
                            --badge-bg: #27272a;
                            --badge-border: rgba(94, 234, 212, 0.38);
                            --badge-text: #ccfbf1;
                            --badge-empty-text: rgba(255,255,255,0.42);
                            --badge-empty-border: rgba(255,255,255,0.15);
                            --add-bg: rgba(15, 118, 110, 0.22);
                            --add-text: #5eead4;
                        }}
                        * {{ box-sizing: border-box; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }}
                        body {{ margin: 0; padding: 2px 2px 14px 2px; background: transparent; color: var(--inp-text); }}
                        .rx-top-bar {{
                            background: var(--bg-bar);
                            border: 1px solid var(--border-bar);
                            border-radius: 10px;
                            padding: 8px 10px;
                            margin-bottom: 5px;
                        }}
                        .rx-bar-row {{
                            display: flex;
                            flex-wrap: wrap;
                            align-items: center;
                            gap: 5px;
                            margin-bottom: 6px;
                        }}
                        .rx-bar-row:last-child {{ margin-bottom: 0; }}
                        .rx-grp-lbl {{
                            font-size: 11.5px;
                            font-weight: 800;
                            color: var(--lbl-color);
                            text-transform: uppercase;
                            margin-right: 3px;
                            white-space: nowrap;
                        }}
                        .rx-radio-pill {{
                            display: inline-flex;
                            align-items: center;
                            gap: 4px;
                            background: var(--pill-bg);
                            border: 1px solid var(--pill-border);
                            border-radius: 7px;
                            padding: 4px 8px;
                            font-size: 12px;
                            font-weight: 700;
                            color: var(--pill-text);
                            cursor: pointer;
                            user-select: none;
                            transition: all 0.1s ease;
                        }}
                        .rx-radio-pill:hover {{
                            border-color: #14b8a6;
                            background: var(--pill-hover-bg);
                        }}
                        .rx-radio-pill.selected {{
                            background: var(--pill-sel-bg);
                            border-color: var(--pill-sel-border);
                            color: var(--pill-sel-text);
                        }}
                        .rx-radio-dot {{
                            width: 10px;
                            height: 10px;
                            border-radius: 50%;
                            border: 2px solid var(--dot-border);
                            display: inline-block;
                        }}
                        .rx-radio-pill.selected .rx-radio-dot {{
                            border-color: #ffffff;
                            background: #5eead4;
                        }}
                        .days-box-wrap {{
                            display: inline-flex;
                            align-items: center;
                            gap: 4px;
                            background: var(--days-bg);
                            border: 1.5px solid #0f766e;
                            border-radius: 7px;
                            padding: 3px 8px;
                            margin-left: auto;
                        }}
                        .days-box-wrap input {{
                            width: 38px;
                            background: transparent;
                            border: none;
                            color: var(--days-text);
                            font-weight: 800;
                            font-size: 13.5px;
                            text-align: center;
                            outline: none;
                        }}
                        .days-box-wrap span {{
                            font-size: 12px;
                            font-weight: 800;
                            color: var(--lbl-color);
                        }}
                        .rx-line-row {{
                            display: flex;
                            align-items: center;
                            gap: 6px;
                            padding: 5px 7px;
                            margin-bottom: 5px;
                            border-bottom: 1px solid var(--row-border);
                            border-radius: 7px;
                            transition: background 0.1s ease;
                        }}
                        .rx-line-row.active-line {{
                            background: var(--row-active-bg);
                            border-bottom: 1.5px solid #14b8a6;
                        }}
                        .line-num {{
                            width: 20px;
                            font-size: 12.5px;
                            font-weight: 800;
                            color: var(--lbl-color);
                            text-align: center;
                            flex-shrink: 0;
                        }}
                        .med-inp {{
                            flex: 1 1 auto;
                            min-width: 140px;
                            background: transparent;
                            border: none;
                            border-bottom: 1px dashed var(--row-border);
                            color: var(--inp-text);
                            font-size: 14px;
                            font-weight: 700;
                            padding: 3px 5px;
                            outline: none;
                        }}
                        .med-inp:focus {{
                            border-bottom: 1.5px solid #14b8a6;
                        }}
                        .med-inp::placeholder {{
                            color: var(--inp-placeholder);
                            font-weight: 400;
                            font-style: italic;
                        }}
                        .line-badges {{
                            display: inline-flex;
                            align-items: center;
                            gap: 4px;
                            flex-shrink: 0;
                        }}
                        .badge-chip {{
                            background: var(--badge-bg);
                            border: 1px solid var(--badge-border);
                            color: var(--badge-text);
                            font-size: 11.5px;
                            font-weight: 700;
                            padding: 3px 7px;
                            border-radius: 6px;
                            min-width: 44px;
                            text-align: center;
                        }}
                        .badge-chip.empty {{
                            color: var(--badge-empty-text);
                            border-color: var(--badge-empty-border);
                            font-weight: 500;
                        }}
                        .line-days-inp {{
                            width: 52px;
                            background: var(--badge-bg);
                            border: 1px solid var(--badge-empty-border);
                            color: var(--badge-text);
                            font-size: 11.5px;
                            font-weight: 700;
                            padding: 3px 4px;
                            border-radius: 6px;
                            text-align: center;
                            outline: none;
                        }}
                        .line-days-inp:focus {{
                            border-color: #14b8a6;
                        }}
                        .line-days-inp::placeholder {{
                            color: var(--badge-empty-text);
                            font-weight: 500;
                        }}
                        .del-line-btn {{
                            background: transparent;
                            border: none;
                            color: #ef4444;
                            font-size: 14px;
                            font-weight: 800;
                            cursor: pointer;
                            padding: 2px 5px;
                            border-radius: 5px;
                        }}
                        .del-line-btn:hover {{ background: rgba(239, 68, 68, 0.14); }}
                        .add-line-btn {{
                            margin-top: 6px;
                            margin-bottom: 4px;
                            background: var(--add-bg);
                            border: 1px dashed #0f766e;
                            color: var(--add-text);
                            font-size: 12.5px;
                            font-weight: 800;
                            padding: 5px 12px;
                            border-radius: 8px;
                            cursor: pointer;
                        }}
                        .add-line-btn:hover {{
                            background: #0f766e;
                            color: #ffffff;
                        }}
                    </style>
                    </head>
                    <body>
                        <div class="rx-top-bar">
                            <div class="rx-bar-row" style="justify-content:space-between; border-bottom:1px dashed var(--border-bar); padding-bottom:6px; margin-bottom:6px;">
                                <span class="rx-grp-lbl">Quick Medicine Pick (A–Z):</span>
                                <div style="display:inline-flex; align-items:center; gap:5px; flex:1; max-width:340px; position:relative;">
                                    <input type="text" id="rxLiveMedSearch" placeholder="Type 1st letter (D, N, A...) to filter..." autocomplete="off"
                                        style="width:100%; background:var(--days-bg); color:var(--days-text); border:1.5px solid #0f766e; border-radius:7px; padding:4px 8px; font-size:12.5px; font-weight:700; outline:none;" />
                                    <div id="rxMedDropList" style="display:none; position:absolute; top:30px; left:0; right:0; max-height:165px; overflow-y:auto; background:var(--days-bg); border:1.5px solid #0f766e; border-radius:7px; z-index:9999; box-shadow:0 6px 16px rgba(0,0,0,0.22);"></div>
                                </div>
                            </div>
                            <div class="rx-bar-row">
                                <span class="rx-grp-lbl">Dosage:</span>
                                <div id="dosageRadios" style="display:inline-flex;flex-wrap:wrap;gap:4px;"></div>
                                <div class="days-box-wrap" title="Common Days for all medicines">
                                    <input type="number" id="commonDaysInp" min="1" max="90" value="5" />
                                    <span id="daysSuffixLbl">Days</span>
                                </div>
                            </div>
                            <div class="rx-bar-row">
                                <span class="rx-grp-lbl">Timing / Route:</span>
                                <div id="timingRadios" style="display:inline-flex;flex-wrap:wrap;gap:4px;"></div>
                            </div>
                        </div>
                        <div id="rxLinesContainer"></div>
                        <button type="button" class="add-line-btn" onclick="addNewLine()">+ Add Medicine Line</button>

                        <script>
                        const DOSAGE_OPTS = [
                            {{ label: "Three Times (1-1-1)", val: "1-1-1" }},
                            {{ label: "Two Times (1-0-1)", val: "1-0-1" }},
                            {{ label: "Morning (1-0-0)", val: "1-0-0" }},
                            {{ label: "Night (0-0-1)", val: "0-0-1" }},
                            {{ label: "Afternoon (0-1-0)", val: "0-1-0" }},
                            {{ label: "STAT", val: "STAT" }},
                            {{ label: "Weekly Once", val: "Weekly Once" }},
                            {{ label: "Monthly Once", val: "Monthly Once" }}
                        ];
                        const TIMING_OPTS = [
                            {{ label: "After Food", val: "After Food" }},
                            {{ label: "Before Food", val: "Before Food" }},
                            {{ label: "IM", val: "IM" }},
                            {{ label: "IV", val: "IV" }},
                            {{ label: "IM / IV", val: "IM / IV" }},
                            {{ label: "SOS", val: "SOS" }}
                        ];

                        function detectParentTheme() {{ document.body.classList.remove("dark-theme"); document.body.style.backgroundColor = "#ffffff"; }}

                        let state = {{ days: 5, lines: [
                            {{ name: "", dosage: "", food: "", ml: "", custom_days: "" }},
                            {{ name: "", dosage: "", food: "", ml: "", custom_days: "" }},
                            {{ name: "", dosage: "", food: "", ml: "", custom_days: "" }},
                            {{ name: "", dosage: "", food: "", ml: "", custom_days: "" }}
                        ] }};
                        try {{
                            const decoded = JSON.parse(atob("{_safe_init_b64}"));
                            if (decoded && Array.isArray(decoded.lines)) {{
                                state = decoded;
                            }}
                        }} catch (e) {{}}

                        let activeLineIdx = 0;

                        function syncToStreamlit() {{
                            try {{
                                const parentDoc = window.parent.document;
                                const hiddenInp = parentDoc.querySelector('input[aria-label="RX_DATA_SYNC"]');
                                if (hiddenInp) {{
                                    const nativeSetter = Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, "value").set;
                                    nativeSetter.call(hiddenInp, JSON.stringify(state));
                                    hiddenInp.dispatchEvent(new Event("input", {{ bubbles: true }}));
                                    hiddenInp.dispatchEvent(new Event("change", {{ bubbles: true }}));
                                }}
                            }} catch (e) {{}}
                        }}

                        function resizeFrame() {{
                            try {{
                                if (window.frameElement) {{
                                    const h = Math.max(260, document.body.scrollHeight + 6);
                                    const fr = window.frameElement;
                                    fr.style.height = h + "px";
                                    fr.setAttribute("height", h);
                                    const box = fr.closest('[data-testid="stElementContainer"]') || fr.parentElement;
                                    if (box) {{ box.style.height = "auto"; box.style.flex = "0 0 auto"; }}
                                }}
                            }} catch (e) {{}}
                        }}

                        function renderTopRadios() {{
                            const curLine = state.lines[activeLineIdx] || {{ dosage: "", food: "" }};
                            const dWrap = document.getElementById("dosageRadios");
                            dWrap.innerHTML = "";
                            DOSAGE_OPTS.forEach(opt => {{
                                const pill = document.createElement("div");
                                pill.className = "rx-radio-pill" + (curLine.dosage === opt.val ? " selected" : "");
                                pill.innerHTML = `<span class="rx-radio-dot"></span><span>${{opt.label}}</span>`;
                                pill.onclick = () => {{
                                    if (!state.lines[activeLineIdx]) return;
                                    state.lines[activeLineIdx].dosage = (state.lines[activeLineIdx].dosage === opt.val) ? "" : opt.val;
                                    renderAll();
                                    syncToStreamlit();
                                }};
                                dWrap.appendChild(pill);
                            }});

                            const tWrap = document.getElementById("timingRadios");
                            tWrap.innerHTML = "";
                            TIMING_OPTS.forEach(opt => {{
                                const pill = document.createElement("div");
                                pill.className = "rx-radio-pill" + (curLine.food === opt.val ? " selected" : "");
                                pill.innerHTML = `<span class="rx-radio-dot"></span><span>${{opt.label}}</span>`;
                                pill.onclick = () => {{
                                    if (!state.lines[activeLineIdx]) return;
                                    state.lines[activeLineIdx].food = (state.lines[activeLineIdx].food === opt.val) ? "" : opt.val;
                                    renderAll();
                                    syncToStreamlit();
                                }};
                                tWrap.appendChild(pill);
                            }});
                            const ml = document.createElement("span");
                            ml.className = "rx-grp-lbl"; ml.style.marginLeft = "8px"; ml.textContent = "Syrup:";
                            tWrap.appendChild(ml);
                            ["5 ml", "10 ml", "15 ml", "20 ml"].forEach(v => {{
                                const b = document.createElement("div");
                                b.className = "rx-radio-pill" + (curLine.ml === v ? " selected" : "");
                                b.textContent = v;
                                b.onclick = () => {{
                                    const ln = state.lines[activeLineIdx];
                                    if (!ln) return;
                                    ln.ml = (ln.ml === v) ? "" : v;
                                    renderAll(); syncToStreamlit();
                                }};
                                tWrap.appendChild(b);
                            }});

                            const daysInp = document.getElementById("commonDaysInp");
                            daysInp.value = state.days || 5;
                            document.getElementById("daysSuffixLbl").textContent = (Number(daysInp.value) === 1) ? "Day" : "Days";
                        }}

                        function renderLines() {{
                            const container = document.getElementById("rxLinesContainer");
                            container.innerHTML = "";
                            state.lines.forEach((line, idx) => {{
                                const row = document.createElement("div");
                                row.className = "rx-line-row" + (idx === activeLineIdx ? " active-line" : "");
                                row.onclick = (e) => {{
                                    if (e.target.tagName !== "INPUT" && e.target.tagName !== "BUTTON") {{
                                        activeLineIdx = idx;
                                        renderAll();
                                    }}
                                }};

                                const num = document.createElement("span");
                                num.className = "line-num";
                                num.textContent = (idx + 1) + ".";

                                const inp = document.createElement("input");
                                inp.type = "text";
                                inp.className = "med-inp";
                                inp.placeholder = "Type Medicine / Inj Name...";
                                inp.value = line.name || "";
                                inp.onfocus = () => {{
                                    if (activeLineIdx !== idx) {{
                                        activeLineIdx = idx;
                                        renderTopRadios();
                                        document.querySelectorAll(".rx-line-row").forEach((el, rIdx) => {{
                                            el.classList.toggle("active-line", rIdx === idx);
                                        }});
                                    }}
                                }};
                                inp.oninput = (e) => {{
                                    state.lines[idx].name = e.target.value;
                                    syncToStreamlit();
                                }};

                                const badges = document.createElement("div");
                                badges.className = "line-badges";

                                const dBadge = document.createElement("span");
                                dBadge.className = "badge-chip" + (line.dosage ? "" : " empty");
                                dBadge.textContent = [line.ml, line.dosage].filter(Boolean).join(" · ") || "Dosage";

                                const tBadge = document.createElement("span");
                                tBadge.className = "badge-chip" + (line.food ? "" : " empty");
                                tBadge.textContent = line.food || "Timing";

                                const cDaysInp = document.createElement("input");
                                cDaysInp.type = "text";
                                cDaysInp.className = "line-days-inp";
                                cDaysInp.title = "Optional: Custom days for this medicine only (e.g. 10)";
                                cDaysInp.placeholder = (state.days || 5) + "d";
                                const unit = line.dosage === "Weekly Once" ? "weeks" : (line.dosage === "Monthly Once" ? "months" : "");
                                cDaysInp.value = line.custom_days || "";
                                if (unit) {{
                                    cDaysInp.placeholder = unit + "?";
                                    cDaysInp.title = "How many " + unit + "?";
                                    cDaysInp.style.width = "70px";
                                    cDaysInp.style.borderColor = "#0f766e";
                                }}
                                cDaysInp.onfocus = () => {{ activeLineIdx = idx; }};
                                cDaysInp.oninput = (e) => {{
                                    state.lines[idx].custom_days = e.target.value;
                                    syncToStreamlit();
                                }};

                                badges.appendChild(dBadge);
                                badges.appendChild(tBadge);
                                badges.appendChild(cDaysInp);
                                if (unit) {{
                                    const u = document.createElement("span");
                                    u.textContent = unit; u.style.cssText = "font-size:11.5px;font-weight:800;color:#0f766e;";
                                    badges.appendChild(u);
                                }}

                                const delBtn = document.createElement("button");
                                delBtn.type = "button";
                                delBtn.className = "del-line-btn";
                                delBtn.title = "Remove Line";
                                delBtn.textContent = "✕";
                                delBtn.onclick = () => {{
                                    if (state.lines.length > 1) {{
                                        state.lines.splice(idx, 1);
                                        if (activeLineIdx >= state.lines.length) activeLineIdx = state.lines.length - 1;
                                    }} else {{
                                        state.lines[0] = {{ name: "", dosage: "", food: "", ml: "", custom_days: "" }};
                                    }}
                                    renderAll();
                                    syncToStreamlit();
                                }};

                                row.appendChild(num);
                                row.appendChild(inp);
                                row.appendChild(badges);
                                row.appendChild(delBtn);
                                container.appendChild(row);
                            }});
                            resizeFrame();
                        }}

                        function renderAll() {{
                            renderTopRadios();
                            renderLines();
                        }}

                        function addNewLine() {{
                            state.lines.push({{ name: "", dosage: "", food: "", ml: "", custom_days: "" }});
                            activeLineIdx = state.lines.length - 1;
                            renderAll();
                            syncToStreamlit();
                            setTimeout(() => {{
                                const inputs = document.querySelectorAll(".med-inp");
                                if (inputs[activeLineIdx]) inputs[activeLineIdx].focus();
                            }}, 20);
                        }}

                        document.getElementById("commonDaysInp").addEventListener("input", (e) => {{
                            const v = parseInt(e.target.value, 10);
                            state.days = (!isNaN(v) && v > 0) ? v : 5;
                            document.getElementById("daysSuffixLbl").textContent = (state.days === 1) ? "Day" : "Days";
                            document.querySelectorAll(".line-days-inp").forEach(el => {{
                                if (!el.title.startsWith("How many")) el.placeholder = state.days + "d";
                            }});
                            syncToStreamlit();
                        }});

                        const MED_CATALOG = {json.dumps(get_medicine_list()).replace("</", "<\\/")};

                        function fillNextMedicineLine(medName) {{
                            if (!medName) return;
                            let targetIdx = state.lines.findIndex(l => !(l.name || "").trim());
                            if (targetIdx === -1) {{
                                state.lines.push({{ name: medName, dosage: "", food: "", custom_days: "" }});
                                targetIdx = state.lines.length - 1;
                            }} else {{
                                state.lines[targetIdx].name = medName;
                            }}
                            activeLineIdx = targetIdx;
                            renderAll();
                            syncToStreamlit();
                        }}

                        (function initLiveMedSearch() {{
                            const sInp = document.getElementById("rxLiveMedSearch");
                            const drop = document.getElementById("rxMedDropList");
                            if (!sInp || !drop) return;

                            function showMatches(qStr) {{
                                const q = (qStr || "").trim().toLowerCase();
                                let matches = [];
                                if (!q) {{
                                    matches = MED_CATALOG.slice();
                                }} else {{
                                    const bare = m => m.toLowerCase().replace(/^(tab|cap|inj|oint|syp|neb|sol|drop|cream|gel|spray|lotion|powder|soap), /, "");
                                    const starts = MED_CATALOG.filter(m => bare(m).startsWith(q) || m.toLowerCase().startsWith(q));
                                    const contains = MED_CATALOG.filter(m => m.toLowerCase().includes(q) && !starts.includes(m));
                                    matches = starts.concat(contains);
                                }}
                                drop.innerHTML = "";
                                if (matches.length === 0) {{
                                    const emptyDiv = document.createElement("div");
                                    emptyDiv.style.cssText = "padding:6px 10px; font-size:12px; opacity:0.7;";
                                    emptyDiv.textContent = "No matching medicine";
                                    drop.appendChild(emptyDiv);
                                }} else {{
                                    matches.slice(0, 80).forEach(m => {{
                                        const item = document.createElement("div");
                                        item.style.cssText = "padding:6px 10px; font-size:12.5px; font-weight:700; cursor:pointer; border-bottom:1px solid var(--row-border); color:var(--days-text);";
                                        item.textContent = m;
                                        item.onmouseenter = () => {{ item.style.background = "var(--pill-hover-bg)"; }};
                                        item.onmouseleave = () => {{ item.style.background = "transparent"; }};
                                        item.onmousedown = (ev) => {{
                                            ev.preventDefault();
                                            fillNextMedicineLine(m);
                                            sInp.value = "";
                                            drop.style.display = "none";
                                        }};
                                        drop.appendChild(item);
                                    }});
                                }}
                                drop.style.display = "block";
                                resizeFrame();
                            }}

                            sInp.addEventListener("focus", () => showMatches(sInp.value));
                            sInp.addEventListener("input", (e) => showMatches(e.target.value));
                            sInp.addEventListener("blur", () => {{
                                setTimeout(() => {{ drop.style.display = "none"; resizeFrame(); }}, 150);
                            }});
                        }})();

                        detectParentTheme();
                        renderAll();
                        if (window.ResizeObserver) new ResizeObserver(resizeFrame).observe(document.body);
                        window.addEventListener("load", () => {{ detectParentTheme(); syncToStreamlit(); resizeFrame(); }});
                        setTimeout(() => {{ detectParentTheme(); syncToStreamlit(); resizeFrame(); }}, 100);
                        </script>
                    </body>
                    </html>
                    """,
                    height=275,
                    scrolling=False,
                )

            with right_adv_col:
                st.markdown('<div class="rx-vertical-split">', unsafe_allow_html=True)
                st.markdown("#### 📝 Advice")
                advice_notes = st.text_area(
                    "Advice",
                    height=220,
                    placeholder="• CBC, RBS\n• X-Ray Chest\n• Review after 5 days",
                    key=f"dr_adv_{rx_key}",
                    label_visibility="collapsed",
                )
                st.markdown('</div>', unsafe_allow_html=True)

            st.markdown("<hr style='margin:14px 0 10px 0;opacity:0.25;'>", unsafe_allow_html=True)
            fc1, fc2, fc3, fc4 = st.columns([1.1, 1.7, 1.2, 1.6])
            with fc1:
                dr_fee_box = st.number_input("Dr Fees (₹)", min_value=0, step=50, value=250, key=f"dr_fee_box_{rx_key}")
            with fc2:
                st.caption("Forwards simultaneously to **Reception** & **Pharmacy**.")
            with fc3:
                dr_print_sub = st.form_submit_button("🖨️ Print Rx", use_container_width=True)
            with fc4:
                dr_fwd_sub = st.form_submit_button("💊 Forward to Reception & Pharmacy", type="primary", use_container_width=True)

        if _ask_btn_clicked:
            st.session_state[_ask_panel_key] = not bool(st.session_state.get(_ask_panel_key, False))
            st.rerun()

        if st.session_state.get(_ask_panel_key, False):
            with st.container(border=True):
                _ah1, _ah2 = st.columns([4.5, 1.0])
                with _ah1:
                    st.markdown("#### 💬 Ask Me — Doctor Desk Assistant")
                with _ah2:
                    if st.button("✖ Close", key=f"close_ask_me_{rx_key}", use_container_width=True):
                        st.session_state[_ask_panel_key] = False
                        st.rerun()
                st.caption("Reference information only. Doctor must verify medicines, doses and contraindications independently.")
                _ask_topic = st.selectbox(
                    "Topic",
                    ["Medicine Details", "App Usage Help", "Health Tips / Diet / Food Supplements"],
                    key=f"ask_topic_{rx_key}",
                )
                _ask_query = st.text_input(
                    "Ask your question",
                    placeholder="e.g. Dolo 650 composition & adult dose / How to add custom days / Diet for gastritis",
                    key=f"ask_query_{rx_key}",
                )
                if _ask_query.strip():
                    _q_txt = _ask_query.strip()
                    _ql_low = _q_txt.lower()
                    _MED_INFO_DB = {
                        "azithromycin 500": "Macrolide antibiotic (Azithromycin 500 mg). Typically 1-0-0 (once daily) for 3–5 days; take 1 hr before or 2 hrs after food.",
                        "cefixime 200": "3rd-gen Cephalosporin antibiotic (Cefixime 200 mg). Commonly 1-0-1 after food for 5 days.",
                        "ciftru cv": "Cefpodoxime Proxetil + Clavulanic Acid combination antibiotic. Typically 1-0-1 after food.",
                        "dolo 650": "Paracetamol 650 mg (antipyretic & analgesic). Standard adult dose: 1 tab SOS or 1-1-1 after food (max 3–4 g/day; caution in hepatic impairment).",
                        "flixit dt": "Dispersible anti-inflammatory / analgesic tablet. Dissolve in water and take after food.",
                        "naprosyn 250": "Naproxen 250 mg NSAID. Take strictly after food; avoid in active peptic ulcer or severe renal impairment.",
                        "naprosyn 500": "Naproxen 500 mg NSAID. Usually 1-0-1 after food with gastroprotection if needed.",
                        "nexpro fast": "Esomeprazole + Sodium Bicarbonate rapid-acting PPI. Best taken 30–60 mins before food (1-0-0 or 1-0-1).",
                        "pantop 40": "Pantoprazole 40 mg PPI. Take 1-0-0 empty stomach (30 mins before breakfast).",
                        "sinarest": "Paracetamol + Phenylephrine + Chlorpheniramine combination for cold/rhinitis. May cause mild drowsiness.",
                    }
                    matched_info = next((v for k, v in _MED_INFO_DB.items() if k in _ql_low), None)
                    if _ask_topic == "App Usage Help":
                        st.info("• Pick a medicine from **Quick Medicine Pick (A–Z)** to auto-fill Line 1, Line 2, etc.\n• Click a line and tap **Dosage** / **Timing** pills above.\n• Use the small right-hand box on any line to override **Days** for that specific medicine.")
                    elif _ask_topic == "Health Tips / Diet / Food Supplements":
                        st.info(f"**Diet & Lifestyle Guidance ({_q_txt}):** Advise adequate hydration (2.5–3 L/day unless fluid-restricted), small frequent home-cooked meals, avoiding spicy/oily foods and NSAIDs on an empty stomach, and adding B-complex / Vitamin D3 / Zinc supplements where clinically indicated.")
                    else:
                        if matched_info:
                            st.success(f"**{_q_txt}:** {matched_info}")
                        else:
                            st.info(f"**{_q_txt}:** Confirm active salt composition, adult/pediatric mg/kg dosing, renal/hepatic adjustments, and drug allergies before prescribing.")

        if dr_print_sub:
            st.session_state[f"dr_live_print_open_{rx_key}"] = not bool(st.session_state.get(f"dr_live_print_open_{rx_key}", False))
            st.rerun()

        if dr_fwd_sub:
            if not pt_name.strip():
                st.warning("Please enter Patient Name.")
            else:
                try:
                    _parsed_rx_state = json.loads(str(rx_json_raw or "{}"))
                except Exception:
                    _parsed_rx_state = {"days": st.session_state.get(rx_days_key, 5), "lines": st.session_state.get(rx_lines_key, [])}
                _c_days_int = int(_parsed_rx_state.get("days", 5) or 5)
                _c_days_str = f"{_c_days_int} Day" if _c_days_int == 1 else f"{_c_days_int} Days"
                clean_meds = []
                for row in (_parsed_rx_state.get("lines") or []):
                    m_nm = str(row.get("name", "") or "").strip()
                    if m_nm:
                        m_dos = str(row.get("dosage", "") or "").strip()
                        raw_cd = str(row.get("custom_days", "") or "").strip()
                        unit = {"Weekly Once": "Week", "Monthly Once": "Month"}.get(m_dos)
                        m_ml = str(row.get("ml", "") or "").strip()
                        if m_ml:
                            m_dos = f"{m_ml} · {m_dos}" if m_dos else m_ml
                        if unit:
                            u_num = int("".join(ch for ch in raw_cd if ch.isdigit()) or (4 if unit == "Week" else 1))
                            line_days = f"{u_num} {unit}" + ("" if u_num == 1 else "s")
                        elif raw_cd:
                            cd_digits = "".join(ch for ch in raw_cd if ch.isdigit())
                            if cd_digits:
                                d_num = int(cd_digits)
                                line_days = f"{d_num} Day" if d_num == 1 else f"{d_num} Days"
                            else:
                                line_days = raw_cd
                        elif str(row.get("dosage", "") or "").strip() == "STAT":
                            line_days = "1 Day"
                        else:
                            line_days = _c_days_str
                        clean_meds.append({
                            "name": m_nm,
                            "dosage": m_dos,
                            "days": line_days,
                            "food": str(row.get("food", "") or "").strip(),
                        })
                tok_for_rx = selected_rx.get("token_no") if selected_rx else _next_token_for_date(all_rx, today_s, commit=True)
                dr_payload = {
                    "action": "doctor_forward_pharmacy",
                    "entry_id": str(selected_rx.get("entry_id", "")) if selected_rx else "",
                    "token_no": tok_for_rx,
                    "date": str(selected_rx.get("date", today_s)) if selected_rx else today_s,
                    "patient_name": pt_name.strip(),
                    "age": pt_age.strip(),
                    "gender": pt_gender,
                    "bp": pt_bp.strip(),
                    "temp": pt_temp.strip(),
                    "pulse_spo2": pt_pulse.strip(),
                    "rbs": pt_rbs.strip(),
                    "diagnosis": pt_diagnosis.strip(),
                    "complaints": pt_complaints.strip(),
                    "doctor_name": dr_name_val.strip() or DEFAULT_DOCTOR_NAME,
                    "medicines_json": clean_meds,
                    "advice_notes": advice_notes.strip(),
                    "dr_fee": float(dr_fee_box),
                    "actor_name": dr_name_val.strip() or "Doctor",
                }
                if rx_lines_key in st.session_state:
                    del st.session_state[rx_lines_key]
                if rx_days_key in st.session_state:
                    del st.session_state[rx_days_key]
                updated_local = []
                matched_existing = False
                for item in all_rx:
                    if selected_rx and str(item.get("entry_id", "")) == str(selected_rx.get("entry_id", "")):
                        item_copy = dict(item)
                        item_copy.update({
                            "patient_name": pt_name.strip(),
                            "age": pt_age.strip(),
                            "gender": pt_gender,
                            "bp": pt_bp.strip(),
                            "temp": pt_temp.strip(),
                            "pulse_spo2": pt_pulse.strip(),
                            "rbs": pt_rbs.strip(),
                            "diagnosis": pt_diagnosis.strip(),
                            "complaints": pt_complaints.strip(),
                            "medicines_json": clean_meds,
                            "advice_notes": advice_notes.strip(),
                            "dr_fee": float(dr_fee_box),
                            "status": "READY_FOR_PHARMACY",
                            "updated_at": now_ist_str(),
                        })
                        updated_local.append(item_copy)
                        matched_existing = True
                    else:
                        updated_local.append(item)
                if not matched_existing:
                    updated_local.append({
                        "entry_id": f"RX-{today_s.replace('-', '')}-{tok_for_rx}",
                        "token_no": tok_for_rx,
                        "date": today_s,
                        "patient_name": pt_name.strip(),
                        "age": pt_age.strip(),
                        "gender": pt_gender,
                        "bp": pt_bp.strip(),
                        "temp": pt_temp.strip(),
                        "pulse_spo2": pt_pulse.strip(),
                        "rbs": pt_rbs.strip(),
                        "diagnosis": pt_diagnosis.strip(),
                        "complaints": pt_complaints.strip(),
                        "medicines_json": clean_meds,
                        "advice_notes": advice_notes.strip(),
                        "dr_fee": float(dr_fee_box),
                        "status": "READY_FOR_PHARMACY",
                        "created_at": now_ist_str(),
                        "updated_at": now_ist_str(),
                    })
                st.session_state["dr_local_rx"] = updated_local
                st.session_state["_dr_form_ver"] = _dr_fver + 1
                st.session_state["_dr_last_fwd_msg"] = f"✅ Forwarded to Reception & Pharmacy! Token #{tok_for_rx} — {pt_name.strip()} (Dr Fee: ₹{int(dr_fee_box)})"
                def _dr_post_and_refresh(pl_dict, next_ep):
                    _sync_post_backend(pl_dict)
                    _trigger_bg_hub_refresh(APPS_SCRIPT_URL, next_ep)

                threading.Thread(
                    target=_dr_post_and_refresh,
                    args=(dr_payload, int(st.session_state.get("_remote_epoch", 0)) + 1),
                    daemon=True,
                ).start()
                st.rerun()

        if st.session_state.get(f"dr_live_print_open_{rx_key}", False):
            try:
                _pr_rx_state = json.loads(str(rx_json_raw or "{}"))
            except Exception:
                _pr_rx_state = {"days": st.session_state.get(rx_days_key, 5), "lines": st.session_state.get(rx_lines_key, [])}
            _pr_days_int = int(_pr_rx_state.get("days", 5) or 5)
            _pr_days_str = f"{_pr_days_int} Day" if _pr_days_int == 1 else f"{_pr_days_int} Days"
            live_meds = []
            for row in (_pr_rx_state.get("lines") or []):
                m_nm = str(row.get("name", "") or "").strip()
                if m_nm:
                    m_dos = str(row.get("dosage", "") or "").strip()
                    m_ml = str(row.get("ml", "") or "").strip()
                    if m_ml and m_ml not in m_dos:
                        m_dos = f"{m_ml} · {m_dos}" if m_dos else m_ml
                    raw_cd = str(row.get("custom_days", "") or "").strip()
                    if raw_cd:
                        cd_digits = "".join(ch for ch in raw_cd if ch.isdigit())
                        if cd_digits:
                            d_num = int(cd_digits)
                            line_days = f"{d_num} Day" if d_num == 1 else f"{d_num} Days"
                        else:
                            line_days = raw_cd
                    elif str(row.get("dosage", "") or "").strip() == "STAT":
                        line_days = "1 Day"
                    else:
                        line_days = _pr_days_str
                    live_meds.append({
                        "name": m_nm,
                        "dosage": m_dos,
                        "days": line_days,
                        "food": str(row.get("food", "") or "").strip(),
                    })
            live_tok = selected_rx.get("token_no") if selected_rx else (int(st.session_state.get(f"_local_max_tok_{today_s}", 0)) + 1)
            render_letterhead_prescription_print({
                "patient_name": pt_name.strip() or "Patient",
                "age": pt_age.strip(),
                "gender": pt_gender,
                "date": str(selected_rx.get("date", today_s)) if selected_rx else today_s,
                "token_no": live_tok,
                "bp": pt_bp.strip(),
                "temp": pt_temp.strip(),
                "pulse_spo2": pt_pulse.strip(),
                "rbs": pt_rbs.strip(),
                "diagnosis": pt_diagnosis.strip(),
                "complaints": pt_complaints.strip(),
                "common_days": _pr_days_str,
                "medicines_json": live_meds,
                "advice_notes": advice_notes.strip(),
            })

    dr_show_old = st.checkbox("📅 Edit / Reprint older prescriptions also (last 30 days)", key="dr_show_old")
    dr_from_day = (today_ist() - timedelta(days=30)).isoformat() if dr_show_old else today_s
    fwd_today_list = [
        r for r in all_rx
        if dr_from_day <= normalize_iso_date(r.get("date", "")) <= today_s
        and str(r.get("status", "")).strip().upper() in ("READY_FOR_PHARMACY", "PENDING_PHARMACY", "COMPLETED")
    ]
    if fwd_today_list:
        st.markdown(f"#### ✅ Forwarded to Reception & Pharmacy ({format_ddmmyyyy(dr_from_day)} to {format_ddmmyyyy(today_s)}) — {len(fwd_today_list)} Prescriptions")
        dr_rev_fwd = list(reversed(fwd_today_list))
        f_rows = []
        for r in dr_rev_fwd:
            st_raw = str(r.get("status", "")).strip()
            st_lbl = (
                "💊 At Reception & Pharmacy (Ready)" if st_raw == "READY_FOR_PHARMACY"
                else "⏳ Pending at Pharmacy" if st_raw == "PENDING_PHARMACY"
                else "✔️ Billed at Pharmacy"
            )
            f_rows.append({
                "Token": f"#{r.get('token_no', '')}",
                "Patient Name": r.get("patient_name", ""),
                "Age / Sex": f"{r.get('age', '')} / {r.get('gender', '')}",
                "Diagnosis": str(r.get("diagnosis", "") or "—"),
                "Complaints": str(r.get("complaints", "") or "—"),
                "Medicines / Inj": _format_rx_summary_text(r.get("medicines_json", [])),
                "Dr Fee": f"₹{int(float(r.get('dr_fee', 0) or 0))}",
                "Status": st_lbl,
            })
        st.markdown(
            _build_mobile_responsive_table(
                ["Token", "Patient Name", "Age / Sex", "Diagnosis", "Complaints", "Medicines / Inj", "Dr Fee", "Status"],
                f_rows,
            ),
            unsafe_allow_html=True,
        )

        dr_print_opts = [
            f"{format_ddmmyyyy(r.get('date', ''))} · Token #{r.get('token_no', '')} — {r.get('patient_name', '')} ({r.get('age', '')}/{r.get('gender', '')})"
            for r in dr_rev_fwd
        ]
        dp1, dp2, dp3 = st.columns([3.4, 1.3, 1.3])
        with dp1:
            dr_sel_print_idx = st.selectbox(
                "Select Prescription",
                range(len(dr_print_opts)),
                format_func=lambda i: dr_print_opts[i],
                key="dr_print_sel",
                label_visibility="collapsed",
            )
        chosen_dr_rx = dr_rev_fwd[dr_sel_print_idx]
        chosen_dr_eid = str(chosen_dr_rx.get("entry_id", "")).strip()

        with dp2:
            if st.button("✏️ Edit Rx", key="dr_edit_saved_btn", use_container_width=True):
                cur_ed_dr = st.session_state.get("_dr_edit_rx_id")
                st.session_state["_dr_edit_rx_id"] = None if cur_ed_dr == chosen_dr_eid else chosen_dr_eid
                st.rerun()
        with dp3:
            if st.button("🖨️ Print Rx", key="dr_print_toggle_btn", use_container_width=True):
                st.session_state["dr_show_print"] = not bool(st.session_state.get("dr_show_print", False))
                st.rerun()

        if st.session_state.get("dr_show_print", False):
            render_letterhead_prescription_print(chosen_dr_rx)

        if st.session_state.get("_dr_edit_rx_id") == chosen_dr_eid:
            with st.container(border=True):
                st.markdown(f"**✏️ Edit Saved Prescription — Token #{chosen_dr_rx.get('token_no')} ({chosen_dr_rx.get('patient_name')})**")
                ed_med_key = f"dr_saved_med_df_{chosen_dr_eid}"
                if ed_med_key not in st.session_state:
                    existing_m = _parse_medicines_list(chosen_dr_rx.get("medicines_json", []))
                    rows_init = [
                        {
                            "Medicine / Inj Name": m.get("name", ""),
                            "Dosage": m.get("dosage", "1-0-1"),
                            "Days": m.get("days", "5 Days"),
                            "Timing": m.get("food", "After Food"),
                        }
                        for m in existing_m
                    ]
                    if not rows_init:
                        rows_init = [{"Medicine / Inj Name": "", "Dosage": "1-0-1", "Days": "5 Days", "Timing": "After Food"}]
                    st.session_state[ed_med_key] = pd.DataFrame(rows_init)

                with st.form(f"dr_edit_saved_form_{chosen_dr_eid}", clear_on_submit=False):
                    de1, de2, de3, de4, de5 = st.columns([2.2, 0.9, 1.0, 1.1, 1.1])
                    with de1:
                        de_pt = st.text_input("Patient Name*", value=str(chosen_dr_rx.get("patient_name", "")))
                    with de2:
                        de_age = st.text_input("Age", value=str(chosen_dr_rx.get("age", "")))
                    with de3:
                        g_opts2 = ["Male", "Female", "Other"]
                        cg2 = str(chosen_dr_rx.get("gender", "Male"))
                        de_sex = st.selectbox("Sex", g_opts2, index=g_opts2.index(cg2) if cg2 in g_opts2 else 0)
                    with de4:
                        de_bp = st.text_input("BP", value=str(chosen_dr_rx.get("bp", "")))
                    with de5:
                        de_fee = st.number_input("Dr Fees (₹)", min_value=0, step=50, value=int(float(chosen_dr_rx.get("dr_fee", 250) or 0)))

                    edc1, edc2 = st.columns(2)
                    with edc1:
                        de_diag = st.text_area("Diagnosis", value=str(chosen_dr_rx.get("diagnosis", "") or ""), height=65)
                    with edc2:
                        de_comp = st.text_area("Complaints", value=str(chosen_dr_rx.get("complaints", "") or ""), height=65)

                    de_med_edited = st.data_editor(
                        st.session_state[ed_med_key],
                        num_rows="dynamic",
                        use_container_width=True,
                        key=f"dr_ed_tbl_{chosen_dr_eid}",
                        column_config={
                            "Medicine / Inj Name": st.column_config.TextColumn("Medicine / Inj Name", width="large"),
                            "Dosage": st.column_config.TextColumn("Dosage (e.g. 10 ml · 1-1-1)", width="medium"),
                            "Days": st.column_config.TextColumn("Days", width="small"),
                            "Timing": st.column_config.SelectboxColumn(
                                "Timing",
                                options=["After Food", "Before Food", "With Food", "Empty Stomach", "Bedtime", "IM / IV", "IM", "IV", "SC", "SOS"],
                                width="medium",
                            ),
                        },
                    )
                    de_adv = st.text_area("Advice", value=str(chosen_dr_rx.get("advice_notes", "") or ""), height=80)
                    ds1, ds2 = st.columns([3, 1])
                    with ds1:
                        dr_ed_save = st.form_submit_button("💾 Save Modified Rx", type="primary", use_container_width=True)
                    with ds2:
                        dr_ed_cancel = st.form_submit_button("Cancel", use_container_width=True)

                if dr_ed_cancel:
                    if ed_med_key in st.session_state:
                        del st.session_state[ed_med_key]
                    st.session_state["_dr_edit_rx_id"] = None
                    st.rerun()

                if dr_ed_save:
                    if not de_pt.strip():
                        st.warning("Patient Name required.")
                    else:
                        upd_meds = []
                        for _, r_m in de_med_edited.iterrows():
                            mn = str(r_m.get("Medicine / Inj Name", "") or "").strip()
                            if mn:
                                upd_meds.append({
                                    "name": mn,
                                    "dosage": str(r_m.get("Dosage", "") or "").strip(),
                                    "days": str(r_m.get("Days", "") or "").strip(),
                                    "food": str(r_m.get("Timing", "") or "").strip(),
                                })
                        new_rx_all = []
                        upd_rx_obj = None
                        for item in all_rx:
                            if str(item.get("entry_id", "")).strip() == chosen_dr_eid:
                                ic = dict(item)
                                ic.update({
                                    "patient_name": de_pt.strip(),
                                    "age": de_age.strip(),
                                    "gender": de_sex,
                                    "bp": de_bp.strip(),
                                    "diagnosis": de_diag.strip(),
                                    "complaints": de_comp.strip(),
                                    "medicines_json": upd_meds,
                                    "advice_notes": de_adv.strip(),
                                    "dr_fee": float(de_fee),
                                })
                                upd_rx_obj = ic
                                new_rx_all.append(ic)
                            else:
                                new_rx_all.append(item)
                        if ed_med_key in st.session_state:
                            del st.session_state[ed_med_key]
                        st.session_state["dr_local_rx"] = new_rx_all
                        st.session_state["dr_show_print"] = True
                        st.session_state["_dr_edit_rx_id"] = None
                        st.session_state["_dr_last_fwd_msg"] = f"✅ Updated Prescription for Token #{chosen_dr_rx.get('token_no')} ({de_pt.strip()})!"
                        _trigger_bg_hub_refresh(APPS_SCRIPT_URL, int(st.session_state.get("_remote_epoch", 0)) + 1)
                        threading.Thread(
                            target=_sync_post_backend,
                            args=({
                                "action": "update_prescription",
                                "sheet_name": "OP_Prescriptions",
                                "entry_id": chosen_dr_eid,
                                "token_no": chosen_dr_rx.get("token_no"),
                                "date": str(chosen_dr_rx.get("date", today_s)),
                                "patient_name": de_pt.strip(),
                                "age": de_age.strip(),
                                "gender": de_sex,
                                "bp": de_bp.strip(),
                                "diagnosis": de_diag.strip(),
                                "complaints": de_comp.strip(),
                                "medicines_json": upd_meds,
                                "advice_notes": de_adv.strip(),
                                "dr_fee": float(de_fee),
                                "data": upd_rx_obj or {},
                                "actor_name": dr_name_val.strip() or "Doctor",
                            },),
                            daemon=True,
                        ).start()
                        st.rerun()

    with st.expander("📅 1-Month Consultation History (Last 30 Days)", expanded=False):
        one_m_ago_d = today_ist() - timedelta(days=30)
        dh_date = st.date_input(
            "Select Date",
            value=today_ist() - timedelta(days=1),
            min_value=one_m_ago_d,
            max_value=today_ist(),
            format="DD/MM/YYYY",
            key="dr_hist_date",
        )
        dh_iso = dh_date.strftime("%Y-%m-%d")
        dh_list = [r for r in all_rx if normalize_iso_date(r.get("date", "")) == dh_iso]
        if dh_list:
            dh_rows = [{
                "Token": f"#{r.get('token_no', '')}",
                "Patient Name": r.get("patient_name", ""),
                "Age / Sex": f"{r.get('age', '')} / {r.get('gender', '')}",
                "Diagnosis": r.get("diagnosis", "") or "—",
                "Complaints": r.get("complaints", "") or "—",
                "Medicines / Inj": _format_rx_summary_text(r.get("medicines_json", [])),
                "Advice": r.get("advice_notes", "") or "—",
                "Dr Fee": f"₹{int(float(r.get('dr_fee', 0) or 0))}",
            } for r in dh_list]
            st.markdown(
                _build_mobile_responsive_table(
                    ["Token", "Patient Name", "Age / Sex", "Diagnosis", "Complaints", "Medicines / Inj", "Advice", "Dr Fee"],
                    dh_rows,
                ),
                unsafe_allow_html=True,
            )
        else:
            st.info(f"No consultation records found on {dh_date.strftime('%d/%m/%Y')}.")

    st.stop()

# =============================================================================
# STATION C: PHARMACY & FULL 4-TAB COUNTER (Default / ?station=pharmacy)
# =============================================================================
STORE_KEYS = {
    "Patient_Counter": "store_counter",
    "Dr_Fees": "store_dr",
    "OP_Sales": "store_op",
    "Expenditures": "store_exp",
    "Owner_Handovers": "store_handover",
}

SHEET_SUM_COLS = {
    "Patient_Counter": ["dr_cash", "dr_phonepe", "dr_total", "med_cash", "med_phonepe", "med_total", "grand_total"],
    "Dr_Fees": ["cash", "phonepe", "total"],
    "OP_Sales": ["cash", "phonepe", "total"],
    "Expenditures": ["cash_amount"],
    "Owner_Handovers": ["opening_cash", "total_cash_in", "total_phonepe_in", "total_cash_out", "expected_cash", "actual_cash", "handover_to_owner", "retained_in_counter"],
}

def _parse_sheet_num(val) -> float:
    if val is None:
        return 0.0
    if isinstance(val, (int, float)):
        return 0.0 if pd.isna(val) else float(val)
    s = str(val).replace(",", "").strip()
    if not s or s.lower() in ("none", "nan", "null"):
        return 0.0
    try:
        return float(s)
    except ValueError:
        pass
    if s in ("12:00:00", "12:00:00 PM") or "1899-12-30T12:00" in s:
        return 500.0
    for fmt in ("%m/%d/%Y", "%d/%m/%Y", "%Y-%m-%d"):
        try:
            dt_obj = datetime.strptime(s[:10], fmt).date()
            base_1899 = date(1899, 12, 30)
            diff_days = (dt_obj - base_1899).days
            if 0 < diff_days < 100000:
                return float(diff_days)
        except Exception:
            pass
    return 0.0

def _build_day_closing_grand_total_row(sheet_name: str, df_sheet: pd.DataFrame, target_date_str: str) -> dict:
    if df_sheet is None or df_sheet.empty:
        return {"entry_id": f"GRAND TOTAL ({target_date_str})", "date": target_date_str}
    day_df = df_sheet[df_sheet["date"].astype(str).str.strip() == str(target_date_str).strip()]
    if day_df.empty:
        day_df = df_sheet
    row = {col: "" for col in df_sheet.columns}
    row["entry_id"] = f"GRAND TOTAL ({len(day_df)} Entries)"
    row["date"] = str(target_date_str).strip()
    for sc in SHEET_SUM_COLS.get(sheet_name, []):
        if sc in day_df.columns:
            row[sc] = round(float(day_df[sc].apply(_parse_sheet_num).sum()), 2)
    return row

def _bg_post_worker(url: str, payload: dict):
    try:
        sess = _get_http_session()
        sess.post(url, json=payload, timeout=14, allow_redirects=True)
    except Exception:
        pass

def fire_and_forget_backend(payload: dict):
    if not APPS_SCRIPT_URL:
        return
    enriched = dict(payload or {})
    locked_staff = str(st.session_state.get("staff_locked_user", "") or "").strip()
    auth_user = (locked_staff or str(st.session_state.get("auth_user", "") or "").strip())
    auth_role = str(st.session_state.get("auth_role", "") or "").strip()
    if _is_strict_staff_session() and locked_staff:
        enriched["staff_name"] = locked_staff
        if isinstance(enriched.get("data"), dict):
            enriched["data"]["staff_name"] = locked_staff
    if auth_user:
        enriched["logged_in_as"] = auth_user
        if not enriched.get("actor_name"):
            enriched["actor_name"] = auth_user
    if auth_role:
        enriched["logged_in_role"] = auth_role
        if not enriched.get("actor_role"):
            enriched["actor_role"] = auth_role
    if enriched.get("action") == "delete_entry" and auth_user and not enriched.get("deleted_by"):
        enriched["deleted_by"] = auth_user

    sheet_target = enriched.get("sheet_name") or (
        "Patient_Counter" if enriched.get("action") == "add_patient_counter"
        else "Expenditures" if enriched.get("action") == "add_expenditure"
        else "Owner_Handovers" if enriched.get("action") == "add_handover"
        else ""
    )
    d_str = str(enriched.get("date") or (enriched.get("data", {}) or {}).get("date") or date.today().strftime("%Y-%m-%d")).strip()
    sk = STORE_KEYS.get(sheet_target)
    if sk and sk in st.session_state:
        enriched["grand_total_row"] = _build_day_closing_grand_total_row(sheet_target, st.session_state[sk], d_str)
    if "store_counter" in st.session_state and not st.session_state["store_counter"].empty:
        _cnt_df = st.session_state["store_counter"].copy()
        _cnt_df["_iso"] = _cnt_df["date"].apply(normalize_iso_date)
        _qv_rows = []
        for _idx, (_d_iso, _grp) in enumerate(sorted(_cnt_df.groupby("_iso"), reverse=True), start=1):
            _dc = _grp["dr_cash"].apply(_parse_sheet_num).sum() if "dr_cash" in _grp.columns else 0.0
            _dp = _grp["dr_phonepe"].apply(_parse_sheet_num).sum() if "dr_phonepe" in _grp.columns else 0.0
            _mc = _grp["med_cash"].apply(_parse_sheet_num).sum() if "med_cash" in _grp.columns else 0.0
            _mp = _grp["med_phonepe"].apply(_parse_sheet_num).sum() if "med_phonepe" in _grp.columns else 0.0
            _qv_rows.append({
                "entry_id": f"QV-{date.today().year}{_idx:02d}",
                "date": format_ddmmyyyy(_d_iso),
                "op_counts": int(len(_grp)),
                "dr_cash": round(float(_dc), 2),
                "dr_phonepe": round(float(_dp), 2),
                "dr_total": round(float(_dc + _dp), 2),
                "med_cash": round(float(_mc), 2),
                "med_phonepe": round(float(_mp), 2),
                "med_total": round(float(_mc + _mp), 2),
                "grand_total": round(float(_dc + _dp + _mc + _mp), 2),
            })
        enriched["quick_view_rows"] = _qv_rows

    t = threading.Thread(target=_bg_post_worker, args=(APPS_SCRIPT_URL, enriched), daemon=True)
    t.start()

def force_remote_reload():
    st.session_state["_remote_epoch"] = int(st.session_state.get("_remote_epoch", 0)) + 1
    st.session_state["_local_store_ready"] = False
    _trigger_bg_hub_refresh(APPS_SCRIPT_URL, int(st.session_state.get("_remote_epoch", 0)) + 1)

def get_staff_dropdown_config():
    locked_staff = str(st.session_state.get("staff_locked_user", "") or "").strip()
    logged_user = (locked_staff or str(st.session_state.get("auth_user", "") or "").strip())
    if _is_strict_staff_session() and logged_user:
        return [logged_user], 0, True
    is_owner = (st.session_state.get("auth_role") == "owner")
    opts = [n for n in STAFF_NAMES if n.strip().lower() not in _RECEPTION_ONLY_NAMES]
    if is_owner and OWNER_NAME and OWNER_NAME not in opts:
        opts = [OWNER_NAME] + opts
    default_idx = opts.index(logged_user) if logged_user in opts else 0
    return opts, default_idx, False

def render_staff_selector(label: str, key: str):
    opts, idx, is_locked = get_staff_dropdown_config()
    if is_locked:
        st.text_input(label, value=opts[0], disabled=True, key=f"{key}_locked")
        return opts[0]
    return st.selectbox(label, opts, index=idx, key=key)

def _widget_key(base_key: str) -> str:
    ver = int(st.session_state.get(f"_ver_{base_key}", 0))
    return f"{base_key}_v{ver}"

def reset_form_keys(keys_to_clear):
    for k in keys_to_clear:
        cur_ver = int(st.session_state.get(f"_ver_{k}", 0))
        cur_wkey = f"{k}_v{cur_ver}"
        for d_key in [cur_wkey, k]:
            if d_key in st.session_state:
                del st.session_state[d_key]
        st.session_state[f"_ver_{k}"] = cur_ver + 1

def amount_input(label: str, key: str, default_val: float = None) -> float:
    wkey = _widget_key(key)
    init_str = f"{default_val:.2f}" if (default_val is not None and default_val > 0) else ""
    raw_val = st.text_input(
        label,
        value=init_str,
        placeholder="0.00",
        key=wkey,
    )
    cleaned = str(raw_val).replace(",", "").strip()
    if not cleaned:
        return 0.0
    try:
        return max(0.0, float(cleaned))
    except ValueError:
        return 0.0

def to_iso_date(d_obj) -> str:
    if isinstance(d_obj, date):
        return d_obj.strftime("%Y-%m-%d")
    return str(d_obj)

def _extract_sheet_records(resp_dict: dict, candidate_keys: list):
    if not isinstance(resp_dict, dict):
        return []
    for k in candidate_keys:
        val = resp_dict.get(k)
        if isinstance(val, list):
            return val
    lower_map = {str(k).lower(): v for k, v in resp_dict.items()}
    for k in candidate_keys:
        val = lower_map.get(str(k).lower())
        if isinstance(val, list):
            return val
    nested = resp_dict.get("data")
    if isinstance(nested, dict):
        for k in candidate_keys:
            val = nested.get(k)
            if isinstance(val, list):
                return val
    return []

def safe_df(data_list, expected_cols):
    if not data_list:
        return pd.DataFrame(columns=expected_cols)
    df = pd.DataFrame(data_list)
    if df.empty:
        return pd.DataFrame(columns=expected_cols)
    df.columns = [str(c).strip() for c in df.columns]
    for col in expected_cols:
        if col not in df.columns:
            df[col] = 0.0 if any(k in col for k in ["amount", "cash", "phonepe", "paid", "balance", "closing", "total"]) else ""
    id_col = "entry_id" if "entry_id" in df.columns else df.columns[0]
    not_grand_mask = ~df[id_col].astype(str).str.strip().str.upper().str.startswith("GRAND TOTAL")
    df = df[not_grand_mask].reset_index(drop=True)
    non_empty_mask = df.apply(lambda r: any(str(r[c]).strip() not in ("", "None", "nan") for c in df.columns), axis=1)
    return df[non_empty_mask].reset_index(drop=True)

def to_num(df, cols):
    for c in cols:
        if c in df.columns:
            df[c] = df[c].apply(_parse_sheet_num)
    return df

def _extract_year_and_seq(raw_id: str, fallback_date_str: str = ""):
    s = str(raw_id or "").strip().upper()
    digits = "".join(ch for ch in s if ch.isdigit())
    yr_str = fallback_date_str[:4] if (len(fallback_date_str) >= 4 and fallback_date_str[:4].isdigit()) else ""
    if len(digits) >= 6 and digits[:4].isdigit() and 2000 <= int(digits[:4]) <= 2099 and len(digits) <= 10:
        return (int(digits[:4]), int(digits[4:]), True)
    if digits.isdigit():
        return (int(yr_str) if yr_str else date.today().year, int(digits), False)
    return (int(yr_str) if yr_str else date.today().year, 10**9, False)

def format_short_id(raw_id: str, prefix: str = "", date_str: str = "", idx_one_based: int = 1) -> str:
    s = str(raw_id or "").strip().upper()
    if s:
        return s
    p = str(prefix).strip().upper()
    yr_str = date_str[:4] if (len(str(date_str)) >= 4 and str(date_str)[:4].isdigit()) else str(date.today().year)
    return f"{p}-{yr_str}{idx_one_based:02d}" if p else s

def generate_sequential_entry_id(
    prefix: str,
    df: pd.DataFrame,
    id_col: str = "entry_id",
    target_date_obj=None,
    sheet_name: str = "",
) -> str:
    yr = target_date_obj.year if isinstance(target_date_obj, date) else date.today().year
    p = str(prefix).strip().upper()
    max_seq = 0

    def _scan_series(series_obj):
        nonlocal max_seq
        if series_obj is None:
            return
        for raw_id in series_obj.dropna().astype(str):
            s = raw_id.strip().upper()
            yr_n, seq_n, is_yr_seq = _extract_year_and_seq(s)
            if s.startswith(f"{p}-") and is_yr_seq and yr_n == yr:
                max_seq = max(max_seq, seq_n)

    if df is not None and not df.empty and id_col in df.columns:
        _scan_series(df[id_col])

    sess_key = f"_max_issued_{p}_{yr}"
    sess_max = int(st.session_state.get(sess_key, 0))
    next_seq = max(max_seq, sess_max) + 1
    st.session_state[sess_key] = next_seq
    return f"{p}-{yr}{next_seq:02d}"

def sort_sequential_df(df: pd.DataFrame, id_col: str = "entry_id", ascending: bool = True) -> pd.DataFrame:
    if df is None or df.empty:
        return df
    out = df.copy()
    def _sort_key(row):
        eid = str(row.get(id_col, "")).strip().upper()
        d_str = str(row.get("date", "")).strip()
        yr_n, seq_n, is_yr_seq = _extract_year_and_seq(eid, d_str)
        return (d_str, 0 if is_yr_seq else 1, yr_n, seq_n, eid)
    out["_seq_sort"] = out.apply(_sort_key, axis=1)
    return out.sort_values(by="_seq_sort", ascending=ascending).drop(columns=["_seq_sort"]).reset_index(drop=True)

def _append_local_row(sheet_name: str, row_dict: dict):
    sk = STORE_KEYS.get(sheet_name)
    if not sk:
        return
    cur_df = st.session_state.get(sk, pd.DataFrame())
    new_df = pd.concat([cur_df, pd.DataFrame([row_dict])], ignore_index=True)
    st.session_state[sk] = new_df

def _update_local_row(sheet_name: str, entry_id: str, updates: dict):
    sk = STORE_KEYS.get(sheet_name)
    if not sk:
        return
    cur_df = st.session_state.get(sk, pd.DataFrame()).copy()
    if cur_df.empty or "entry_id" not in cur_df.columns:
        return
    mask = cur_df["entry_id"].astype(str).str.strip() == str(entry_id).strip()
    for idx in cur_df[mask].index:
        for k, v in updates.items():
            if k in cur_df.columns:
                cur_df.at[idx, k] = v
    st.session_state[sk] = cur_df

def _delete_local_row(sheet_name: str, entry_id: str):
    sk = STORE_KEYS.get(sheet_name)
    if not sk:
        return
    cur_df = st.session_state.get(sk, pd.DataFrame()).copy()
    if cur_df.empty or "entry_id" not in cur_df.columns:
        return
    cur_df = cur_df[cur_df["entry_id"].astype(str).str.strip() != str(entry_id).strip()].reset_index(drop=True)
    st.session_state[sk] = cur_df

def _fmt_inr(val) -> str:
    f = float(val or 0.0)
    return f"₹{f:,.0f}" if f.is_integer() else f"₹{f:,.2f}"

def _build_unified_clean_table(disp_df: pd.DataFrame, tab_key: str, id_col: str) -> str:
    if tab_key.startswith("cnt"):
        headers = ["entry_id", "date", "staff_name", "patient_name", "dr_cash/phonepe", "med_cash/phonepe", "grand_total"]
        rows_html = []
        s_dr_c = s_dr_p = s_med_c = s_med_p = s_gtot = 0.0
        for r_i in range(len(disp_df)):
            r = disp_df.iloc[r_i]
            eid = str(r.get(id_col, ""))
            dt = format_ddmmyyyy(r.get("date", ""))
            stf = str(r.get("staff_name", ""))
            pat = str(r.get("patient_name", ""))
            drc = _parse_sheet_num(r.get("dr_cash", 0))
            drp = _parse_sheet_num(r.get("dr_phonepe", 0))
            medc = _parse_sheet_num(r.get("med_cash", 0))
            medp = _parse_sheet_num(r.get("med_phonepe", 0))
            gt = (_parse_sheet_num(r.get("grand_total", 0)) or (drc + drp + medc + medp))
            s_dr_c += drc
            s_dr_p += drp
            s_med_c += medc
            s_med_p += medp
            s_gtot += gt
            dr_cp = f"{_fmt_inr(drc)} / {_fmt_inr(drp)}"
            med_cp = f"{_fmt_inr(medc)} / {_fmt_inr(medp)}"
            gtot = _fmt_inr(gt)
            rows_html.append(
                f"<tr><td><b>{eid}</b></td><td>{dt}</td><td>{stf}</td><td>{pat}</td>"
                f"<td>{dr_cp}</td><td>{med_cp}</td><td style='font-weight:700;color:var(--slgm-tbl-accent);'>{gtot}</td></tr>"
            )
        tfoot_html = (
            "<tfoot><tr style='background:rgba(94,234,212,0.12);border-top:2px solid rgba(94,234,212,0.45);'>"
            f"<td colspan='4' style='font-weight:800;color:var(--slgm-tbl-th-color);'>TOTAL ({len(disp_df)} Entries)</td>"
            f"<td style='font-weight:800;color:var(--slgm-tbl-td-color);'>{_fmt_inr(s_dr_c)} / {_fmt_inr(s_dr_p)}</td>"
            f"<td style='font-weight:800;color:var(--slgm-tbl-td-color);'>{_fmt_inr(s_med_c)} / {_fmt_inr(s_med_p)}</td>"
            f"<td style='font-weight:800;color:var(--slgm-tbl-accent);'>{_fmt_inr(s_gtot)}</td>"
            "</tr></tfoot>"
        )
    elif tab_key.startswith("exp"):
        headers = ["entry_id", "date", "staff_name", "category", "cash_amount", "notes"]
        rows_html = []
        s_amt = 0.0
        for r_i in range(len(disp_df)):
            r = disp_df.iloc[r_i]
            eid = str(r.get(id_col, ""))
            dt = format_ddmmyyyy(r.get("date", ""))
            stf = str(r.get("staff_name", ""))
            cat = str(r.get("category", ""))
            amt_num = float(pd.to_numeric(r.get("cash_amount", 0), errors="coerce") or 0.0)
            s_amt += amt_num
            amt = _fmt_inr(amt_num)
            nts = str(r.get("notes", ""))
            rows_html.append(
                f"<tr><td><b>{eid}</b></td><td>{dt}</td><td>{stf}</td><td>{cat}</td>"
                f"<td style='font-weight:700;color:var(--slgm-tbl-accent);'>{amt}</td><td>{nts}</td></tr>"
            )
        tfoot_html = (
            "<tfoot><tr style='background:rgba(94,234,212,0.12);border-top:2px solid rgba(94,234,212,0.45);'>"
            f"<td colspan='4' style='font-weight:800;color:var(--slgm-tbl-th-color);'>TOTAL ({len(disp_df)} Entries)</td>"
            f"<td style='font-weight:800;color:var(--slgm-tbl-accent);'>{_fmt_inr(s_amt)}</td>"
            "<td></td></tr></tfoot>"
        )
    else:
        headers = ["entry_id", "date", "staff_name", "opening_cash", "cash/upi_in", "cash_out", "actual_cash", "handover_to_owner", "retained"]
        rows_html = []
        s_opn = s_cin = s_pin = s_cout = s_act = s_ho = s_ret = 0.0
        for r_i in range(len(disp_df)):
            r = disp_df.iloc[r_i]
            eid = str(r.get(id_col, ""))
            dt = format_ddmmyyyy(r.get("date", ""))
            stf = str(r.get("staff_name", ""))
            opn_n = float(pd.to_numeric(r.get("opening_cash", 0), errors="coerce") or 0.0)
            cin_n = float(pd.to_numeric(r.get("total_cash_in", 0), errors="coerce") or 0.0)
            pin_n = float(pd.to_numeric(r.get("total_phonepe_in", 0), errors="coerce") or 0.0)
            cout_n = float(pd.to_numeric(r.get("total_cash_out", 0), errors="coerce") or 0.0)
            act_n = float(pd.to_numeric(r.get("actual_cash", 0), errors="coerce") or 0.0)
            ho_n = float(pd.to_numeric(r.get("handover_to_owner", 0), errors="coerce") or 0.0)
            ret_n = float(pd.to_numeric(r.get("retained_in_counter", 0), errors="coerce") or 0.0)
            s_opn += opn_n
            s_cin += cin_n
            s_pin += pin_n
            s_cout += cout_n
            s_act += act_n
            s_ho += ho_n
            s_ret += ret_n
            opn = _fmt_inr(opn_n)
            in_cu = f"{_fmt_inr(cin_n)} / {_fmt_inr(pin_n)}"
            cout = _fmt_inr(cout_n)
            act = _fmt_inr(act_n)
            ho = _fmt_inr(ho_n)
            ret = _fmt_inr(ret_n)
            rows_html.append(
                f"<tr><td><b>{eid}</b></td><td>{dt}</td><td>{stf}</td><td>{opn}</td><td>{in_cu}</td>"
                f"<td>{cout}</td><td>{act}</td><td style='font-weight:700;color:var(--slgm-tbl-accent);'>{ho}</td><td>{ret}</td></tr>"
            )
        tfoot_html = (
            "<tfoot><tr style='background:rgba(94,234,212,0.12);border-top:2px solid rgba(94,234,212,0.45);'>"
            f"<td colspan='3' style='font-weight:800;color:var(--slgm-tbl-th-color);'>TOTAL ({len(disp_df)} Entries)</td>"
            f"<td style='font-weight:800;color:var(--slgm-tbl-td-color);'>{_fmt_inr(s_opn)}</td>"
            f"<td style='font-weight:800;color:var(--slgm-tbl-td-color);'>{_fmt_inr(s_cin)} / {_fmt_inr(s_pin)}</td>"
            f"<td style='font-weight:800;color:var(--slgm-tbl-td-color);'>{_fmt_inr(s_cout)}</td>"
            f"<td style='font-weight:800;color:var(--slgm-tbl-td-color);'>{_fmt_inr(s_act)}</td>"
            f"<td style='font-weight:800;color:var(--slgm-tbl-accent);'>{_fmt_inr(s_ho)}</td>"
            f"<td style='font-weight:800;color:var(--slgm-tbl-td-color);'>{_fmt_inr(s_ret)}</td>"
            "</tr></tfoot>"
        )

    th_str = "".join(f"<th>{h}</th>" for h in headers)
    return (
        "<div class='slgm-tbl-scroll'>"
        "<table class='slgm-clean-table'>"
        f"<thead><tr>{th_str}</tr></thead>"
        f"<tbody>{''.join(rows_html)}</tbody>"
        f"{tfoot_html}"
        "</table></div>"
    )

def render_editable_entries_table(
    tab_key: str,
    sheet_name: str,
    raw_df: pd.DataFrame,
    id_col: str,
    prefix: str,
    add_action: str,
    editable_fields: list,
    recalc_fn=None,
    display_cols_override=None,
    allow_edit_delete: bool = True,
):
    if raw_df is None or raw_df.empty:
        st.info("No entries for this date yet. New entries will start fresh here.")
        return

    disp_df = sort_sequential_df(raw_df, id_col, ascending=False).copy()
    raw_sorted = disp_df.copy()

    if prefix and id_col in disp_df.columns:
        for _i in range(len(disp_df)):
            _d_s = str(disp_df.at[_i, "date"] if "date" in disp_df.columns else "")
            disp_df.at[_i, id_col] = format_short_id(disp_df.at[_i, id_col], prefix=prefix, date_str=_d_s, idx_one_based=_i + 1)

    edit_state_key = f"editing_row_{tab_key}"
    editing_real_id = st.session_state.get(edit_state_key, None)

    st.markdown(_build_unified_clean_table(disp_df, tab_key, id_col), unsafe_allow_html=True)

    if allow_edit_delete:
        sel_ids = [str(raw_sorted.iloc[i].get(id_col, "")).strip() for i in range(len(disp_df))]
        sel_labels = [
            f"{disp_df.iloc[i].get(id_col, '')} — {disp_df.iloc[i].get('patient_name', disp_df.iloc[i].get('category', disp_df.iloc[i].get('staff_name', '')))}"
            for i in range(len(disp_df))
        ]
        id_to_label = dict(zip(sel_ids, sel_labels))
        chosen_real_id = st.selectbox(
            "Select Entry to Edit / Delete",
            options=sel_ids,
            format_func=lambda x: id_to_label.get(x, x),
            key=f"sel_entry_{tab_key}",
            label_visibility="collapsed",
        )
        act_c1, act_c2 = st.columns(2)
        with act_c1:
            is_editing_cur = (editing_real_id == chosen_real_id and chosen_real_id != "")
            if st.button("✏️ Edit Selected", key=f"ed_sel_btn_{tab_key}", use_container_width=True):
                st.session_state[edit_state_key] = None if is_editing_cur else chosen_real_id
                st.rerun()
        with act_c2:
            del_clicked = st.button("🗑️ Delete Selected", key=f"dl_sel_btn_{tab_key}", use_container_width=True)

        if del_clicked and chosen_real_id:
            target_row = raw_sorted[raw_sorted[id_col].astype(str).str.strip() == chosen_real_id]
            d_val = str(target_row.iloc[0].get("date", "")) if not target_row.empty else ""
            _delete_local_row(sheet_name, chosen_real_id)
            fire_and_forget_backend({"action": "delete_entry", "sheet_name": sheet_name, "entry_id": chosen_real_id, "date": d_val})
            if st.session_state.get(edit_state_key) == chosen_real_id:
                st.session_state[edit_state_key] = None
            st.toast(f"Deleted {chosen_real_id}")
            st.rerun()

        if editing_real_id:
            match_rows = raw_sorted[raw_sorted[id_col].astype(str).str.strip() == str(editing_real_id).strip()]
            if not match_rows.empty:
                row_raw = match_rows.iloc[0].to_dict()
                real_id = str(editing_real_id).strip()
                with st.container(border=True):
                    st.markdown(f"**Modify Entry: `{real_id}`**")
                    ed_cols = st.columns(min(4, max(2, len(editable_fields))))
                    updated_vals = {}
                    for f_i, f_spec in enumerate(editable_fields):
                        fname = f_spec["name"]
                        flabel = f_spec["label"]
                        ftype = f_spec.get("type", "text")
                        cur_val = row_raw.get(fname, "")
                        with ed_cols[f_i % len(ed_cols)]:
                            if ftype == "float":
                                cur_num = max(0.0, float(cur_val or 0.0))
                                init_ed_str = f"{cur_num:.2f}" if cur_num > 0 else ""
                                raw_ed_num = st.text_input(
                                    flabel,
                                    value=init_ed_str,
                                    placeholder="0.00",
                                    key=f"ed_inp_{tab_key}_{real_id}_{fname}",
                                )
                                cleaned_ed = str(raw_ed_num).replace(",", "").strip()
                                if not cleaned_ed:
                                    updated_vals[fname] = 0.0
                                else:
                                    try:
                                        updated_vals[fname] = max(0.0, float(cleaned_ed))
                                    except ValueError:
                                        updated_vals[fname] = cur_num
                            elif ftype == "select":
                                locked_staff = str(st.session_state.get("staff_locked_user", "") or "").strip()
                                if fname == "staff_name" and _is_strict_staff_session() and locked_staff:
                                    st.text_input(flabel, value=locked_staff, disabled=True, key=f"ed_inp_{tab_key}_{real_id}_{fname}_locked")
                                    updated_vals[fname] = locked_staff
                                else:
                                    opts = f_spec.get("options", [])
                                    if str(cur_val) and str(cur_val) not in opts:
                                        opts = [str(cur_val)] + list(opts)
                                    idx_opt = opts.index(str(cur_val)) if str(cur_val) in opts else 0
                                    updated_vals[fname] = st.selectbox(flabel, opts, index=idx_opt, key=f"ed_inp_{tab_key}_{real_id}_{fname}")
                            elif ftype == "date":
                                try:
                                    d_init = datetime.strptime(str(cur_val)[:10], "%Y-%m-%d").date()
                                except Exception:
                                    d_init = date.today()
                                d_picked = st.date_input(flabel, value=d_init, format="DD/MM/YYYY", key=f"ed_inp_{tab_key}_{real_id}_{fname}")
                                updated_vals[fname] = to_iso_date(d_picked)
                            else:
                                updated_vals[fname] = st.text_input(flabel, value=str(cur_val or ""), key=f"ed_inp_{tab_key}_{real_id}_{fname}")

                    c_sv2, c_cn2 = st.columns([2, 1])
                    with c_sv2:
                        save_box_clicked = st.button("Save Changes", type="primary", use_container_width=True, key=f"ed_box_sv_{tab_key}_{real_id}")
                    with c_cn2:
                        if st.button("Cancel", use_container_width=True, key=f"ed_box_cn_{tab_key}_{real_id}"):
                            st.session_state[edit_state_key] = None
                            st.rerun()

                    if save_box_clicked:
                        final_updates = dict(updated_vals)
                        if recalc_fn is not None:
                            final_updates = recalc_fn(row_raw, final_updates)
                        merged_row = {**row_raw, **final_updates}

                        _update_local_row(sheet_name, real_id, final_updates)
                        fire_and_forget_backend({
                            "action": "update_entry",
                            "sheet_name": sheet_name,
                            "entry_id": real_id,
                            "new_entry_id": real_id,
                            "id_col": id_col,
                            "date": str(merged_row.get("date", "")),
                            "data": merged_row,
                            **merged_row,
                        })
                        st.session_state[edit_state_key] = None
                        st.toast("Changes saved!")
                        st.rerun()

def render_datewise_history_panel(tab_key: str, full_df: pd.DataFrame, id_col: str, prefix: str, add_action: str, editable_fields: list, recalc_fn=None, display_cols_override=None):
    with st.container(border=True):
        st.markdown("#### 📅 1-Month Transaction History (Date-Wise)")
        one_month_ago = date.today() - timedelta(days=30)
        hist_date = st.date_input(
            "Select Date (Last 30 Days)",
            value=date.today() - timedelta(days=1),
            min_value=one_month_ago,
            max_value=date.today(),
            format="DD/MM/YYYY",
            key=f"hist_date_{tab_key}",
        )
        sel_hist_iso = to_iso_date(hist_date)
        st.caption(f"Showing transactions for **{format_ddmmyyyy(sel_hist_iso)}** (saved up to 1 month / 30 days)")

        if full_df is None or full_df.empty:
            st.info("No historical records available.")
            return

        m_df = full_df[full_df["date"].astype(str).str.strip() >= to_iso_date(one_month_ago)]
        d_df = m_df[m_df["date"].astype(str).str.strip() == sel_hist_iso].copy()

        if d_df.empty:
            st.info(f"No transactions found on {format_ddmmyyyy(sel_hist_iso)}.")
        else:
            render_editable_entries_table(
                tab_key=f"{tab_key}_hist",
                sheet_name={
                    "cnt": "Patient_Counter",
                    "exp": "Expenditures",
                    "ho": "Owner_Handovers",
                }.get(tab_key, "Patient_Counter"),
                raw_df=d_df,
                id_col=id_col,
                prefix=prefix,
                add_action=add_action,
                editable_fields=editable_fields,
                recalc_fn=recalc_fn,
                display_cols_override=display_cols_override,
                allow_edit_delete=False,
            )

def build_excel_bytes(sheets_dict, summary_rows=None):
    output = io.BytesIO()
    engine = None
    try:
        import openpyxl  # noqa: F401
        engine = "openpyxl"
    except Exception:
        try:
            import xlsxwriter  # noqa: F401
            engine = "xlsxwriter"
        except Exception:
            engine = None
    if not engine:
        return None
    with pd.ExcelWriter(output, engine=engine) as writer:
        if summary_rows:
            pd.DataFrame(summary_rows).to_excel(writer, sheet_name="Summary", index=False)
        for sname, df in sheets_dict.items():
            clean_name = str(sname)[:31]
            if df is None or df.empty:
                pd.DataFrame([{"Info": "No records found"}]).to_excel(writer, sheet_name=clean_name, index=False)
            else:
                drop_cols = [c for c in ["_dt", "Date_Sort"] if c in df.columns]
                df.drop(columns=drop_cols).to_excel(writer, sheet_name=clean_name, index=False)
    output.seek(0)
    return output.getvalue()

def append_grand_total_row(df: pd.DataFrame) -> pd.DataFrame:
    if df is None or df.empty:
        return df
    clean_df = df.drop(columns=[c for c in ["_dt", "Date_Sort"] if c in df.columns]).copy()
    num_cols = [
        c for c in clean_df.columns
        if pd.api.types.is_numeric_dtype(clean_df[c])
        and any(k in c.lower() for k in ["cash", "phonepe", "total", "amount", "handover", "retained", "expected", "actual", "opening", "dr_", "med_"])
    ]
    if not num_cols:
        return clean_df
    total_row = {col: "" for col in clean_df.columns}
    total_row[clean_df.columns[0]] = "GRAND TOTAL"
    for col in num_cols:
        total_row[col] = round(float(pd.to_numeric(clean_df[col], errors="coerce").fillna(0.0).sum()), 2)
    return pd.concat([clean_df, pd.DataFrame([total_row])], ignore_index=True)

# -----------------------------------------------------------------------------
# LOGIN & INITIAL SESSION CACHE LOAD (PHARMACY & COUNTER)
# -----------------------------------------------------------------------------
render_login_gate(station_label="Pharmacy & Counter", allow_doctor_mode=False)

if not st.session_state.get("_local_store_ready", False):
    remote_epoch = int(st.session_state.get("_remote_epoch", 0))
    all_res = _fetch_remote_sheet_data(APPS_SCRIPT_URL, remote_epoch)

    if isinstance(all_res, dict) and all_res.get("status") == "success":
        st.session_state["store_counter"] = to_num(
            safe_df(_extract_sheet_records(all_res, ["patient_counter", "Patient_Counter"]),
                    ["entry_id", "date", "staff_name", "patient_name", "dr_cash", "dr_phonepe", "med_cash", "med_phonepe", "grand_total", "OP Count"]),
            ["dr_cash", "dr_phonepe", "med_cash", "med_phonepe", "grand_total"],
        )
        st.session_state["store_op"] = to_num(
            safe_df(_extract_sheet_records(all_res, ["op_sales", "OP_Sales"]),
                    ["entry_id", "date", "staff_name", "patient_name", "cash", "phonepe", "total", "notes"]),
            ["cash", "phonepe", "total"],
        )
        st.session_state["store_dr"] = to_num(
            safe_df(_extract_sheet_records(all_res, ["dr_fees", "Dr_Fees"]),
                    ["entry_id", "date", "staff_name", "patient_name", "doctor_name", "cash", "phonepe", "total", "notes"]),
            ["cash", "phonepe", "total"],
        )
        st.session_state["store_exp"] = to_num(
            safe_df(_extract_sheet_records(all_res, ["expenditures", "Expenditures"]),
                    ["entry_id", "date", "staff_name", "category", "cash_amount", "notes"]),
            ["cash_amount"],
        )
        st.session_state["store_handover"] = to_num(
            safe_df(_extract_sheet_records(all_res, ["handovers", "Owner_Handovers"]),
                    ["entry_id", "date", "staff_name", "opening_cash", "total_cash_in", "total_phonepe_in", "total_cash_out", "expected_cash", "actual_cash", "handover_to_owner", "retained_in_counter", "notes"]),
            ["opening_cash", "total_cash_in", "total_phonepe_in", "total_cash_out", "expected_cash", "actual_cash", "handover_to_owner", "retained_in_counter"],
        )
        st.session_state["store_prescriptions"] = _extract_sheet_records(all_res, ["prescriptions", "OP_Prescriptions"])
        st.session_state["_local_store_ready"] = True
    else:
        st.session_state["store_counter"] = safe_df([], ["entry_id", "date", "staff_name", "patient_name", "dr_cash", "dr_phonepe", "med_cash", "med_phonepe", "grand_total", "OP Count"])
        st.session_state["store_op"] = safe_df([], ["entry_id", "date", "staff_name", "patient_name", "cash", "phonepe", "total", "notes"])
        st.session_state["store_dr"] = safe_df([], ["entry_id", "date", "staff_name", "patient_name", "doctor_name", "cash", "phonepe", "total", "notes"])
        st.session_state["store_exp"] = safe_df([], ["entry_id", "date", "staff_name", "category", "cash_amount", "notes"])
        st.session_state["store_handover"] = safe_df([], ["entry_id", "date", "staff_name", "opening_cash", "total_cash_in", "total_phonepe_in", "total_cash_out", "expected_cash", "actual_cash", "handover_to_owner", "retained_in_counter", "notes"])
        st.session_state["store_prescriptions"] = []
        st.session_state["_local_store_ready"] = True

df_counter = st.session_state["store_counter"]
df_op = st.session_state["store_op"]
df_dr = st.session_state["store_dr"]
df_exp = st.session_state["store_exp"]
df_handover = st.session_state["store_handover"]
rx_records = st.session_state.get("store_prescriptions", [])

# -----------------------------------------------------------------------------
# CENTERED 4-TAB NAVIGATION
# -----------------------------------------------------------------------------
TABS = [
    "1. Patient Counter",
    "2. Expenditure",
    "3. Owner Handover",
    "4. Reports",
]

prev_selected_tab = st.session_state.get("_prev_selected_tab", None)
_, _nav_mid, _ = st.columns([0.08, 0.84, 0.08])
with _nav_mid:
    selected_tab = st.radio(
        "Select Section",
        TABS,
        horizontal=True,
        label_visibility="collapsed",
        key="main_nav_tab_radio",
    )

if prev_selected_tab == "4. Reports" and selected_tab != "4. Reports":
    st.session_state["owner_unlocked"] = False
st.session_state["_prev_selected_tab"] = selected_tab

_u_col, _th_col, _r_col, _l_col = st.columns([4.1, 1.1, 1.4, 1.4])
with _u_col:
    _disp_user = st.session_state.get("staff_locked_user") or st.session_state.get("auth_user", "")
    _disp_role = "STAFF" if _is_strict_staff_session() else str(st.session_state.get("auth_role", "")).upper()
    st.caption(f"Logged in: **{_disp_user}** ({_disp_role})")
with _th_col:
    pass  # theme toggle removed
with _r_col:
    if st.button("🔄 Sync", key="btn_sync_top", use_container_width=True, help="Reload latest data & Doctor Prescriptions from Google Sheets"):
        force_remote_reload()
        st.rerun()
with _l_col:
    if st.button("Logout", key="btn_logout_top", use_container_width=True):
        st.session_state["auth_role"] = None
        st.session_state["auth_user"] = None
        st.session_state["staff_locked_user"] = None
        st.session_state["staff_session_locked"] = False
        st.session_state["owner_unlocked"] = False
        st.session_state["_local_store_ready"] = False
        st.rerun()

st.markdown("<hr style='margin:3px 0 8px 0;opacity:0.2;'>", unsafe_allow_html=True)
render_patient_rx_search_panel(rx_records, "pharmacy")

EXPENSE_CATEGORY_OPTIONS = [
    "Select",
    "Distributor Payment",
    "Tea & Tiffin",
    "Covers & Stationery",
    "Cleaning & Maintenance",
    "Transport & Auto",
    "Electricity & Internet",
    "Advance & Other Expenses",
]

TODAY_ISO = date.today().strftime("%Y-%m-%d")

# =============================================================================
# TAB 1: 1. Patient Counter (+ Auto Next Token + Pending Patient Entry Option)
# =============================================================================
if selected_tab == "1. Patient Counter":
    def _rx_tok_num(item):
        try:
            return int(float(str(item.get("token_no", 0) or 0)))
        except Exception:
            return 9999

    ready_rx_list = sorted(
        [r for r in rx_records if str(r.get("status", "")).strip() == "READY_FOR_PHARMACY"],
        key=_rx_tok_num,
    )
    pending_rx_list = sorted(
        [r for r in rx_records if str(r.get("status", "")).strip() == "PENDING_PHARMACY"],
        key=_rx_tok_num,
    )

    selected_rx_obj = None
    if ready_rx_list:
        with st.container(border=True):
            rx_h1, rx_h2 = st.columns([4.2, 1.3])
            with rx_h1:
                st.markdown(f"#### 💊 Doctor Prescriptions Ready ({len(ready_rx_list)}) — Auto-Next Token")
            with rx_h2:
                if st.button("🔄 Check New Rx", key="btn_chk_rx_t1", use_container_width=True):
                    force_remote_reload()
                    st.rerun()

            rx_opts = ["(Manual Walk-in Entry — Do Not Auto-Fill)"] + [
                f"Token #{r.get('token_no')} — {r.get('patient_name')} (Age: {r.get('age')}) | Suggested Dr Fee: ₹{int(float(r.get('dr_fee', 0) or 0))}"
                for r in ready_rx_list
            ]
            _rx_sel_ver = int(st.session_state.get("_pharm_rx_sel_ver", 0))
            chosen_rx_idx = st.selectbox(
                "Select Doctor Prescription",
                range(len(rx_opts)),
                index=1,
                format_func=lambda i: rx_opts[i],
                key=f"pharm_rx_selector_v{_rx_sel_ver}",
            )
            if chosen_rx_idx > 0:
                selected_rx_obj = ready_rx_list[chosen_rx_idx - 1]
                with st.expander("🖨️ Print Prescription Slip (Letterhead Ready — No Dr Fee on Print)", expanded=True):
                    render_letterhead_prescription_print(selected_rx_obj)

    if pending_rx_list:
        with st.container(border=True):
            st.markdown(f"#### ⏳ Pending Patient Entries ({len(pending_rx_list)}) — Pay / Collect Medicines Later")
            pend_rows = [{
                "Token": f"#{r.get('token_no', '')}",
                "Date": format_ddmmyyyy(r.get("date", "")),
                "Patient Name": r.get("patient_name", ""),
                "Age / Sex": f"{r.get('age', '')} / {r.get('gender', '')}",
                "Medicines / Inj": _format_rx_summary_text(r.get("medicines_json", [])),
                "Suggested Dr Fee": f"₹{int(float(r.get('dr_fee', 0) or 0))}",
                "Pending Note": str(r.get("pending_note", "") or "Will return later"),
            } for r in pending_rx_list]
            st.markdown(
                _build_mobile_responsive_table(
                    ["Token", "Date", "Patient Name", "Age / Sex", "Medicines / Inj", "Suggested Dr Fee", "Pending Note"],
                    pend_rows,
                ),
                unsafe_allow_html=True,
            )

            p_opts = ["(Select Pending Patient to Load into Counter Form)"] + [
                f"Token #{r.get('token_no')} — {r.get('patient_name')} ({r.get('pending_note') or 'Pending Payment / Medicines'})"
                for r in pending_rx_list
            ]
            pc1, pc2 = st.columns([3.8, 1.4])
            with pc1:
                p_sel_idx = st.selectbox(
                    "Load Pending Patient",
                    range(len(p_opts)),
                    format_func=lambda i: p_opts[i],
                    key="pharm_pending_sel",
                    label_visibility="collapsed",
                )
            with pc2:
                if p_sel_idx > 0:
                    if st.button("🖨️ Print Pending Rx", key="btn_print_pending_rx", use_container_width=True):
                        st.session_state["_pharm_pending_print_obj"] = pending_rx_list[p_sel_idx - 1]
                        st.rerun()
            if p_sel_idx > 0:
                selected_rx_obj = pending_rx_list[p_sel_idx - 1]

            if st.session_state.get("_pharm_pending_print_obj"):
                render_letterhead_prescription_print(st.session_state["_pharm_pending_print_obj"])
                if st.button("✖ Close Pending Print Preview", key="close_pend_print"):
                    st.session_state["_pharm_pending_print_obj"] = None
                    st.rerun()

    st.subheader("1. Patient Counter — Dr Fees & Medicine Sale")

    rx_tag = f"tok_{selected_rx_obj.get('entry_id')}_{selected_rx_obj.get('token_no')}_{selected_rx_obj.get('patient_name')}" if selected_rx_obj else "manual"
    prefill_patient = str(selected_rx_obj.get("patient_name", "")) if selected_rx_obj else ""
    prefill_age = str(selected_rx_obj.get("age", "")) if selected_rx_obj else ""
    prefill_doc = str(selected_rx_obj.get("doctor_name", DEFAULT_DOCTOR_NAME)) if selected_rx_obj else DEFAULT_DOCTOR_NAME
    prefill_rx_id = str(selected_rx_obj.get("entry_id", "")) if selected_rx_obj else ""
    prefill_tok = str(selected_rx_obj.get("token_no", "")) if selected_rx_obj else ""
    prefill_note = f"Token #{prefill_tok}" if prefill_tok else ""

    if selected_rx_obj and float(selected_rx_obj.get("dr_fee", 0) or 0) > 0:
        st.caption(f"Doctor Suggested Fee: **₹{int(float(selected_rx_obj.get('dr_fee', 0)))}** — Enter under **Dr Fee Cash** or **Dr Fee PhonePe**, OR click **Mark as Pending** if patient will pay/collect later.")

    with st.form("patient_counter_batch_form", clear_on_submit=False):
        c1, c2 = st.columns(2)
        with c1:
            cnt_date = st.date_input("Date*", value=date.today(), format="DD/MM/YYYY", key=_widget_key("cnt_date"))
        with c2:
            cnt_staff = render_staff_selector("Staff Name", "cnt_staff")

        c3, c4 = st.columns(2)
        with c3:
            cnt_patient = st.text_input(
                "Patient Name*",
                value=prefill_patient,
                placeholder="Ramesh / Walk-in",
                key=f"{_widget_key('cnt_patient')}_{rx_tag}",
            )
        with c4:
            cnt_doctor = st.text_input(
                "Doctor Name",
                value=prefill_doc or DEFAULT_DOCTOR_NAME,
                key=f"{_widget_key('cnt_doctor')}_{rx_tag}",
            )

        f1, f2 = st.columns(2)
        with f1:
            dr_cash = amount_input("Dr Fee Cash (₹)", key=f"cnt_dr_cash_{rx_tag}", default_val=None)
        with f2:
            dr_phonepe = amount_input("Dr Fee PhonePe (₹)", key=f"cnt_dr_phonepe_{rx_tag}", default_val=None)

        f3, f4 = st.columns(2)
        with f3:
            med_cash = amount_input("Medicine Cash (₹)", key=f"cnt_med_cash_{rx_tag}")
        with f4:
            med_phonepe = amount_input("Medicine PhonePe (₹)", key=f"cnt_med_phonepe_{rx_tag}")

        cnt_notes = st.text_input(
            "Notes / Pending Reason (Optional)",
            value=prefill_note,
            placeholder="Token # / Will return evening for payment & medicines",
            key=f"{_widget_key('cnt_notes')}_{rx_tag}",
        )

        sb_col1, sb_col2 = st.columns([3.0, 1.8])
        with sb_col1:
            save_cnt_clicked = st.form_submit_button("⚡ Save Patient Entry", type="primary", use_container_width=True)
        with sb_col2:
            mark_pending_clicked = st.form_submit_button("⏳ Mark as Pending (Later)", use_container_width=True)

    sel_iso = to_iso_date(cnt_date)

    if mark_pending_clicked:
        p_clean = cnt_patient.strip()
        if not p_clean:
            st.warning("Please enter Patient Name before marking as Pending.")
        else:
            pend_note_txt = cnt_notes.strip() or "Will return later for payment / medicines"
            if prefill_rx_id:
                for _rx_item in st.session_state.get("store_prescriptions", []):
                    if str(_rx_item.get("entry_id", "")).strip() == prefill_rx_id:
                        _rx_item["status"] = "PENDING_PHARMACY"
                        _rx_item["pending_note"] = pend_note_txt
                fire_and_forget_backend({
                    "action": "update_prescription",
                    "sheet_name": "OP_Prescriptions",
                    "entry_id": prefill_rx_id,
                    "status": "PENDING_PHARMACY",
                    "pending_note": pend_note_txt,
                })
            else:
                new_pend_tok = _next_token_for_date(st.session_state.get("store_prescriptions", []), sel_iso, commit=True)
                new_pend_id = f"RX-{sel_iso.replace('-', '')}-{new_pend_tok}"
                new_pend_obj = {
                    "entry_id": new_pend_id,
                    "token_no": new_pend_tok,
                    "date": sel_iso,
                    "patient_name": p_clean,
                    "age": "",
                    "gender": "",
                    "doctor_name": cnt_doctor.strip() or DEFAULT_DOCTOR_NAME,
                    "dr_fee": 0,
                    "medicines_json": [],
                    "status": "PENDING_PHARMACY",
                    "pending_note": pend_note_txt,
                }
                st.session_state["store_prescriptions"] = st.session_state.get("store_prescriptions", []) + [new_pend_obj]
                fire_and_forget_backend({
                    "action": "reception_forward_patient",
                    "entry_id": new_pend_id,
                    "date": sel_iso,
                    "token_no": new_pend_tok,
                    "patient_name": p_clean,
                    "doctor_name": cnt_doctor.strip() or DEFAULT_DOCTOR_NAME,
                    "status": "PENDING_PHARMACY",
                    "pending_note": pend_note_txt,
                })
            st.session_state["_pharm_rx_sel_ver"] = int(st.session_state.get("_pharm_rx_sel_ver", 0)) + 1
            reset_form_keys(["cnt_patient", "cnt_dr_cash", "cnt_dr_phonepe", "cnt_med_cash", "cnt_med_phonepe", "cnt_notes"])
            st.toast(f"⏳ Moved {p_clean} to Pending List — Next Token Loaded!")
            st.rerun()

    if save_cnt_clicked:
        dr_total = dr_cash + dr_phonepe
        med_total = med_cash + med_phonepe
        grand_total = dr_total + med_total

        if not cnt_date:
            st.warning("Please select a date.")
        elif not cnt_patient.strip():
            st.warning("Please enter Patient Name (or 'Walk-in').")
        elif grand_total <= 0:
            st.warning("Enter Dr Fees or Medicine Amount before saving (or click Mark as Pending).")
        else:
            next_pt_id = generate_sequential_entry_id("PT", df_counter, "entry_id", cnt_date, sheet_name="Patient_Counter")
            next_dr_id = generate_sequential_entry_id("DR", df_dr, "entry_id", cnt_date, sheet_name="Dr_Fees")
            next_op_id = generate_sequential_entry_id("OP", df_op, "entry_id", cnt_date, sheet_name="OP_Sales")
            doc_clean = cnt_doctor.strip() if dr_total > 0 else "Medicine Only"
            p_base = cnt_patient.strip()
            p_clean = f"{p_base} ({prefill_age})" if (prefill_age and f"({prefill_age})" not in p_base) else p_base

            day_existing_cnt = 0
            if not df_counter.empty and "date" in df_counter.columns:
                day_existing_cnt = int((df_counter["date"].apply(normalize_iso_date) == sel_iso).sum())
            op_count_val = day_existing_cnt + 1
            op_label = f"OP #{op_count_val}"

            _append_local_row("Patient_Counter", {
                "entry_id": next_pt_id,
                "date": sel_iso,
                "staff_name": cnt_staff,
                "patient_name": p_clean,
                "dr_cash": dr_cash,
                "dr_phonepe": dr_phonepe,
                "med_cash": med_cash,
                "med_phonepe": med_phonepe,
                "grand_total": grand_total,
                "OP Count": op_label,
            })
            if dr_total > 0:
                _append_local_row("Dr_Fees", {
                    "entry_id": next_dr_id,
                    "date": sel_iso,
                    "staff_name": cnt_staff,
                    "patient_name": p_clean,
                    "doctor_name": doc_clean,
                    "cash": dr_cash,
                    "phonepe": dr_phonepe,
                    "total": dr_total,
                    "notes": op_label,
                })
            if med_total > 0:
                _append_local_row("OP_Sales", {
                    "entry_id": next_op_id,
                    "date": sel_iso,
                    "staff_name": cnt_staff,
                    "patient_name": p_clean,
                    "cash": med_cash,
                    "phonepe": med_phonepe,
                    "total": med_total,
                    "notes": op_label,
                })
            if prefill_rx_id:
                for _rx_item in st.session_state.get("store_prescriptions", []):
                    if str(_rx_item.get("entry_id", "")).strip() == prefill_rx_id:
                        _rx_item["status"] = "COMPLETED"
                        _rx_item["pt_entry_id"] = next_pt_id

            fire_and_forget_backend({
                "action": "add_patient_counter",
                "entry_id": next_pt_id,
                "dr_entry_id": next_dr_id,
                "op_entry_id": next_op_id,
                "date": sel_iso,
                "staff_name": cnt_staff,
                "patient_name": p_clean,
                "doctor_name": doc_clean,
                "dr_cash": dr_cash,
                "dr_phonepe": dr_phonepe,
                "dr_total": dr_total,
                "med_cash": med_cash,
                "med_phonepe": med_phonepe,
                "med_total": med_total,
                "grand_total": grand_total,
                "op_count": op_count_val,
                "notes": op_label,
                "rx_entry_id": prefill_rx_id,
            })

            st.session_state["_pharm_rx_sel_ver"] = int(st.session_state.get("_pharm_rx_sel_ver", 0)) + 1
            reset_form_keys(["cnt_patient", "cnt_dr_cash", "cnt_dr_phonepe", "cnt_med_cash", "cnt_med_phonepe", "cnt_notes"])
            st.toast(f"Saved {next_pt_id} ({p_clean}): ₹{grand_total:,.0f} — Next Token Ready!")
            st.rerun()

    df_counter = st.session_state["store_counter"]
    today_cnt = df_counter[df_counter["date"].apply(normalize_iso_date) == TODAY_ISO] if not df_counter.empty else pd.DataFrame()
    if not today_cnt.empty:
        d_dr_c = float(today_cnt["dr_cash"].sum())
        d_dr_p = float(today_cnt["dr_phonepe"].sum())
        d_med_c = float(today_cnt["med_cash"].sum())
        d_med_p = float(today_cnt["med_phonepe"].sum())
        st.markdown(f"#### Today's Summary ({format_ddmmyyyy(TODAY_ISO)}) — {len(today_cnt)} Patients")
        m1, m2 = st.columns(2)
        m1.metric("Dr Fees (Cash / UPI)", f"₹{(d_dr_c + d_dr_p):,.0f}", delta=f"Cash ₹{d_dr_c:,.0f} | UPI ₹{d_dr_p:,.0f}")
        m2.metric("Medicine OP (Cash / UPI)", f"₹{(d_med_c + d_med_p):,.0f}", delta=f"Cash ₹{d_med_c:,.0f} | UPI ₹{d_med_p:,.0f}")
        m3, m4 = st.columns(2)
        m3.metric("Total Cash Collected", f"₹{(d_dr_c + d_med_c):,.0f}")
        m4.metric("Total PhonePe Collected", f"₹{(d_dr_p + d_med_p):,.0f}")

    hdr_left, hdr_right = st.columns([3.8, 1.5])
    with hdr_left:
        st.markdown(f"<div class='section-hdr-title'>Patient Counter Entries ({format_ddmmyyyy(TODAY_ISO)})</div>", unsafe_allow_html=True)
    with hdr_right:
        hist_open_cnt = bool(st.session_state.get("show_hist_cnt", False))
        if st.button("📜 Transactions History", key="btn_tx_history_cnt", use_container_width=True):
            st.session_state["show_hist_cnt"] = not hist_open_cnt
            st.rerun()

    def _recalc_counter(orig, upd):
        dc = float(upd.get("dr_cash", 0.0))
        dp = float(upd.get("dr_phonepe", 0.0))
        mc = float(upd.get("med_cash", 0.0))
        mp = float(upd.get("med_phonepe", 0.0))
        dt = dc + dp
        mt = mc + mp
        return {**upd, "grand_total": dt + mt}

    cnt_fields = [
        {"name": "date", "label": "Date", "type": "date"},
        {"name": "staff_name", "label": "Staff", "type": "select", "options": STAFF_NAMES},
        {"name": "patient_name", "label": "Patient Name", "type": "text"},
        {"name": "dr_cash", "label": "Dr Cash (₹)", "type": "float"},
        {"name": "dr_phonepe", "label": "Dr PhonePe (₹)", "type": "float"},
        {"name": "med_cash", "label": "Med Cash (₹)", "type": "float"},
        {"name": "med_phonepe", "label": "Med PhonePe (₹)", "type": "float"},
    ]
    cnt_disp_cols = ["entry_id", "date", "staff_name", "patient_name", "dr_cash", "dr_phonepe", "med_cash", "med_phonepe", "grand_total"]

    render_editable_entries_table(
        tab_key="cnt",
        sheet_name="Patient_Counter",
        raw_df=today_cnt,
        id_col="entry_id",
        prefix="PT",
        add_action="add_patient_counter",
        display_cols_override=cnt_disp_cols,
        editable_fields=cnt_fields,
        recalc_fn=_recalc_counter,
    )

    if st.session_state.get("show_hist_cnt", False):
        render_datewise_history_panel(
            tab_key="cnt",
            full_df=df_counter,
            id_col="entry_id",
            prefix="PT",
            add_action="add_patient_counter",
            editable_fields=cnt_fields,
            recalc_fn=_recalc_counter,
            display_cols_override=cnt_disp_cols,
        )

# =============================================================================
# TAB 2: 2. Expenditure
# =============================================================================
elif selected_tab == "2. Expenditure":
    st.subheader("2. Expenditure (Cash Only)")

    with st.form("expenditure_batch_form", clear_on_submit=False):
        c1, c2 = st.columns(2)
        with c1:
            exp_date = st.date_input("Date*", value=date.today(), format="DD/MM/YYYY", key=_widget_key("exp_date"))
        with c2:
            exp_staff = render_staff_selector("Staff Name", "exp_staff")

        c3, c4 = st.columns(2)
        with c3:
            exp_category = st.selectbox("Expense Category*", EXPENSE_CATEGORY_OPTIONS, index=0, key=_widget_key("exp_cat_select"))
        with c4:
            exp_cash_amt = amount_input("Cash Amount (₹)*", key="exp_cash_amt")

        exp_notes = st.text_input("Description*", placeholder="Distributor name, Tea, Covers, Auto, etc.", key=_widget_key("exp_notes"))
        save_exp_clicked = st.form_submit_button("⚡ Save Cash Expenditure", type="primary", use_container_width=True)

    sel_iso = to_iso_date(exp_date)

    if save_exp_clicked:
        if not exp_date:
            st.warning("Please select a date.")
        elif exp_category == "Select":
            st.warning("Please select an Expense Category.")
        elif exp_cash_amt <= 0:
            st.warning("Enter Cash amount.")
        else:
            next_exp_id = generate_sequential_entry_id("EXP", df_exp, "entry_id", exp_date, sheet_name="Expenditures")
            n_clean = exp_notes.strip()

            _append_local_row("Expenditures", {
                "entry_id": next_exp_id,
                "date": sel_iso,
                "staff_name": exp_staff,
                "category": exp_category,
                "cash_amount": exp_cash_amt,
                "notes": n_clean,
            })

            fire_and_forget_backend({
                "action": "add_expenditure",
                "entry_id": next_exp_id,
                "date": sel_iso,
                "staff_name": exp_staff,
                "category": exp_category,
                "cash_amount": exp_cash_amt,
                "notes": n_clean,
            })

            reset_form_keys(["exp_cash_amt", "exp_notes", "exp_cat_select"])
            st.toast(f"Saved {next_exp_id} ({exp_category}): ₹{exp_cash_amt:,.2f}")
            st.rerun()

    df_exp = st.session_state["store_exp"]
    today_exp = df_exp[df_exp["date"].apply(normalize_iso_date) == TODAY_ISO] if not df_exp.empty else pd.DataFrame()

    eh_left, eh_right = st.columns([3.8, 1.5])
    with eh_left:
        st.markdown(f"<div class='section-hdr-title'>Cash Expenditure Entries ({format_ddmmyyyy(TODAY_ISO)})</div>", unsafe_allow_html=True)
    with eh_right:
        if st.button("📜 Transactions History", key="btn_tx_history_exp", use_container_width=True):
            st.session_state["show_hist_exp"] = not bool(st.session_state.get("show_hist_exp", False))
            st.rerun()

    exp_fields = [
        {"name": "date", "label": "Date", "type": "date"},
        {"name": "staff_name", "label": "Staff", "type": "select", "options": STAFF_NAMES},
        {"name": "category", "label": "Category", "type": "select", "options": [x for x in EXPENSE_CATEGORY_OPTIONS if x != "Select"]},
        {"name": "cash_amount", "label": "Cash Amount (₹)", "type": "float"},
        {"name": "notes", "label": "Notes", "type": "text"},
    ]
    exp_disp_cols = ["entry_id", "date", "staff_name", "category", "cash_amount", "notes"]

    render_editable_entries_table(
        tab_key="exp",
        sheet_name="Expenditures",
        raw_df=today_exp,
        id_col="entry_id",
        prefix="EXP",
        add_action="add_expenditure",
        display_cols_override=exp_disp_cols,
        editable_fields=exp_fields,
        recalc_fn=None,
    )

    if st.session_state.get("show_hist_exp", False):
        render_datewise_history_panel(
            tab_key="exp",
            full_df=df_exp,
            id_col="entry_id",
            prefix="EXP",
            add_action="add_expenditure",
            editable_fields=exp_fields,
            recalc_fn=None,
            display_cols_override=exp_disp_cols,
        )

# =============================================================================
# TAB 3: 3. Owner Handover
# =============================================================================
elif selected_tab == "3. Owner Handover":
    st.subheader("3. End-of-Day Owner Handover")

    c1, c2 = st.columns(2)
    with c1:
        ho_date = st.date_input("Date*", value=date.today(), format="DD/MM/YYYY", key="ho_date")
    with c2:
        ho_staff = render_staff_selector("Handover By (Staff)", "ho_staff")

    sel_d_str = to_iso_date(ho_date)
    sel_ddmmyyyy = format_ddmmyyyy(sel_d_str)

    suggested_open = 0.0
    if not df_handover.empty and "retained_in_counter" in df_handover.columns:
        prev_rows = df_handover[df_handover["date"].astype(str) < sel_d_str].sort_values(by="date", ascending=False)
        if not prev_rows.empty:
            suggested_open = float(prev_rows.iloc[0]["retained_in_counter"])

    day_cnt = df_counter[df_counter["date"].apply(normalize_iso_date) == sel_d_str] if not df_counter.empty else pd.DataFrame()
    if not day_cnt.empty:
        dr_c = float(day_cnt["dr_cash"].sum())
        dr_p = float(day_cnt["dr_phonepe"].sum())
        op_c = float(day_cnt["med_cash"].sum())
        op_p = float(day_cnt["med_phonepe"].sum())
    else:
        dr_c = float(df_dr[df_dr["date"].astype(str).str.strip() == sel_d_str]["cash"].sum()) if not df_dr.empty else 0.0
        dr_p = float(df_dr[df_dr["date"].astype(str).str.strip() == sel_d_str]["phonepe"].sum()) if not df_dr.empty else 0.0
        op_c = float(df_op[df_op["date"].astype(str).str.strip() == sel_d_str]["cash"].sum()) if not df_op.empty else 0.0
        op_p = float(df_op[df_op["date"].astype(str).str.strip() == sel_d_str]["phonepe"].sum()) if not df_op.empty else 0.0

    day_exp = df_exp[df_exp["date"].apply(normalize_iso_date) == sel_d_str] if not df_exp.empty else pd.DataFrame()
    exp_c = float(day_exp["cash_amount"].sum()) if not day_exp.empty else 0.0

    total_cash_in = dr_c + op_c
    total_phonepe_in = dr_p + op_p
    total_cash_out = exp_c
    expected_cash_default = suggested_open + total_cash_in - total_cash_out

    _ho_snap_key = f"_ho_calc_snap_{sel_d_str}"
    if expected_cash_default > 0 or _ho_snap_key not in st.session_state:
        st.session_state[_ho_snap_key] = expected_cash_default
    if expected_cash_default <= 0 and float(st.session_state.get(_ho_snap_key, 0.0)) > 0:
        expected_cash_default = float(st.session_state[_ho_snap_key])

    s1, s2 = st.columns(2)
    s1.metric("Dr Fees (Cash / UPI)", f"₹{dr_c:,.0f} / ₹{dr_p:,.0f}")
    s2.metric("Medicine OP (Cash / UPI)", f"₹{op_c:,.0f} / ₹{op_p:,.0f}")
    s3, s4 = st.columns(2)
    s3.metric("Total Collection", f"₹{(total_cash_in + total_phonepe_in):,.0f}", delta=f"Cash ₹{total_cash_in:,.0f} | UPI ₹{total_phonepe_in:,.0f}")
    s4.metric("Cash Expenditure", f"₹{total_cash_out:,.0f}")

    if not day_cnt.empty or not day_exp.empty:
        st.markdown("#### Staff-Wise Day Summary")
        staff_summary_rows = []
        all_day_staff = sorted(list(set(
            (day_cnt["staff_name"].dropna().astype(str).tolist() if not day_cnt.empty else []) +
            (day_exp["staff_name"].dropna().astype(str).tolist() if not day_exp.empty else [])
        )))
        for stf in all_day_staff:
            s_c = day_cnt[day_cnt["staff_name"].astype(str) == stf] if not day_cnt.empty else pd.DataFrame()
            s_e = day_exp[day_exp["staff_name"].astype(str) == stf] if not day_exp.empty else pd.DataFrame()
            stf_dr_c = float(s_c["dr_cash"].sum()) if not s_c.empty else 0.0
            stf_dr_p = float(s_c["dr_phonepe"].sum()) if not s_c.empty else 0.0
            stf_med_c = float(s_c["med_cash"].sum()) if not s_c.empty else 0.0
            stf_med_p = float(s_c["med_phonepe"].sum()) if not s_c.empty else 0.0
            stf_exp = float(s_e["cash_amount"].sum()) if not s_e.empty else 0.0
            stf_net_cash = (stf_dr_c + stf_med_c) - stf_exp
            staff_summary_rows.append({
                "Staff Name": stf,
                "Patients": len(s_c),
                "Dr Cash": f"₹{stf_dr_c:,.0f}",
                "Dr UPI": f"₹{stf_dr_p:,.0f}",
                "Med Cash": f"₹{stf_med_c:,.0f}",
                "Med UPI": f"₹{stf_med_p:,.0f}",
                "Cash Exp": f"₹{stf_exp:,.0f}",
                "Net Cash": f"₹{stf_net_cash:,.0f}",
            })
        if staff_summary_rows:
            st.markdown(
                _build_mobile_responsive_table(
                    ["Staff Name", "Patients", "Dr Cash", "Dr UPI", "Med Cash", "Med UPI", "Cash Exp", "Net Cash"],
                    staff_summary_rows,
                ),
                unsafe_allow_html=True,
            )

    st.divider()
    with st.form("handover_batch_form", clear_on_submit=False):
        col_l, col_r = st.columns(2)
        with col_l:
            opening_cash = amount_input("Opening Cash (₹)", key=f"ho_open_{sel_d_str}", default_val=suggested_open)
            actual_cash = amount_input("Actual Cash Counted (₹)", key=f"ho_actual_{sel_d_str}", default_val=max(0.0, expected_cash_default))
        with col_r:
            handover_amt = amount_input("Handover to Owner (₹)", key=f"ho_amt_{sel_d_str}", default_val=max(0.0, expected_cash_default))
            ho_notes = st.text_input("Notes", placeholder="End of day handover", key=f"ho_notes_{sel_d_str}")

        st.info(f"**Expected Counter Cash:** ₹{expected_cash_default:,.2f}")
        save_ho_clicked = st.form_submit_button("⚡ Save Owner Handover", type="primary", use_container_width=True)

    expected_cash = opening_cash + total_cash_in - total_cash_out
    retained_cash = actual_cash - handover_amt

    if save_ho_clicked:
        next_ho_id = generate_sequential_entry_id("HO", df_handover, "entry_id", ho_date, sheet_name="Owner_Handovers")
        ho_payload = {
            "entry_id": next_ho_id,
            "date": sel_d_str,
            "staff_name": ho_staff,
            "opening_cash": opening_cash,
            "total_cash_in": total_cash_in,
            "total_phonepe_in": total_phonepe_in,
            "total_cash_out": total_cash_out,
            "expected_cash": expected_cash,
            "actual_cash": actual_cash,
            "handover_to_owner": handover_amt,
            "retained_in_counter": retained_cash,
            "notes": ho_notes.strip(),
        }
        _append_local_row("Owner_Handovers", ho_payload)
        fire_and_forget_backend({"action": "add_handover", **ho_payload})
        st.toast(f"Saved {next_ho_id}")
        st.rerun()

    st.markdown("### WhatsApp Daily Report to Owner")
    wa_msg = f"""*SRI LAKSHMI GAYATRI MEDICALS ({sel_ddmmyyyy})*
Closed By: {ho_staff}
==================================
Opening Cash: ₹{opening_cash:,.0f}

COLLECTIONS (Cash | PhonePe):
• Dr Fees: ₹{dr_c:,.0f} | ₹{dr_p:,.0f}
• Medicine OP Sale: ₹{op_c:,.0f} | ₹{op_p:,.0f}
• Total In: Cash ₹{total_cash_in:,.0f} | PhonePe ₹{total_phonepe_in:,.0f}

EXPENDITURE (Cash Only):
• Total Cash Spent: ₹{exp_c:,.0f}
==================================
Expected Cash: ₹{expected_cash:,.0f}
Actual Cash: ₹{actual_cash:,.0f}
Handover to Owner: ₹{handover_amt:,.0f}
Next Day Counter Cash: ₹{retained_cash:,.0f}"""

    _copy_b64 = base64.b64encode(wa_msg.encode("utf-8")).decode("utf-8")
    _dl_b64 = base64.b64encode(wa_msg.encode("utf-8")).decode("utf-8")
    _dl_fname = f"WhatsApp_Report_{sel_ddmmyyyy.replace('/', '-')}.txt"
    _escaped_pre = wa_msg.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

    st.components.v1.html(
        f"""
        <div id="waCardWrap" style="
            background:#18181b; border:1px solid rgba(255,255,255,0.14); border-radius:10px;
            padding:12px 14px 16px 14px; font-family:ui-monospace,SFMono-Regular,Menlo,Monaco,Consolas,monospace; color:#f4f4f5;">
            <div style="display:flex; align-items:center; justify-content:space-between; margin-bottom:8px; padding-bottom:6px; border-bottom:1px solid rgba(255,255,255,0.1);">
                <span style="font-size:12px; font-weight:700; color:#99f6e4;">WhatsApp Report Card (Copy &amp; Send)</span>
                <div style="display:flex; align-items:center; gap:6px;">
                    <button id="waCopyBtn" onclick="copyWaCard()" title="Copy" style="
                        width:30px; height:30px; border-radius:6px; border:1px solid rgba(255,255,255,0.18);
                        background:#27272a; color:#ffffff; font-size:14px; cursor:pointer;">📋</button>
                    <a href="data:text/plain;base64,{_dl_b64}" download="{_dl_fname}" title="Download" style="
                        display:inline-flex; align-items:center; justify-content:center;
                        width:30px; height:30px; border-radius:6px; border:1px solid rgba(255,255,255,0.18);
                        background:#27272a; color:#ffffff; font-size:14px; text-decoration:none;">⬇</a>
                </div>
            </div>
            <pre style="margin:0; white-space:pre-wrap; font-size:13px; line-height:1.45; color:#f4f4f5;">{_escaped_pre}</pre>
        </div>
        <script>
        function getWaText() {{
            const raw = atob("{_copy_b64}");
            const bytes = Uint8Array.from(raw, c => c.charCodeAt(0));
            return new TextDecoder().decode(bytes);
        }}
        function copyWaCard() {{
            const text = getWaText();
            const btn = document.getElementById("waCopyBtn");
            if (navigator.clipboard && navigator.clipboard.writeText) {{
                navigator.clipboard.writeText(text).then(() => {{
                    btn.textContent = "✓";
                    setTimeout(() => {{ btn.textContent = "📋"; }}, 1200);
                }}).catch(() => {{}});
            }}
        }}
        function resizeWaFrame() {{
            try {{
                const wrap = document.getElementById("waCardWrap");
                if (wrap && window.frameElement) {{
                    window.frameElement.style.height = (wrap.scrollHeight + 16) + "px";
                }}
            }} catch (e) {{}}
        }}
        window.addEventListener("load", resizeWaFrame);
        setTimeout(resizeWaFrame, 80);
        </script>
        """,
        height=400,
    )

    df_handover = st.session_state["store_handover"]
    today_ho = df_handover[df_handover["date"].apply(normalize_iso_date) == TODAY_ISO] if not df_handover.empty else pd.DataFrame()

    hh_left, hh_right = st.columns([3.8, 1.5])
    with hh_left:
        st.markdown(f"<div class='section-hdr-title'>Owner Handover Entries ({format_ddmmyyyy(TODAY_ISO)})</div>", unsafe_allow_html=True)
    with hh_right:
        if st.button("📜 Transactions History", key="btn_tx_history_ho", use_container_width=True):
            st.session_state["show_hist_ho"] = not bool(st.session_state.get("show_hist_ho", False))
            st.rerun()

    def _recalc_ho(orig, upd):
        act = float(upd.get("actual_cash", 0.0))
        ho_a = float(upd.get("handover_to_owner", 0.0))
        return {**upd, "retained_in_counter": act - ho_a}

    ho_fields = [
        {"name": "date", "label": "Date", "type": "date"},
        {"name": "staff_name", "label": "Staff", "type": "select", "options": STAFF_NAMES},
        {"name": "actual_cash", "label": "Actual Cash (₹)", "type": "float"},
        {"name": "handover_to_owner", "label": "Handover (₹)", "type": "float"},
        {"name": "notes", "label": "Notes", "type": "text"},
    ]
    ho_disp_cols = ["entry_id", "date", "staff_name", "opening_cash", "total_cash_in", "total_cash_out", "actual_cash", "handover_to_owner", "retained_in_counter"]

    render_editable_entries_table(
        tab_key="ho",
        sheet_name="Owner_Handovers",
        raw_df=today_ho,
        id_col="entry_id",
        prefix="HO",
        add_action="add_handover",
        display_cols_override=ho_disp_cols,
        editable_fields=ho_fields,
        recalc_fn=_recalc_ho,
    )

    if st.session_state.get("show_hist_ho", False):
        render_datewise_history_panel(
            tab_key="ho",
            full_df=df_handover,
            id_col="entry_id",
            prefix="HO",
            add_action="add_handover",
            editable_fields=ho_fields,
            recalc_fn=_recalc_ho,
            display_cols_override=ho_disp_cols,
        )

# =============================================================================
# TAB 4: 4. Reports (Owner View)
# =============================================================================
elif selected_tab == "4. Reports":
    if not st.session_state.get("owner_unlocked", False):
        st.warning("Monthly Report is restricted to Owner. Enter Owner PIN:")
        with st.form("tab4_owner_pin_form"):
            o_pin = st.text_input("Owner PIN", type="password", placeholder="••••")
            o_sub = st.form_submit_button("Unlock Reports", type="primary")
        if o_sub:
            if str(o_pin or "").strip() == _get_effective_owner_pin() and _get_effective_owner_pin():
                st.session_state["owner_unlocked"] = True
                if not _is_strict_staff_session():
                    st.session_state["auth_role"] = "owner"
                st.rerun()
            else:
                st.error("Invalid Owner PIN.")
        st.stop()

    rc1, rc2 = st.columns([5, 1])
    with rc1:
        st.subheader("4. Monthly & Daily Reports (Owner View)")
    with rc2:
        if st.button("Refresh Data", use_container_width=True):
            force_remote_reload()
            st.rerun()

    all_dates = []
    for dframe in [df_counter, df_op, df_dr, df_exp, df_handover]:
        if not dframe.empty and "date" in dframe.columns:
            all_dates.extend(dframe["date"].dropna().astype(str).tolist())

    current_ym = date.today().strftime("%Y-%m")
    parsed_months = set([current_ym])
    for d_str in all_dates:
        if len(d_str) >= 7:
            parsed_months.add(d_str[:7])

    month_options = ["All Time"] + sorted(list(parsed_months), reverse=True)
    sel_month = st.selectbox("Select Month", month_options, index=1 if len(month_options) > 1 else 0)

    def filter_by_month(df):
        if df.empty or "date" not in df.columns or sel_month == "All Time":
            return df
        return df[df["date"].astype(str).str.startswith(sel_month)]

    f_cnt = filter_by_month(df_counter)
    f_op = filter_by_month(df_op)
    f_dr = filter_by_month(df_dr)
    f_exp = filter_by_month(df_exp)
    f_ho = filter_by_month(df_handover)

    if not f_cnt.empty:
        tot_dr_c, tot_dr_p = f_cnt["dr_cash"].sum(), f_cnt["dr_phonepe"].sum()
        tot_op_c, tot_op_p = f_cnt["med_cash"].sum(), f_cnt["med_phonepe"].sum()
    else:
        tot_dr_c, tot_dr_p = f_dr["cash"].sum(), f_dr["phonepe"].sum()
        tot_op_c, tot_op_p = f_op["cash"].sum(), f_op["phonepe"].sum()

    tot_exp_c = f_exp["cash_amount"].sum()
    tot_ho_owner = f_ho["handover_to_owner"].sum()

    grand_cash_in = tot_dr_c + tot_op_c
    grand_phonepe_in = tot_dr_p + tot_op_p
    grand_total_in = grand_cash_in + grand_phonepe_in

    st.markdown(f"### Summary — {sel_month}")
    m1, m2 = st.columns(2)
    m1.metric("Dr Fees Total", f"₹{(tot_dr_c + tot_dr_p):,.0f}", delta=f"Cash ₹{tot_dr_c:,.0f} | UPI ₹{tot_dr_p:,.0f}")
    m2.metric("Medicine OP Total", f"₹{(tot_op_c + tot_op_p):,.0f}", delta=f"Cash ₹{tot_op_c:,.0f} | UPI ₹{tot_op_p:,.0f}")
    m3, m4 = st.columns(2)
    m3.metric("Cash Expenditure", f"₹{tot_exp_c:,.0f}")
    m4.metric("Owner Handover", f"₹{tot_ho_owner:,.0f}")

    breakdown_df = pd.DataFrame([
        {"Category": "Dr Fees", "Cash (₹)": tot_dr_c, "PhonePe (₹)": tot_dr_p, "Total (₹)": tot_dr_c + tot_dr_p},
        {"Category": "Medicine OP Sale", "Cash (₹)": tot_op_c, "PhonePe (₹)": tot_op_p, "Total (₹)": tot_op_c + tot_op_p},
        {"Category": "Expenditure (Cash Only)", "Cash (₹)": tot_exp_c, "PhonePe (₹)": 0.0, "Total (₹)": tot_exp_c},
        {"Category": "Owner Handover", "Cash (₹)": tot_ho_owner, "PhonePe (₹)": 0.0, "Total (₹)": tot_ho_owner},
        {
            "Category": "NET COLLECTION (Dr + OP)",
            "Cash (₹)": grand_cash_in,
            "PhonePe (₹)": grand_phonepe_in,
            "Total (₹)": grand_total_in,
        },
    ])
    st.markdown(
        _build_mobile_responsive_table(
            ["Category", "Cash (₹)", "PhonePe (₹)", "Total (₹)"],
            [
                {
                    "Category": r["Category"],
                    "Cash (₹)": _fmt_inr(r["Cash (₹)"]),
                    "PhonePe (₹)": _fmt_inr(r["PhonePe (₹)"]),
                    "Total (₹)": _fmt_inr(r["Total (₹)"]),
                }
                for _, r in breakdown_df.iterrows()
            ],
        ),
        unsafe_allow_html=True,
    )

    chart_df = pd.DataFrame({
        "Section": ["Dr Fees", "Medicine OP Sale", "Cash Expenditure"],
        "Cash": [tot_dr_c, tot_op_c, tot_exp_c],
        "PhonePe": [tot_dr_p, tot_op_p, 0.0],
    })
    import plotly.express as px
    fig = px.bar(chart_df, x="Section", y=["Cash", "PhonePe"], barmode="group", title=f"{sel_month} — Cash vs PhonePe")
    st.plotly_chart(fig, use_container_width=True)

    st.divider()
    st.markdown("### Export Full Workbook (Separate Sheets)")
    full_wb = build_excel_bytes(
        {
            "Patient_Counter": append_grand_total_row(f_cnt),
            "Dr_Fees": append_grand_total_row(f_dr),
            "OP_Sales": append_grand_total_row(f_op),
            "Expenditures": append_grand_total_row(f_exp),
            "Owner_Handovers": append_grand_total_row(f_ho),
        },
        summary_rows=breakdown_df.to_dict("records"),
    )
    if full_wb is not None:
        st.download_button(
            label=f"Download All Sheets Workbook ({sel_month}.xlsx)",
            data=full_wb,
            file_name=f"SLGM_Report_{sel_month}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True,
            key=f"dl_full_wb_{sel_month}",
        )
