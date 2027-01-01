# ============================================================
# IFK TUMBA - SKYTTELIGA 26/27
# Streamlit-version för GitHub / Streamlit Community Cloud
# ============================================================

import base64
import json
import os
import uuid
from collections import defaultdict

import requests
import streamlit as st

# ------------------------------------------------------------
# 1. KONFIGURATION
# ------------------------------------------------------------

from pathlib import Path
import streamlit as st

st.set_page_config(
    page_title="IFK Tumba - Skytteliga 26/27",
    page_icon="🏆",
    layout="wide",
    initial_sidebar_state="collapsed",
)

APP_DIR = Path(__file__).resolve().parent

try:
    ADMIN_LOSENORD = st.secrets["ADMIN_PASSWORD"]
    GITHUB_TOKEN = st.secrets["GITHUB_TOKEN"]
    GITHUB_REPO = st.secrets["GITHUB_REPO"]
    GITHUB_BRANCH = st.secrets.get("GITHUB_BRANCH", "main")
    GITHUB_DATA_PATH = st.secrets.get("GITHUB_DATA_PATH", "skytteliga_data.json")
    STARTSKARM_BILD = st.secrets.get("STARTSKARM_BILD", "startskarm.jpg")
except Exception:
    ADMIN_LOSENORD = ""
    GITHUB_TOKEN = ""
    GITHUB_REPO = ""
    GITHUB_BRANCH = "main"
    GITHUB_DATA_PATH = "skytteliga_data.json"
    STARTSKARM_BILD = "startskarm.jpg"

GITHUB_API = "https://api.github.com"

# Mobil- och surfplatteanpassning (iPhone, iPad, Chromebook)
st.markdown(
    """
    <style>
        .block-container {
            max-width: 960px;
            padding-top: 1.2rem;
            padding-bottom: 3rem;
        }
        .tumba-hero {
            background: linear-gradient(135deg, #0f2942 0%, #1d4ed8 100%);
            color: #ffffff;
            padding: 1.25rem 1.4rem;
            border-radius: 16px;
            margin-bottom: 1rem;
            border: 1px solid rgba(255,255,255,0.15);
        }
        .tumba-hero h1 {
            margin: 0;
            font-size: 1.65rem;
            line-height: 1.2;
        }
        .tumba-hero p {
            margin: 0.35rem 0 0 0;
            opacity: 0.9;
            font-size: 0.95rem;
        }
        .stButton > button, .stFormSubmitButton > button {
            min-height: 44px;
            border-radius: 10px;
        }
        div[data-testid="stDataFrame"] {
            border-radius: 12px;
            overflow: hidden;
        }
    </style>
    """,
    unsafe_allow_html=True,
)


