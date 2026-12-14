import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import base64
import io
import os
from datetime import date, datetime
from PIL import Image

# -----------------------------------------------------------------------------
# 1. PAGE CONFIG (Full-Width Workspace, No Sidebar)
# -----------------------------------------------------------------------------
_favicon = "🏥"
for _logo_file in ["logo.png", "logo.jpg", "logo.jpeg", "logo.webp"]:
    if os.path.exists(_logo_file):
        try:
            _favicon = Image.open(_logo_file)
            break
        except Exception:
            pass

st.set_page_config(
    page_title="Sri Lakshmi Gayatri Medicals — Dr Fees, OP Sale & Expenditure",
    page_icon=_favicon,
    layout="wide",
    initial_sidebar_state="collapsed",
)

# -----------------------------------------------------------------------------
# 2. CSS (Single-Line Nav Centered, Horizontal Scroll Tables on Mobile)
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
        height: 1.6rem !important;
        min-height: 1.6rem !important;
    }
    .block-container {
        padding-top: 1.35rem !important;
        padding-bottom: 1.8rem !important;
        max-width: 1140px !important;
        margin-left: auto !important;
        margin-right: auto !important;
    }

    /* Banner Styling */
    .top-banner {
        background: linear-gradient(135deg, #0f766e 0%, #115e59 55%, #134e4a 100%);
        padding: 0.9rem 1.3rem;
        border-radius: 12px;
        color: #ffffff;
        margin-bottom: 0.7rem;
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        justify-content: center;
        gap: 14px;
        box-shadow: 0 4px 14px rgba(15, 118, 110, 0.25);
        text-align: center;
    }
    .banner-text-box {
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
    }
    .banner-title {
        margin: 0;
        color: #ffffff;
        font-size: clamp(1.55rem, 2.8vw, 2.35rem);
        font-weight: 800;
        line-height: 1.2;
    }
    .banner-subtitle {
        margin: 3px 0 0 0;
        color: #ccfbf1;
        font-size: clamp(0.95rem, 1.3vw, 1.12rem);
        font-weight: 600;
        line-height: 1.25;
    }

    /* Readable font size & single-line labels */
    html, body, [class*="st-"], .stMarkdown, .stMarkdown p, .stMarkdown li,
    label, .stTextInput label, .stSelectbox label, .stDateInput label, .stRadio label,
    .stCheckbox label, .stAlert, .stCaption, [data-testid="stCaptionContainer"] {
        font-size: 0.95rem !important;
        line-height: 1.32 !important;
    }
    label, .stTextInput label, .stSelectbox label, .stDateInput label,
    [data-testid="stMetricLabel"], .stMarkdown h1, .stMarkdown h2, .stMarkdown h3, .stMarkdown h4 {
        white-space: nowrap !important;
    }
    input, textarea, select, [data-testid="stDataFrame"], [data-testid="stTable"], code, pre {
        font-size: 0.95rem !important;
    }
    [data-testid="stMetricValue"] {
        font-size: 1.25rem !important;
        font-weight: 800 !important;
        white-space: nowrap !important;
    }

    /* Centered Horizontal Navigation Bar Directly Below Banner */
    [data-testid="stRadio"] {
        display: flex !important;
        flex-direction: row !important;
        align-items: center !important;
        justify-content: center !important;
        width: 100% !important;
        margin: 0 auto 0.35rem auto !important;
    }
    [data-testid="stRadio"] > div {
        display: flex !important;
        justify-content: center !important;
        width: 100% !important;
    }
    [data-testid="stRadio"] > label {
        display: none !important;
    }
    div[role="radiogroup"] {
        display: flex !important;
        flex-direction: row !important;
        flex-wrap: nowrap !important;
        justify-content: center !important;
        align-items: center !important;
        margin: 0 auto !important;
        width: fit-content !important;
        max-width: 100% !important;
        overflow-x: auto !important;
        gap: 6px !important;
        background-color: rgba(15, 118, 110, 0.08) !important;
        padding: 6px 12px !important;
        border-radius: 12px !important;
        border: 1px solid rgba(15, 118, 110, 0.25) !important;
    }
    div[role="radiogroup"] label {
        padding: 5px 10px !important;
        border-radius: 8px !important;
        font-weight: 700 !important;
        font-size: 0.88rem !important;
        white-space: nowrap !important;
        flex-shrink: 0 !important;
    }

    /* Mobile-friendly Navigation & Horizontal Tables (<= 768px) */
    @media (max-width: 768px) {
        .block-container {
            padding-left: 0.65rem !important;
            padding-right: 0.65rem !important;
            padding-top: 1.1rem !important;
        }
        div[role="radiogroup"] {
            flex-wrap: wrap !important;
            justify-content: center !important;
            width: 100% !important;
            overflow-x: visible !important;
            gap: 6px !important;
            padding: 8px !important;
        }
        div[role="radiogroup"] label {
            padding: 8px 10px !important;
            font-size: 0.86rem !important;
            min-height: 38px !important;
            display: inline-flex !important;
            align-items: center !important;
            background: rgba(255, 255, 255, 0.05) !important;
            border: 1px solid rgba(94, 234, 212, 0.2) !important;
        }
        [data-testid="stVerticalBlock"]:has(.slgm-tbl-marker) {
            overflow-x: auto !important;
            -webkit-overflow-scrolling: touch !important;
            padding-bottom: 6px !important;
        }
        [data-testid="stVerticalBlock"]:has(.slgm-tbl-marker) [data-testid="stHorizontalBlock"] {
            flex-wrap: nowrap !important;
            flex-direction: row !important;
            min-width: 760px !important;
            width: max-content !important;
        }
        [data-testid="stVerticalBlock"]:has(.slgm-tbl-marker) [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {
            flex: 0 0 auto !important;
            min-width: 90px !important;
            width: auto !important;
        }
    }

    input::placeholder {
        opacity: 0.5 !important;
        font-style: italic;
    }

    .stButton>button, .stDownloadButton>button {
        border-radius: 7px;
        font-weight: 700;
        padding: 0.45rem 0.8rem;
        font-size: 0.92rem !important;
        white-space: nowrap !important;
    }

    /* Compact Edit & Delete icon buttons */
    button[kind="secondary"] {
        padding: 0.06rem 0.3rem !important;
        font-size: 0.78rem !important;
        min-height: 1.5rem !important;
        height: 1.5rem !important;
        line-height: 1.0 !important;
        border-radius: 5px !important;
    }

    [data-testid="stHorizontalBlock"] {
        gap: 0.45rem !important;
        align-items: center;
    }

    /* Clean Single-Line Table Styling */
    .tbl-card {
        border: 1px solid rgba(255, 255, 255, 0.14);
        border-radius: 8px;
        padding: 6px 10px;
        background: rgba(255, 255, 255, 0.02);
        margin-bottom: 8px;
    }
    .tbl-cell {
        white-space: nowrap !important;
        overflow: hidden;
        text-overflow: ellipsis;
        font-size: 0.86rem !important;
        padding: 3px 0;
    }
    .tbl-hdr {
        white-space: nowrap !important;
        overflow: hidden;
        text-overflow: ellipsis;
        font-size: 0.84rem !important;
        font-weight: 700 !important;
        color: #5eead4;
        padding-bottom: 2px;
    }
</style>
""", unsafe_allow_html=True)

# -----------------------------------------------------------------------------
# 3. LOGO & HEADER BANNER
# -----------------------------------------------------------------------------
@st.cache_data(show_spinner=False)
def get_logo_base64():
    for fname in ["logo.png", "logo.jpg", "logo.jpeg", "logo.webp"]:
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
    f'style="width:72px;height:72px;border-radius:50%;object-fit:cover;background:transparent;flex-shrink:0;" />'
    if logo_src
    else '<div style="width:72px;height:72px;border-radius:50%;background:rgba(255,255,255,0.18);color:#ffffff;display:flex;align-items:center;justify-content:center;font-size:28px;font-weight:bold;flex-shrink:0;">🏥</div>'
)

st.markdown(f"""
<div class="top-banner">
    {logo_html}
    <div class="banner-text-box">
        <div class="banner-title">Sri Lakshmi Gayatri Medicals</div>
        <div class="banner-subtitle">Patient Counter — Dr Fees, OP Sale &amp; Cash Expenditure</div>
    </div>
</div>
""", unsafe_allow_html=True)

# -----------------------------------------------------------------------------
# 4. SECRETS, AUTH & BACKEND CONNECTION
# -----------------------------------------------------------------------------
APPS_SCRIPT_URL = st.secrets.get("APPS_SCRIPT_URL", "")
STAFF_NAMES = st.secrets.get("STAFF_NAMES", ["Staff 1", "Staff 2"])

_DEFAULT_STAFF_PIN_MAP = {
    "staff 1": "2222",
    "staff 2": "3333",
    "eswara rao": "2222",
    "hemachandra": "3333",
    "dinesh": "4444",
}
_secret_pin_map = st.secrets.get("STAFF_PINS", {})
STAFF_PIN_MAP = {k.strip().lower(): str(v).strip() for k, v in _DEFAULT_STAFF_PIN_MAP.items()}
if isinstance(_secret_pin_map, dict):
    for _k, _v in _secret_pin_map.items():
        if str(_k).strip() and str(_v).strip():
            STAFF_PIN_MAP[str(_k).strip().lower()] = str(_v).strip()

_raw_staff_pin = st.secrets.get("STAFF_PIN", ["2222", "3333", "4444"])
if isinstance(_raw_staff_pin, (list, tuple)):
    STAFF_PINS = [str(p).strip() for p in _raw_staff_pin if str(p).strip()]
else:
    STAFF_PINS = [p.strip() for p in str(_raw_staff_pin or "").split(",") if p.strip()]

OWNER_PIN = str(st.secrets.get("OWNER_PIN", "1111")).strip()
OWNER_NAME = str(st.secrets.get("OWNER_NAME", "Dr K.V.Ram Kumar")).strip()
DEFAULT_DOCTOR_NAME = str(st.secrets.get("DEFAULT_DOCTOR_NAME", "Dr K.V.Ram Kumar")).strip()

@st.cache_data(ttl=120, show_spinner=False)
def _cached_get_all_data(url: str, cache_epoch: int):
    if not url:
        return {"status": "error", "message": "APPS_SCRIPT_URL not set in Streamlit Secrets."}
    try:
        resp = requests.post(url, json={"action": "get_all_data"}, timeout=10)
        return resp.json()
    except Exception as e:
        return {"status": "error", "message": f"Connection error: {str(e)}"}

def get_cache_epoch() -> int:
    return int(st.session_state.get("_cache_epoch", 0))

def bump_cache_epoch():
    st.session_state["_cache_epoch"] = get_cache_epoch() + 1
    _cached_get_all_data.clear()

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

def render_login_gate():
    if st.session_state.get("auth_role") in ("staff", "owner"):
        return True

    _, mid_col, _ = st.columns([1.4, 1.2, 1.4])
    with mid_col:
        with st.container(border=True):
            st.markdown("### Staff & Owner Login")
            st.caption("Authorized Staff (2) and Owner access only.")

            role_choice = st.selectbox("Login As", ["Staff", "Owner"], key="login_role_select")
            is_owner_role = role_choice == "Owner"
            name_label = "Owner Name" if is_owner_role else "Staff Name"
            placeholder_name = "-- Select Name --"
            if is_owner_role:
                name_options = [OWNER_NAME]
            else:
                name_options = [placeholder_name] + [n for n in STAFF_NAMES if n != placeholder_name]

            with st.form("login_gate_form", clear_on_submit=False):
                selected_person = st.selectbox(name_label, name_options, index=0, key="login_person_select")
                entered_pin = st.text_input("Enter PIN", type="password", placeholder="••••", key="login_pin_input")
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
                        st.error("Invalid Owner PIN.")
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
                reset_target_options = [f"Owner ({OWNER_NAME})"] + [n for n in STAFF_NAMES if n != placeholder_name]
                r_target = st.selectbox("Select Account", reset_target_options, key="reset_pin_target")
                r_col1, r_col2 = st.columns(2)
                with r_col1:
                    r_owner_pin = st.text_input("Owner PIN", type="password", placeholder="••••", key="reset_confirm_owner_pin")
                with r_col2:
                    r_new_pin = st.text_input("New PIN (4+ digits)", type="password", placeholder="••••", key="reset_new_pin_val")

                if st.button("Reset PIN", key="btn_do_reset_pin", use_container_width=True):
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

def get_staff_dropdown_config():
    locked_staff = str(st.session_state.get("staff_locked_user", "") or "").strip()
    logged_user = (locked_staff or str(st.session_state.get("auth_user", "") or "").strip())
    if _is_strict_staff_session() and logged_user:
        return [logged_user], 0, True
    is_owner = (st.session_state.get("auth_role") == "owner")
    opts = list(STAFF_NAMES)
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

_HTTP_SESSION = requests.Session()

def call_backend(payload: dict):
    if not APPS_SCRIPT_URL:
        return {"status": "error", "message": "APPS_SCRIPT_URL not set in Streamlit Secrets."}
    enriched = dict(payload or {})
    action = enriched.get("action", "")

    if action == "get_all_data":
        return _cached_get_all_data(APPS_SCRIPT_URL, get_cache_epoch())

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
    if action == "delete_entry" and auth_user and not enriched.get("deleted_by"):
        enriched["deleted_by"] = auth_user

    try:
        resp = _HTTP_SESSION.post(APPS_SCRIPT_URL, json=enriched, timeout=10)
        res_json = resp.json()
        if res_json.get("status") == "success":
            bump_cache_epoch()
        return res_json
    except Exception as e:
        return {"status": "error", "message": f"Connection error: {str(e)}"}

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

def amount_input(label: str, key: str, default_val: float = None, on_enter_callback=None) -> float:
    wkey = _widget_key(key)
    init_str = f"{default_val:.2f}" if (default_val is not None and default_val > 0) else ""
    raw_val = st.text_input(
        label,
        value=init_str,
        placeholder="0.00",
        key=wkey,
        on_change=on_enter_callback,
    )
    cleaned = str(raw_val).replace(",", "").strip()
    if not cleaned:
        return 0.0
    try:
        return max(0.0, float(cleaned))
    except ValueError:
        st.caption("Enter numbers only.")
        return 0.0

def format_ddmmyyyy(d_val) -> str:
    if not d_val:
        return ""
    s = str(d_val).strip()
    if len(s) >= 10 and s[4] == "-" and s[7] == "-":
        parts = s[:10].split("-")
        return f"{parts[2]}/{parts[1]}/{parts[0]}"
    return s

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
    non_empty_mask = df.apply(lambda r: any(str(r[c]).strip() not in ("", "None", "nan") for c in df.columns), axis=1)
    return df[non_empty_mask].reset_index(drop=True)

def to_num(df, cols):
    for c in cols:
        if c in df.columns:
            df[c] = pd.to_numeric(df[c].astype(str).str.replace(",", "").str.strip(), errors="coerce").fillna(0.0)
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
    p = str(prefix).strip().upper()
    if not p and "-" in s:
        p = s.split("-", 1)[0].strip()
    digits = "".join(ch for ch in s if ch.isdigit())
    if len(digits) >= 6 and digits[:4].isdigit() and 2000 <= int(digits[:4]) <= 2099 and len(digits) <= 10:
        return f"{p}-{digits}" if p else s
    yr_str = date_str[:4] if (len(str(date_str)) >= 4 and str(date_str)[:4].isdigit()) else str(date.today().year)
    return f"{p}-{yr_str}{idx_one_based:02d}" if p else s

def generate_sequential_entry_id(prefix: str, df: pd.DataFrame, id_col: str = "entry_id", target_date_obj=None) -> str:
    yr = target_date_obj.year if isinstance(target_date_obj, date) else date.today().year
    p = str(prefix).strip().upper()
    max_seq = 0
    if df is not None and not df.empty and id_col in df.columns:
        for raw_id in df[id_col].dropna().astype(str):
            s = raw_id.strip().upper()
            yr_n, seq_n, is_yr_seq = _extract_year_and_seq(s)
            if s.startswith(f"{p}-") and is_yr_seq and yr_n == yr:
                max_seq = max(max_seq, seq_n)
    return f"{p}-{yr}{max_seq + 1:02d}"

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

def _update_row_in_sheet(sheet_name: str, raw_row: dict, updates: dict, id_col: str, add_action: str, target_id_for_sheet: str = ""):
    merged = dict(raw_row)
    merged.update(updates)
    old_real_id = str(raw_row.get(id_col, "")).strip()
    new_sheet_id = str(target_id_for_sheet or old_real_id).strip()
    if new_sheet_id:
        merged[id_col] = new_sheet_id
        merged["entry_id"] = new_sheet_id

    res_up = call_backend({
        "action": "update_entry",
        "sheet_name": sheet_name,
        "entry_id": old_real_id,
        "new_entry_id": new_sheet_id,
        "id_col": id_col,
        "change_details": merged.get("change_details", ""),
        "actor_name": merged.get("actor_name", ""),
        "actor_role": merged.get("actor_role", ""),
        "data": merged,
        **merged,
    })
    if res_up.get("status") == "success":
        return res_up

    res_del = call_backend({"action": "delete_entry", "sheet_name": sheet_name, "entry_id": old_real_id})
    if res_del.get("status") != "success":
        return res_del
    return call_backend({"action": add_action, **merged})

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
):
    if raw_df is None or raw_df.empty:
        return

    disp_df = sort_sequential_df(raw_df, id_col, ascending=True).copy()
    raw_sorted = disp_df.copy()

    if prefix and id_col in disp_df.columns:
        for _i in range(len(disp_df)):
            _d_s = str(disp_df.at[_i, "date"] if "date" in disp_df.columns else "")
            disp_df.at[_i, id_col] = format_short_id(disp_df.at[_i, id_col], prefix=prefix, date_str=_d_s, idx_one_based=_i + 1)

    edit_state_key = f"editing_row_{tab_key}"
    editing_real_id = st.session_state.get(edit_state_key, None)

    default_hide = {"notes", "_seq_sort", "created_at", "updated_at", "actor_role"}
    if display_cols_override:
        base_cols = [c for c in display_cols_override if c in disp_df.columns]
    else:
        base_cols = [c for c in disp_df.columns if c not in default_hide]

    col_weights = []
    for c in base_cols:
        if c in (id_col, "date"):
            col_weights.append(1.15)
        elif c in ("staff_name", "patient_name", "doctor_name", "category", "actor_name"):
            col_weights.append(1.35)
        else:
            col_weights.append(1.0)
    col_weights.append(0.85)

    with st.container():
        st.markdown("<div class='slgm-tbl-marker tbl-card'>", unsafe_allow_html=True)
        hdr_cols = st.columns(col_weights)
        for idx_c, c in enumerate(base_cols):
            hdr_cols[idx_c].markdown(f"<div class='tbl-hdr' title='{c}'>{c}</div>", unsafe_allow_html=True)
        hdr_cols[-1].markdown("<div class='tbl-hdr'>Actions</div>", unsafe_allow_html=True)
        st.markdown("<hr style='margin:2px 0 5px 0;opacity:0.25;'>", unsafe_allow_html=True)

        for r_idx in range(len(disp_df)):
            row_disp = disp_df.iloc[r_idx]
            row_raw = raw_sorted.iloc[r_idx].to_dict()
            real_id = str(row_raw.get(id_col, "")).strip()
            is_editing = (editing_real_id == real_id and real_id != "")

            row_cols = st.columns(col_weights)
            for idx_c, c in enumerate(base_cols):
                val = row_disp[c]
                if c == "date":
                    val_str = format_ddmmyyyy(val)
                elif isinstance(val, (int, float)) and c != id_col:
                    val_str = f"₹{float(val):,.0f}" if float(val).is_integer() else f"₹{float(val):,.2f}"
                else:
                    val_str = str(val)
                row_cols[idx_c].markdown(f"<div class='tbl-cell' title='{val_str}'>{val_str}</div>", unsafe_allow_html=True)

            with row_cols[-1]:
                b1, b2 = st.columns(2)
                with b1:
                    if st.button("✏️", key=f"ed_btn_{tab_key}_{r_idx}_{real_id}", help="Edit"):
                        st.session_state[edit_state_key] = None if is_editing else real_id
                        st.rerun()
                with b2:
                    del_clicked = st.button("🗑️", key=f"dl_btn_{tab_key}_{r_idx}_{real_id}", help="Delete")

            if del_clicked:
                if not real_id:
                    st.warning("Entry ID missing.")
                else:
                    res_d = call_backend({"action": "delete_entry", "sheet_name": sheet_name, "entry_id": real_id})
                    if res_d.get("status") == "success":
                        if st.session_state.get(edit_state_key) == real_id:
                            st.session_state[edit_state_key] = None
                        st.toast("Entry deleted.")
                        st.rerun()
                    else:
                        st.error(res_d.get("message"))

            if is_editing:
                with st.container(border=True):
                    st.markdown(f"**Edit Entry: `{row_disp[id_col]}`**")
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
                        _diff_parts = []
                        for _k_d, _new_v_d in final_updates.items():
                            _old_v_d = row_raw.get(_k_d, "")
                            _os, _ns = str(_old_v_d).strip(), str(_new_v_d).strip()
                            try:
                                _of = float(str(_old_v_d).replace(",", "").strip())
                                _nf = float(str(_new_v_d).replace(",", "").strip())
                                if abs(_of - _nf) > 1e-6:
                                    _diff_parts.append(f"{_k_d}: {_of:g} -> {_nf:g}")
                                continue
                            except Exception:
                                pass
                            if _os != _ns:
                                _diff_parts.append(f"{_k_d}: '{_os}' -> '{_ns}'")
                        _change_summary = " | ".join(_diff_parts) if _diff_parts else "No field value changed"
                        _actor_u = str(st.session_state.get("staff_locked_user") or st.session_state.get("auth_user") or "").strip()
                        _role_u = "staff" if _is_strict_staff_session() else str(st.session_state.get("auth_role") or "").strip()
                        res_u = _update_row_in_sheet(
                            sheet_name,
                            row_raw,
                            {**final_updates, "change_details": _change_summary, "actor_name": _actor_u, "actor_role": _role_u},
                            id_col,
                            add_action,
                            target_id_for_sheet=str(row_disp[id_col]),
                        )
                        if res_u.get("status") == "success":
                            st.session_state[edit_state_key] = None
                            st.toast("Changes saved.")
                            st.rerun()
                        else:
                            st.error(res_u.get("message"))

        st.markdown("</div>", unsafe_allow_html=True)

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

def render_report_downloads(prefix_key, filename_base, df, summary_rows=None):
    df_with_gt = append_grand_total_row(df) if (df is not None and not df.empty) else None
    csv_bytes = df_with_gt.to_csv(index=False).encode("utf-8-sig") if (df_with_gt is not None and not df_with_gt.empty) else "No records found\n".encode("utf-8-sig")
    xlsx_sheets = {filename_base[:28]: df_with_gt if df_with_gt is not None else df}
    xlsx_summary = list(summary_rows) if summary_rows else None
    xlsx_bytes = build_excel_bytes(xlsx_sheets, summary_rows=xlsx_summary)
    if xlsx_bytes is not None:
        c1, c2 = st.columns(2)
        c1.download_button(
            label=f"Download Excel ({filename_base}.xlsx)",
            data=xlsx_bytes,
            file_name=f"{filename_base}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True,
            key=f"dl_xlsx_{prefix_key}",
        )
        c2.download_button(
            label=f"Download CSV ({filename_base}.csv)",
            data=csv_bytes,
            file_name=f"{filename_base}.csv",
            mime="text/csv",
            use_container_width=True,
            key=f"dl_csv_{prefix_key}",
        )
    else:
        st.download_button(
            label=f"Download CSV ({filename_base}.csv)",
            data=csv_bytes,
            file_name=f"{filename_base}.csv",
            mime="text/csv",
            use_container_width=True,
            key=f"dl_csv_{prefix_key}",
        )

# -----------------------------------------------------------------------------
# 5. LOGIN & DATA LOAD
# -----------------------------------------------------------------------------
render_login_gate()

all_res = call_backend({"action": "get_all_data"})

if isinstance(all_res, dict) and all_res.get("status") == "success":
    df_counter = safe_df(
        _extract_sheet_records(all_res, ["patient_counter", "Patient_Counter"]),
        ["entry_id", "date", "staff_name", "patient_name", "doctor_name", "dr_cash", "dr_phonepe", "dr_total", "med_cash", "med_phonepe", "med_total", "grand_total", "notes"],
    )
    df_op = safe_df(_extract_sheet_records(all_res, ["op_sales", "OP_Sales"]), ["entry_id", "date", "staff_name", "patient_name", "cash", "phonepe", "total", "notes"])
    df_dr = safe_df(_extract_sheet_records(all_res, ["dr_fees", "Dr_Fees"]), ["entry_id", "date", "staff_name", "patient_name", "doctor_name", "cash", "phonepe", "total", "notes"])
    df_exp = safe_df(_extract_sheet_records(all_res, ["expenditures", "Expenditures"]), ["entry_id", "date", "staff_name", "category", "cash_amount", "notes"])
    df_handover = safe_df(_extract_sheet_records(all_res, ["handovers", "Owner_Handovers"]), ["entry_id", "date", "staff_name", "opening_cash", "total_cash_in", "total_phonepe_in", "total_cash_out", "expected_cash", "actual_cash", "handover_to_owner", "retained_in_counter", "notes"])
    df_audit = safe_df(_extract_sheet_records(all_res, ["audit_logs", "Audit_Logs"]), ["timestamp", "action", "sheet_name", "entry_id", "actor_name", "actor_role", "details"])
else:
    if isinstance(all_res, dict) and all_res.get("message"):
        st.caption(f"Sync notice: {all_res.get('message')}")
    df_counter = safe_df([], ["entry_id", "date", "staff_name", "patient_name", "doctor_name", "dr_cash", "dr_phonepe", "dr_total", "med_cash", "med_phonepe", "med_total", "grand_total", "notes"])
    df_op = safe_df([], ["entry_id", "date", "staff_name", "patient_name", "cash", "phonepe", "total", "notes"])
    df_dr = safe_df([], ["entry_id", "date", "staff_name", "patient_name", "doctor_name", "cash", "phonepe", "total", "notes"])
    df_exp = safe_df([], ["entry_id", "date", "staff_name", "category", "cash_amount", "notes"])
    df_handover = safe_df([], ["entry_id", "date", "staff_name", "opening_cash", "total_cash_in", "total_phonepe_in", "total_cash_out", "expected_cash", "actual_cash", "handover_to_owner", "retained_in_counter", "notes"])
    df_audit = safe_df([], ["timestamp", "action", "sheet_name", "entry_id", "actor_name", "actor_role", "details"])

df_counter = to_num(df_counter, ["dr_cash", "dr_phonepe", "dr_total", "med_cash", "med_phonepe", "med_total", "grand_total"])
df_op = to_num(df_op, ["cash", "phonepe", "total"])
df_dr = to_num(df_dr, ["cash", "phonepe", "total"])
df_exp = to_num(df_exp, ["cash_amount"])
df_handover = to_num(df_handover, ["opening_cash", "total_cash_in", "total_phonepe_in", "total_cash_out", "expected_cash", "actual_cash", "handover_to_owner", "retained_in_counter"])

# -----------------------------------------------------------------------------
# 6. FOCUSED 4-TAB NAVIGATION
# -----------------------------------------------------------------------------
TABS = [
    "1. Patient Counter (Dr + OP)",
    "2. Expenditure (Cash)",
    "3. Owner Handover",
    "4. Reports & Audit",
]

prev_selected_tab = st.session_state.get("_prev_selected_tab", None)
selected_tab = st.radio(
    "Select Section",
    TABS,
    horizontal=True,
    key="main_nav_tab_radio",
)
if prev_selected_tab == "4. Reports & Audit" and selected_tab != "4. Reports & Audit":
    st.session_state["owner_unlocked"] = False
st.session_state["_prev_selected_tab"] = selected_tab

_u_col, _l_col = st.columns([7, 1])
with _u_col:
    _disp_user = st.session_state.get("staff_locked_user") or st.session_state.get("auth_user", "")
    _disp_role = "STAFF" if _is_strict_staff_session() else str(st.session_state.get("auth_role", "")).upper()
    st.caption(f"Logged in: **{_disp_user}** ({_disp_role})")
with _l_col:
    if st.button("Logout", key="btn_logout_top", use_container_width=True):
        st.session_state["auth_role"] = None
        st.session_state["auth_user"] = None
        st.session_state["staff_locked_user"] = None
        st.session_state["staff_session_locked"] = False
        st.session_state["owner_unlocked"] = False
        st.rerun()

st.markdown("<hr style='margin:4px 0 10px 0;opacity:0.2;'>", unsafe_allow_html=True)

EXPENSE_CATEGORY_OPTIONS = [
    "Select",
    "Tea & Tiffin",
    "Covers & Stationery",
    "Cleaning & Maintenance",
    "Transport & Auto",
    "Electricity & Internet",
    "Advance & Other Expenses",
]

# =============================================================================
# TAB 1: 1. Patient Counter (Dr Fees + Medicine OP Sale Together)
# =============================================================================
if selected_tab == "1. Patient Counter (Dr + OP)":
    st.subheader("1. Patient Counter — Dr Fees & Medicine Sale")
    st.caption("Enter Patient Name, Dr Fees (Cash/PhonePe) and Medicine Amount (Cash/PhonePe) in one place. If Doctor is not available, leave Dr Fees as 0 and enter Medicine Amount only.")

    def _submit_counter():
        st.session_state["_trigger_save_counter"] = True

    c1, c2, c3, c4 = st.columns([1.1, 1.4, 1.2, 1.1])
    with c1:
        cnt_date = st.date_input(
            "Date*",
            value=date.today(),
            format="DD/MM/YYYY",
            key="cnt_date",
            on_change=reset_form_keys,
            args=(["cnt_patient", "cnt_dr_cash", "cnt_dr_phonepe", "cnt_med_cash", "cnt_med_phonepe", "cnt_notes"],),
        )
    with c2:
        cnt_patient = st.text_input("Patient Name*", placeholder="Ramesh / Walk-in Customer", key=_widget_key("cnt_patient"))
    with c3:
        cnt_doctor = st.text_input("Doctor Name", value=DEFAULT_DOCTOR_NAME, key=_widget_key("cnt_doctor"))
    with c4:
        cnt_staff = render_staff_selector("Staff Name", "cnt_staff")

    # Single-line compact amount entry for Dr Fees + Medicine Amount
    f1, f2, f3, f4, f5 = st.columns([1, 1, 1, 1, 1.2])
    with f1:
        dr_cash = amount_input("Dr Fee Cash (₹)", key="cnt_dr_cash", on_enter_callback=_submit_counter)
    with f2:
        dr_phonepe = amount_input("Dr Fee PhonePe (₹)", key="cnt_dr_phonepe", on_enter_callback=_submit_counter)
    with f3:
        med_cash = amount_input("Medicine Cash (₹)", key="cnt_med_cash", on_enter_callback=_submit_counter)
    with f4:
        med_phonepe = amount_input("Medicine PhonePe (₹)", key="cnt_med_phonepe", on_enter_callback=_submit_counter)

    dr_total = dr_cash + dr_phonepe
    med_total = med_cash + med_phonepe
    grand_total = dr_total + med_total

    with f5:
        st.metric("Patient Total", f"₹{grand_total:,.2f}", delta=f"Dr ₹{dr_total:,.0f} | Med ₹{med_total:,.0f}")

    cnt_notes = st.text_input("Notes (Optional)", placeholder="Rx / Walk-in medicine only", key=_widget_key("cnt_notes"), on_change=_submit_counter)

    sel_iso = to_iso_date(cnt_date)
    next_pt_id = generate_sequential_entry_id("PT", df_counter, "entry_id", cnt_date)
    next_dr_id = generate_sequential_entry_id("DR", df_dr, "entry_id", cnt_date)
    next_op_id = generate_sequential_entry_id("OP", df_op, "entry_id", cnt_date)

    save_cnt_clicked = st.button("Save Patient Entry", type="primary", use_container_width=True, key="btn_save_cnt") or st.session_state.pop("_trigger_save_counter", False)

    if save_cnt_clicked:
        if not cnt_date:
            st.warning("Please select a date.")
        elif not cnt_patient.strip():
            st.warning("Please enter Patient Name (or 'Walk-in' for medicine-only customer).")
        elif grand_total <= 0:
            st.warning("Enter Dr Fees or Medicine Amount (Cash / PhonePe) before saving.")
        else:
            res = call_backend({
                "action": "add_patient_counter",
                "entry_id": next_pt_id,
                "dr_entry_id": next_dr_id,
                "op_entry_id": next_op_id,
                "date": sel_iso,
                "staff_name": cnt_staff,
                "patient_name": cnt_patient.strip(),
                "doctor_name": cnt_doctor.strip() if dr_total > 0 else "Medicine Only",
                "dr_cash": dr_cash,
                "dr_phonepe": dr_phonepe,
                "dr_total": dr_total,
                "med_cash": med_cash,
                "med_phonepe": med_phonepe,
                "med_total": med_total,
                "grand_total": grand_total,
                "notes": cnt_notes.strip(),
            })
            if res.get("status") == "success":
                reset_form_keys(["cnt_patient", "cnt_dr_cash", "cnt_dr_phonepe", "cnt_med_cash", "cnt_med_phonepe", "cnt_notes"])
                st.toast(f"Saved {cnt_patient.strip()}: Dr ₹{dr_total:,.0f} + Med ₹{med_total:,.0f}")
                st.rerun()
            else:
                st.error(res.get("message"))

    # Live Day Summary for Selected Date
    day_cnt = df_counter[df_counter["date"].astype(str).str.strip() == sel_iso] if not df_counter.empty else pd.DataFrame()
    if not day_cnt.empty:
        d_dr_c = float(day_cnt["dr_cash"].sum())
        d_dr_p = float(day_cnt["dr_phonepe"].sum())
        d_med_c = float(day_cnt["med_cash"].sum())
        d_med_p = float(day_cnt["med_phonepe"].sum())
        st.markdown(f"#### Today's Counter Summary ({format_ddmmyyyy(sel_iso)}) — {len(day_cnt)} Patients")
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Dr Fees (Cash / UPI)", f"₹{(d_dr_c + d_dr_p):,.0f}", delta=f"Cash ₹{d_dr_c:,.0f} | UPI ₹{d_dr_p:,.0f}")
        m2.metric("Medicine OP (Cash / UPI)", f"₹{(d_med_c + d_med_p):,.0f}", delta=f"Cash ₹{d_med_c:,.0f} | UPI ₹{d_med_p:,.0f}")
        m3.metric("Total Cash Collected", f"₹{(d_dr_c + d_med_c):,.0f}")
        m4.metric("Total PhonePe Collected", f"₹{(d_dr_p + d_med_p):,.0f}")

    if not df_counter.empty:
        st.markdown("#### Patient Counter Entries (Edit / Delete)")
        def _recalc_counter(orig, upd):
            dc = float(upd.get("dr_cash", 0.0))
            dp = float(upd.get("dr_phonepe", 0.0))
            mc = float(upd.get("med_cash", 0.0))
            mp = float(upd.get("med_phonepe", 0.0))
            dt = dc + dp
            mt = mc + mp
            return {**upd, "dr_total": dt, "med_total": mt, "grand_total": dt + mt}

        render_editable_entries_table(
            tab_key="cnt",
            sheet_name="Patient_Counter",
            raw_df=df_counter,
            id_col="entry_id",
            prefix="PT",
            add_action="add_patient_counter",
            display_cols_override=["entry_id", "date", "staff_name", "patient_name", "dr_cash", "dr_phonepe", "med_cash", "med_phonepe", "grand_total"],
            editable_fields=[
                {"name": "date", "label": "Date", "type": "date"},
                {"name": "staff_name", "label": "Staff", "type": "select", "options": STAFF_NAMES},
                {"name": "patient_name", "label": "Patient Name", "type": "text"},
                {"name": "dr_cash", "label": "Dr Cash (₹)", "type": "float"},
                {"name": "dr_phonepe", "label": "Dr PhonePe (₹)", "type": "float"},
                {"name": "med_cash", "label": "Med Cash (₹)", "type": "float"},
                {"name": "med_phonepe", "label": "Med PhonePe (₹)", "type": "float"},
                {"name": "notes", "label": "Notes", "type": "text"},
            ],
            recalc_fn=_recalc_counter,
        )

# =============================================================================
# TAB 2: 2. Expenditure (Cash Only)
# =============================================================================
elif selected_tab == "2. Expenditure (Cash)":
    st.subheader("2. Expenditure (Cash Only)")

    def _submit_exp():
        st.session_state["_trigger_save_exp"] = True

    c1, c2 = st.columns(2)
    with c1:
        exp_date = st.date_input("Date*", value=date.today(), format="DD/MM/YYYY", key="exp_date", on_change=reset_form_keys, args=(["exp_cash_amt", "exp_notes"],))
        exp_category = st.selectbox("Expense Category*", EXPENSE_CATEGORY_OPTIONS, index=0, key=_widget_key("exp_cat_select"))
    with c2:
        exp_staff = render_staff_selector("Staff Name", "exp_staff")
        exp_cash_amt = amount_input("Cash Expenditure (₹)*", key="exp_cash_amt", on_enter_callback=_submit_exp)

    exp_notes = st.text_input("Description*", placeholder="Tea, Covers, Auto, etc.", key=_widget_key("exp_notes"), on_change=_submit_exp)

    sel_iso = to_iso_date(exp_date)
    next_exp_id = generate_sequential_entry_id("EXP", df_exp, "entry_id", exp_date)
    save_exp_clicked = st.button("Save Cash Expenditure", type="primary", use_container_width=True, key="btn_save_exp") or st.session_state.pop("_trigger_save_exp", False)

    if save_exp_clicked:
        if not exp_date:
            st.warning("Please select a date.")
        elif exp_category == "Select":
            st.warning("Please select an Expense Category.")
        elif exp_cash_amt <= 0:
            st.warning("Enter Cash amount.")
        else:
            res = call_backend({
                "action": "add_expenditure",
                "entry_id": next_exp_id,
                "date": sel_iso,
                "staff_name": exp_staff,
                "category": exp_category,
                "cash_amount": exp_cash_amt,
                "notes": exp_notes.strip(),
            })
            if res.get("status") == "success":
                reset_form_keys(["exp_cash_amt", "exp_notes", "exp_cat_select"])
                st.toast(f"Saved Cash Expenditure: ₹{exp_cash_amt:,.2f}")
                st.rerun()
            else:
                st.error(res.get("message"))

    if not df_exp.empty:
        st.markdown("#### Cash Expenditure Entries")
        render_editable_entries_table(
            tab_key="exp",
            sheet_name="Expenditures",
            raw_df=df_exp,
            id_col="entry_id",
            prefix="EXP",
            add_action="add_expenditure",
            display_cols_override=["entry_id", "date", "staff_name", "category", "cash_amount", "notes"],
            editable_fields=[
                {"name": "date", "label": "Date", "type": "date"},
                {"name": "staff_name", "label": "Staff", "type": "select", "options": STAFF_NAMES},
                {"name": "category", "label": "Category", "type": "select", "options": [x for x in EXPENSE_CATEGORY_OPTIONS if x != "Select"]},
                {"name": "cash_amount", "label": "Cash Amount (₹)", "type": "float"},
                {"name": "notes", "label": "Notes", "type": "text"},
            ],
            recalc_fn=None,
        )

# =============================================================================
# TAB 3: 3. Owner Handover (End-of-Day Closing & Staff-Wise Breakdown)
# =============================================================================
elif selected_tab == "3. Owner Handover":
    st.subheader("3. End-of-Day Owner Handover")

    def _submit_ho():
        st.session_state["_trigger_save_ho"] = True

    c1, c2 = st.columns(2)
    with c1:
        ho_date = st.date_input("Date*", value=date.today(), format="DD/MM/YYYY", key="ho_date", on_change=reset_form_keys, args=(["ho_open", "ho_actual", "ho_amt", "ho_notes"],))
    with c2:
        ho_staff = render_staff_selector("Handover By (Staff)", "ho_staff")

    sel_d_str = to_iso_date(ho_date)
    sel_ddmmyyyy = format_ddmmyyyy(sel_d_str)

    suggested_open = 0.0
    if not df_handover.empty and "retained_in_counter" in df_handover.columns:
        prev_rows = df_handover[df_handover["date"].astype(str) < sel_d_str].sort_values(by="date", ascending=False)
        if not prev_rows.empty:
            suggested_open = float(prev_rows.iloc[0]["retained_in_counter"])

    # Calculate totals from Patient_Counter (or fallback to Dr_Fees + OP_Sales if Counter is empty)
    day_cnt = df_counter[df_counter["date"].astype(str).str.strip() == sel_d_str] if not df_counter.empty else pd.DataFrame()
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

    day_exp = df_exp[df_exp["date"].astype(str).str.strip() == sel_d_str] if not df_exp.empty else pd.DataFrame()
    exp_c = float(day_exp["cash_amount"].sum()) if not day_exp.empty else 0.0

    total_cash_in = dr_c + op_c
    total_phonepe_in = dr_p + op_p
    total_cash_out = exp_c

    s1, s2, s3, s4 = st.columns(4)
    s1.metric("Dr Fees (Cash / UPI)", f"₹{dr_c:,.0f} / ₹{dr_p:,.0f}")
    s2.metric("Medicine OP (Cash / UPI)", f"₹{op_c:,.0f} / ₹{op_p:,.0f}")
    s3.metric("Total Collection", f"₹{(total_cash_in + total_phonepe_in):,.0f}", delta=f"Cash ₹{total_cash_in:,.0f} | UPI ₹{total_phonepe_in:,.0f}")
    s4.metric("Cash Expenditure", f"₹{total_cash_out:,.0f}")

    # Staff-wise summary for the day (both staff members)
    if not day_cnt.empty or not day_exp.empty:
        st.markdown("#### Staff-Wise Day Summary (Both Staff)")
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
                "Dr Cash (₹)": stf_dr_c,
                "Dr PhonePe (₹)": stf_dr_p,
                "Med Cash (₹)": stf_med_c,
                "Med PhonePe (₹)": stf_med_p,
                "Cash Exp (₹)": stf_exp,
                "Net Cash In Hand (₹)": stf_net_cash,
            })
        if staff_summary_rows:
            st.dataframe(pd.DataFrame(staff_summary_rows), use_container_width=True, hide_index=True)

    st.divider()
    col_l, col_r = st.columns(2)
    with col_l:
        opening_cash = amount_input("Opening Counter Cash (₹)", key="ho_open", default_val=suggested_open, on_enter_callback=_submit_ho)
        expected_cash = opening_cash + total_cash_in - total_cash_out
        st.info(f"**Expected Cash in Counter:** ₹{expected_cash:,.2f}")
        actual_cash = amount_input("Actual Cash Counted (₹)", key="ho_actual", default_val=max(0.0, expected_cash), on_enter_callback=_submit_ho)

    with col_r:
        handover_amt = amount_input("Cash Handover to Owner (₹)", key="ho_amt", default_val=max(0.0, actual_cash), on_enter_callback=_submit_ho)
        retained_cash = actual_cash - handover_amt
        st.success(f"**Retained in Counter (Next Day):** ₹{retained_cash:,.2f}")
        ho_notes = st.text_input("Notes", placeholder="End of day handover", key=_widget_key("ho_notes"), on_change=_submit_ho)

    cash_diff = actual_cash - expected_cash
    if cash_diff < 0:
        st.error(f"Cash Shortage: ₹{cash_diff:,.2f}")
    elif cash_diff > 0:
        st.warning(f"Cash Excess: +₹{cash_diff:,.2f}")
    else:
        st.success("Cash Tally Matched Perfectly.")

    next_ho_id = generate_sequential_entry_id("HO", df_handover, "entry_id", ho_date)
    save_ho_clicked = st.button("Save Owner Handover", type="primary", use_container_width=True, key="btn_save_ho") or st.session_state.pop("_trigger_save_ho", False)

    if save_ho_clicked:
        res = call_backend({
            "action": "add_handover",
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
        })
        if res.get("status") == "success":
            st.toast("Owner Handover saved.")
            st.rerun()
        else:
            st.error(res.get("message"))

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
                <span style="font-size:12px; font-weight:700; color:#99f6e4;">WhatsApp Report Card (Copy &amp; Send to Owner)</span>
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
            <pre style="margin:0; white-space:pre-wrap; font-size:13.5px; line-height:1.45; color:#f4f4f5;">{_escaped_pre}</pre>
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
            const wrap = document.getElementById("waCardWrap");
            if (wrap && window.frameElement) {{
                window.frameElement.style.height = (wrap.scrollHeight + 16) + "px";
            }}
        }}
        window.addEventListener("load", resizeWaFrame);
        setTimeout(resizeWaFrame, 80);
        </script>
        """,
        height=410,
    )

    if not df_handover.empty:
        st.markdown("#### Owner Handover History")
        def _recalc_ho(orig, upd):
            act = float(upd.get("actual_cash", 0.0))
            ho_a = float(upd.get("handover_to_owner", 0.0))
            return {**upd, "retained_in_counter": act - ho_a}

        render_editable_entries_table(
            tab_key="ho",
            sheet_name="Owner_Handovers",
            raw_df=df_handover,
            id_col="entry_id",
            prefix="HO",
            add_action="add_handover",
            display_cols_override=["entry_id", "date", "staff_name", "opening_cash", "total_cash_in", "total_cash_out", "actual_cash", "handover_to_owner", "retained_in_counter"],
            editable_fields=[
                {"name": "date", "label": "Date", "type": "date"},
                {"name": "staff_name", "label": "Staff", "type": "select", "options": STAFF_NAMES},
                {"name": "actual_cash", "label": "Actual Cash (₹)", "type": "float"},
                {"name": "handover_to_owner", "label": "Handover (₹)", "type": "float"},
                {"name": "notes", "label": "Notes", "type": "text"},
            ],
            recalc_fn=_recalc_ho,
        )

# =============================================================================
# TAB 4: 4. Reports & Audit (Owner Restricted)
# =============================================================================
elif selected_tab == "4. Reports & Audit":
    if not st.session_state.get("owner_unlocked", False):
        st.warning("Monthly Report & Audit Log are restricted to Owner. Enter Owner PIN:")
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
            bump_cache_epoch()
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
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Dr Fees Total", f"₹{(tot_dr_c + tot_dr_p):,.0f}", delta=f"Cash ₹{tot_dr_c:,.0f} | UPI ₹{tot_dr_p:,.0f}")
    m2.metric("Medicine OP Total", f"₹{(tot_op_c + tot_op_p):,.0f}", delta=f"Cash ₹{tot_op_c:,.0f} | UPI ₹{tot_op_p:,.0f}")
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
    st.dataframe(breakdown_df, use_container_width=True, hide_index=True)

    chart_df = pd.DataFrame({
        "Section": ["Dr Fees", "Medicine OP Sale", "Cash Expenditure"],
        "Cash": [tot_dr_c, tot_op_c, tot_exp_c],
        "PhonePe": [tot_dr_p, tot_op_p, 0.0],
    })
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

    st.divider()
    st.subheader("Audit Log")
    if df_audit is not None and not df_audit.empty:
        aud_disp = df_audit.copy()
        if sel_month != "All Time" and "timestamp" in aud_disp.columns:
            aud_m = aud_disp[aud_disp["timestamp"].astype(str).str.startswith(sel_month)]
            if not aud_m.empty:
                aud_disp = aud_m
        aud_disp = aud_disp.iloc[::-1].reset_index(drop=True)
        st.dataframe(aud_disp, use_container_width=True, hide_index=True)
    else:
        st.info("No audit logs recorded yet.")