def visa_startskarm():
    filnamn = STARTSKARM_BILD or "startskarm.jpeg"
    bild_sokvag = APP_DIR / filnamn
    if bild_sokvag.exists():
        st.image(str(bild_sokvag), use_container_width=True)
    else:
        st.markdown(
            f"""
            <div class="tumba-hero">
                <h1>🏆 IFK Tumba P13 – Skytteliga 26/27</h1>
                <p>Lägg en bild som {filnamn} i repot (eller ange STARTSKARM_BILD i Secrets) för att byta startskärm.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )


def github_headers():
    if not GITHUB_TOKEN or not GITHUB_REPO:
        raise RuntimeError(
            "GitHub är inte konfigurerat. Lägg till GITHUB_TOKEN och "
            "GITHUB_REPO i Streamlit Cloud -> App settings -> Secrets."
        )
    return {
        "Authorization": f"Bearer {GITHUB_TOKEN}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }


def github_data_url():
    return f"{GITHUB_API}/repos/{GITHUB_REPO}/contents/{GITHUB_DATA_PATH}"
# ------------------------------------------------------------
# 2. SPELARE & MATCHER
# ------------------------------------------------------------

SPELARE = [
    "Anas", "Arvid", "Charlie", "Ebrahim", "George", "Ivar",
    "Jimmy", "Leo", "Linus", "Luca", "Mattias",
    "Michael", "Noel", "Olle", "Sebastian",
    "Jayden", "Timur", "Victor", "Widar", "Okänd"
]

MATCHER_SERIE = [
    "IFK Tumba HK 1 - Spånga HK",
    "Hammarby IF HF 1 - IFK Tumba HK 1",
    "IFK Tumba HK 1 - Gustavsbergs IF HK",
    "Skuru IK 1 - IFK Tumba HK 1",
    "IFK Tumba HK 1 - Täby HBK 1",
    "Huddinge HK - IFK Tumba HK 1",
    "IFK Tumba HK 1 - Sannadals SK",
    "Tyresö Handboll 1 - IFK Tumba HK 1",
    "Spånga HK - IFK Tumba HK 1",
    "IFK Tumba HK 1 - Hammarby IF HF 1",
    "Gustavsbergs IF HK - IFK Tumba HK 1",
    "IFK Tumba HK 1 - Skuru IK 1",
    "Täby HBK 1 - IFK Tumba HK 1",
    "IFK Tumba HK 1 - Huddinge HK",
    "Sannadals SK - IFK Tumba HK 1",
    "IFK Tumba HK 1 - Tyresö Handboll 1",
    "IFK Tumba HK 2 - Tyresö Handboll 2",
    "Skogås HK - IFK Tumba HK 2",
    "IFK Tumba HK 2 - Lidingö SK 2",
    "Skuru IK 2 - IFK Tumba HK 2",
    "IFK Tumba HK 2 - IK Bolton",
    "Huddinge HK 2 - IFK Tumba HK 2",
    "Årsta AIK HF 1 - IFK Tumba HK 2",
    "Tyresö Handboll 2 - IFK Tumba HK 2",
    "IFK Tumba HK 2 - Skogås HK",
    "Lidingö SK 2 - IFK Tumba HK 2",
    "IFK Tumba HK 2 - Skuru IK 2",
    "IK Bolton - IFK Tumba HK 2",
    "IFK Tumba HK 2 - Huddinge HK 2",
    "IFK Tumba HK 2 - Årsta AIK HF 1",
]

MATCHER_OB = [
    "IFK Tumba HK - Tyresö Handboll",
    "Skogås HK - IFK Tumba HK",
    "Huddinge HK - IFK Tumba HK",
    "Tyresö Handboll - IFK Tumba HK",
    "Årsta AIK HF - IFK Tumba HK",
    "IFK Tumba HK - Skå IK Grön",
]

MATCHER_HELLTON = [
    "IFK Tumba HK - Mölndals HF",
    "Kvibergs HK - IFK Tumba HK",
    "Skåre HK - IFK Tumba HK",
    "IFK Tumba HK - Täby HBK 1",
]

MATCHER_LUNDASPELEN = [
    "Staffanstorp HK - IFK Tumba HK",
    "IFK Tumba HK - Furesø Håndbold 2",
    "IFK Tumba HK - HSG Rodgau nieder roden",
    "IFK Tumba HK - Lugi HF 1",
    "DJK Waldbüttelbrunn - IFK Tumba HK",
    "IFK Tumba HK - HK Malmö",
    "IFK Tumba HK - Hvidovre IF 2",

]
MATCHER = MATCHER_SERIE + MATCHER_OB + MATCHER_HELLTON + MATCHER_LUNDASPELEN

MATCHTYPER = [
    "Serie",
    "ÖB",
    "Lundaspelen",
    "Hellton",
]


# ------------------------------------------------------------
# 3. DATA & NORMALISERING
# ------------------------------------------------------------

def normalisera_poster(raw_data):
    """Stödjer både nya matchposter (med trupp + mål) och äldre platta poster."""
    if not isinstance(raw_data, list):
        return []

    # Gruppera äldre platta poster per (match, matchtyp) om de saknar 'id'
    legacy_grupper = defaultdict(lambda: {"trupp": set(), "mal": defaultdict(int)})
    normaliserade = []

    for item in raw_data:
        if not isinstance(item, dict):
            continue

        if "mal_per_spelare" in item and isinstance(item["mal_per_spelare"], dict):
            trupp = [s for s in item.get("trupp", item["mal_per_spelare"].keys()) if s in SPELARE]
            mal_map = {
                s: int(item["mal_per_spelare"].get(s, 0))
                for s in trupp
            }
            normaliserade.append(
                {
                    "id": item.get("id") or str(uuid.uuid4()),
                    "match": item.get("match", ""),
                    "matchtyp": item.get("matchtyp", "Seriespel"),
                    "trupp": trupp,
                    "mal_per_spelare": mal_map,
                }
            )
        else:
            spelare = item.get("spelare")
            match = item.get("match", "")
            matchtyp = item.get("matchtyp", "Seriespel")
            mal = int(item.get("mal", 0) or 0)
            if spelare:
                grp = legacy_grupper[(match, matchtyp)]
                grp["trupp"].add(spelare)
                grp["mal"][spelare] += mal

    for (match, matchtyp), grp in legacy_grupper.items():
        trupp = sorted(grp["trupp"])
        normaliserade.append(
            {
                "id": str(uuid.uuid4()),
                "match": match,
                "matchtyp": matchtyp,
                "trupp": trupp,
                "mal_per_spelare": {s: grp["mal"].get(s, 0) for s in trupp},
            }
        )

    return normaliserade


def ladda_data():
    response = requests.get(
        github_data_url(),
        headers=github_headers(),
        params={"ref": GITHUB_BRANCH},
        timeout=20,
    )

    if response.status_code == 404:
        return []
    if not response.ok:
        raise RuntimeError(
            f"Kunde inte läsa registreringarna från GitHub "
            f"(HTTP {response.status_code}): {response.text[:300]}"
        )

    try:
        innehall = base64.b64decode(response.json()["content"]).decode("utf-8")
        data = json.loads(innehall)
    except (KeyError, ValueError, TypeError) as exc:
        raise RuntimeError(
            "Filen med registreringar på GitHub kunde inte läsas som JSON."
        ) from exc

    return normalisera_poster(data)


def spara_data(data):
    url = github_data_url()
    headers = github_headers()

    current = requests.get(
        url, headers=headers, params={"ref": GITHUB_BRANCH}, timeout=20
    )
    if current.status_code not in (200, 404):
        raise RuntimeError(
            f"Kunde inte kontrollera datafilen på GitHub "
            f"(HTTP {current.status_code}): {current.text[:300]}"
        )

    payload = {
        "message": "Uppdatera skytteligans registreringar",
        "content": base64.b64encode(
            json.dumps(data, ensure_ascii=False, indent=2).encode("utf-8")
        ).decode("ascii"),
        "branch": GITHUB_BRANCH,
    }
    if current.status_code == 200:
        payload["sha"] = current.json()["sha"]

    response = requests.put(url, headers=headers, json=payload, timeout=20)
    if not response.ok:
        raise RuntimeError(
            f"Kunde inte spara registreringarna på GitHub "
            f"(HTTP {response.status_code}): {response.text[:300]}"
        )


def hamta_registreringar(force_reload=False):
    if force_reload or "registreringar" not in st.session_state:
        st.session_state.registreringar = ladda_data()
    return st.session_state.registreringar


try:
    registreringar = hamta_registreringar()
except Exception as exc:
    st.error(f"Kunde inte läsa sparade registreringar: {exc}")
    st.stop()


# ------------------------------------------------------------
# 4. STATISTIKBERÄKNING
# ------------------------------------------------------------

def bygg_tabellrader(poster):
    """Bygger sorterade rader med Plats, Spelare, Mål, Mål i % och Snitt/match."""
    mal_per_spelare = defaultdict(int)
    matcher_per_spelare = defaultdict(int)

    for post in poster:
        trupp = post.get("trupp") or list(post.get("mal_per_spelare", {}).keys())
        mal_map = post.get("mal_per_spelare", {})
        for spelare in trupp:
            matcher_per_spelare[spelare] += 1
            mal_per_spelare[spelare] += int(mal_map.get(spelare, 0))

    # Inkludera alla kända spelare så ingen saknas även vid 0 mål
    alla_spelare = list(dict.fromkeys(SPELARE + list(mal_per_spelare.keys())))
    totala_mal = sum(mal_per_spelare.values())

    sorterade = sorted(
        alla_spelare,
        key=lambda s: (-mal_per_spelare[s], -matcher_per_spelare[s], s),
    )

    rader = []
    for placering, spelare in enumerate(sorterade, start=1):
        mal = mal_per_spelare[spelare]
        matcher = matcher_per_spelare[spelare]
        andel_pct = (mal / totala_mal * 100) if totala_mal > 0 else 0.0
        snitt = (mal / matcher) if matcher > 0 else 0.0

        rader.append(
            {
                "Plats": placering,
                "Spelare": spelare,
                "Mål": mal,
                "Mål i %": round(andel_pct, 1),
                "Snitt/match": round(snitt, 1),
            }
        )

    return rader, totala_mal


def visa_topp_tabell(nyckel, poster, rubrik=None):
    if rubrik:
        st.subheader(rubrik)

    rader, totala_mal = bygg_tabellrader(poster)
    visa_alla_key = f"visa_alla_{nyckel}"
    visa_alla = st.session_state.get(visa_alla_key, False)

    visade_rader = rader if visa_alla else rader[:5]

    st.dataframe(
        visade_rader,
        column_config={
            "Plats": st.column_config.NumberColumn(width="small"),
            "Spelare": st.column_config.TextColumn(width="medium"),
            "Mål": st.column_config.NumberColumn(width="small"),
            "Mål i %": st.column_config.NumberColumn(format="%.1f%%", width="small"),
            "Snitt/match": st.column_config.NumberColumn(format="%.1f", width="small"),
        },
        hide_index=True,
        use_container_width=True,
    )

    if len(rader) > 5:
        knapptext = "Dölj (visa topp 5)" if visa_alla else f"Visa alla ({len(rader)} spelare)"
        if st.button(knapptext, key=f"btn_{nyckel}"):
            st.session_state[visa_alla_key] = not visa_alla
            st.rerun()

    return totala_mal


# ------------------------------------------------------------
# 5. STARTSKÄRM
# ------------------------------------------------------------

def visa_startskarm():
    if "dolj_startskarm" not in st.session_state:
        st.session_state.dolj_startskarm = False

    if st.session_state.dolj_startskarm:
        if st.button("🖼️ Visa startbild", key="visa_startbild_btn"):
            st.session_state.dolj_startskarm = False
            st.rerun()
        return

    if STARTSKARM_BILD and os.path.exists(STARTSKARM_BILD):
        st.image(STARTSKARM_BILD, use_container_width=True)
    else:
        st.markdown(
            """
            <div class="tumba-hero">
                <h1>🏆 IFK Tumba P13 – Skytteliga 26/27</h1>
                <p>Lägg en bild som <code>startskarm.jpeg</code> i repot (eller ange <code>STARTSKARM_BILD</code> i Secrets) för att byta startskärm.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    if st.button("Dölj startbild", key="dolj_startbild_btn"):
        st.session_state.dolj_startskarm = True
        st.rerun()


# ------------------------------------------------------------
# 6. LÖSENORD & ADMINISTRATION
# ------------------------------------------------------------

def kontrollera_losenord():
    if st.session_state.get("admin_inloggad", False):
        return True

    st.subheader("🔐 Administration")
    losenord = st.text_input("Lösenord", type="password", key="admin_losenord")

    if st.button("Logga in", type="primary"):
        if ADMIN_LOSENORD and losenord == ADMIN_LOSENORD:
            st.session_state.admin_inloggad = True
            st.rerun()
        else:
            st.error("Fel lösenord.")
    return False


def match_formular(prefix, befintlig=None):
    """Formulär för att lägga till eller redigera en match med trupp och mål."""
    default_match = befintlig["match"] if befintlig else MATCHER[0]
    default_typ = befintlig["matchtyp"] if befintlig else MATCHTYPER[0]
    default_trupp = (
        set(befintlig.get("trupp", []))
        if befintlig
        else set(SPELARE)
    )
    default_mal = befintlig.get("mal_per_spelare", {}) if befintlig else {}

    match_index = MATCHER.index(default_match) if default_match in MATCHER else 0
    typ_index = MATCHTYPER.index(default_typ) if default_typ in MATCHTYPER else 0

    col1, col2 = st.columns(2)
    with col1:
        match = st.selectbox("Match", MATCHER, index=match_index, key=f"{prefix}_match")
    with col2:
        matchtyp = st.selectbox("Matchtyp", MATCHTYPER, index=typ_index, key=f"{prefix}_typ")

    markera_alla = st.checkbox(
        "Markera alla aktiva spelare (bocka ur de som inte var med)",
        value=len(default_trupp) == len(SPELARE),
        key=f"{prefix}_markera_alla",
    )

    st.caption("Kryssa i spelarna som var med i matchen och fyll i mål (även 0 räknas i snittet):")

    vald_trupp = []
    mal_per_spelare = {}

    for spelare in SPELARE:
        c_check, c_mal = st.columns([3, 1])
        with c_check:
            init_val = True if markera_alla and not befintlig else (spelare in default_trupp)
            ar_med = st.checkbox(spelare, value=init_val, key=f"{prefix}_chk_{spelare}")
        with c_mal:
            init_mal = int(default_mal.get(spelare, 0))
            mal = st.number_input(
                "Mål",
                min_value=0,
                max_value=30,
                value=init_mal,
                step=1,
                key=f"{prefix}_mal_{spelare}",
                label_visibility="collapsed",
                disabled=not ar_med,
            )
        if ar_med:
            vald_trupp.append(spelare)
            mal_per_spelare[spelare] = int(mal)

    return match, matchtyp, vald_trupp, mal_per_spelare


def registreringsflik():
    if not kontrollera_losenord():
        return

    top_l, top_r = st.columns([1, 1])
    with top_l:
        st.success("Inloggad som administratör.")
    with top_r:
        if st.button("Logga ut"):
            st.session_state.admin_inloggad = False
            st.rerun()

    flik_ny, flik_redigera = st.tabs(["➕ Ny match", "✏️ Redigera / Ta bort"])

    with flik_ny:
        match, matchtyp, vald_trupp, mal_per_spelare = match_formular("ny")

        if st.button("💾 Spara ny match", type="primary", key="spara_ny_match"):
            ny_post = {
                "id": str(uuid.uuid4()),
                "match": match,
                "matchtyp": matchtyp,
                "trupp": vald_trupp,
                "mal_per_spelare": mal_per_spelare,
            }
            registreringar.append(ny_post)
            try:
                spara_data(registreringar)
            except Exception as exc:
                registreringar.pop()
                st.error(f"Kunde inte spara till GitHub: {exc}")
            else:
                st.success(f"Match sparad: {match} ({matchtyp}, {len(vald_trupp)} spelare).")
                st.rerun()

    with flik_redigera:
        if not registreringar:
            st.info("Inga sparade matcher ännu.")
            return

        alternativ = {
            f"{i + 1}. {p['match']} [{p['matchtyp']}] – {sum(p.get('mal_per_spelare', {}).values())} mål": i
            for i, p in enumerate(registreringar)
        }
        vald_etikett = st.selectbox("Välj match att redigera eller ta bort", list(alternativ.keys()))
        idx = alternativ[vald_etikett]
        post = registreringar[idx]

        match, matchtyp, vald_trupp, mal_per_spelare = match_formular(
            f"edit_{post['id']}", befintlig=post
        )

        col_save, col_del = st.columns(2)
        with col_save:
            if st.button("💾 Spara ändringar", type="primary", key=f"save_{post['id']}"):
                gammal = registreringar[idx]
                registreringar[idx] = {
                    "id": gammal["id"],
                    "match": match,
                    "matchtyp": matchtyp,
                    "trupp": vald_trupp,
                    "mal_per_spelare": mal_per_spelare,
                }
                try:
                    spara_data(registreringar)
                except Exception as exc:
                    registreringar[idx] = gammal
                    st.error(f"Kunde inte spara ändringen: {exc}")
                else:
                    st.success("Ändringarna sparades på GitHub.")
                    st.rerun()

        with col_del:
            if st.button("🗑️ Ta bort match", type="secondary", key=f"del_{post['id']}"):
                borttagen = registreringar.pop(idx)
                try:
                    spara_data(registreringar)
                except Exception as exc:
                    registreringar.insert(idx, borttagen)
                    st.error(f"Kunde inte ta bort matchen: {exc}")
                else:
                    st.warning("Matchen togs bort och ändringen sparades på GitHub.")
                    st.rerun()


# ------------------------------------------------------------
# 7. HUVUDAPP
# ------------------------------------------------------------

visa_startskarm()

col_h, col_ref = st.columns([4, 1])
with col_h:
    st.title("IFK Tumba P13 – Skytteliga 26/27")
with col_ref:
    if st.button("🔄 Uppdatera", key="refresh_data_btn"):
        try:
            registreringar = hamta_registreringar(force_reload=True)
            st.rerun()
        except Exception as exc:
            st.error(f"Kunde inte uppdatera: {exc}")

flik_statistik, flik_registrering = st.tabs(["📊 Skytteliga", "🔐 Registrera / Redigera"])

with flik_statistik:
    _, totala_mal = bygg_tabellrader(registreringar)
    st.metric("Totalt registrerade mål", totala_mal)

    visa_topp_tabell("totalt", registreringar, "🥇 Totalt")

    for matchtyp in MATCHTYPER:
        filtrerade = [p for p in registreringar if p.get("matchtyp") == matchtyp]
        visa_topp_tabell(f"typ_{matchtyp}", filtrerade, f"📊 {matchtyp}")

with flik_registrering:
    registreringsflik()
