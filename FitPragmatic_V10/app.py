
import json
import re
import unicodedata
import hashlib
import uuid
from datetime import timedelta
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path
from io import BytesIO
import base64

import pandas as pd
import streamlit as st
from PIL import Image, ImageOps


# ============================================================
# CONFIGURACIÓN
# ============================================================

st.set_page_config(
    page_title="FitPragmatic",
    page_icon="🥗",
    layout="wide",
    initial_sidebar_state="expanded",
)

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)


# ============================================================
# ESTILO
# ============================================================

st.markdown(
    """
    <style>
        .block-container {
            max-width: 1180px;
            padding-top: 1.4rem;
            padding-bottom: 4rem;
        }

        [data-testid="stSidebar"] {
            min-width: 305px;
            max-width: 335px;
        }

        .fp-title {
            font-size: 2.25rem;
            font-weight: 850;
            letter-spacing: -0.03em;
            margin: 0;
        }

        .fp-subtitle {
            opacity: .68;
            margin-top: .15rem;
            margin-bottom: 1.25rem;
        }

        .fp-card {
            border: 1px solid rgba(128,128,128,.22);
            border-radius: 16px;
            padding: 1rem 1.1rem;
            margin: .55rem 0 1rem 0;
        }

        .fp-card strong {
            font-size: 1.02rem;
        }

        .fp-chip {
            display: inline-block;
            border: 1px solid rgba(128,128,128,.28);
            border-radius: 999px;
            padding: .18rem .58rem;
            margin: .12rem .12rem .12rem 0;
            font-size: .82rem;
        }

        .fp-muted {
            opacity: .68;
            font-size: .9rem;
        }

        .fp-score {
            font-weight: 800;
            font-size: 1.05rem;
        }

        div[data-testid="stMetric"] {
            border: 1px solid rgba(128,128,128,.16);
            padding: .7rem .8rem;
            border-radius: 14px;
        }
    </style>
    """,
    unsafe_allow_html=True,
)



st.markdown(
    """
    <style>
        :root {
            --fp-primary: #10B981;
            --fp-secondary: #F59E0B;
            --fp-accent: #F97316;
            --fp-deep: #111827;
        }

        @keyframes fpGradient {
            0% { background-position: 0% 50%; }
            50% { background-position: 100% 50%; }
            100% { background-position: 0% 50%; }
        }

        @keyframes fpRise {
            from { transform: translateY(7px); opacity: 0; }
            to { transform: translateY(0); opacity: 1; }
        }

        .fp-hero {
            border-radius: 22px;
            padding: 1.25rem 1.35rem;
            margin: .35rem 0 1.2rem 0;
            color: white;
            background: linear-gradient(120deg, var(--fp-deep), var(--fp-primary), var(--fp-accent));
            background-size: 220% 220%;
            animation: fpGradient 10s ease infinite, fpRise .4s ease-out;
            box-shadow: 0 14px 40px rgba(0,0,0,.12);
        }

        .fp-quote {
            border-radius: 20px;
            padding: 1.25rem 1.3rem;
            border: 1px solid rgba(245,158,11,.35);
            background: linear-gradient(145deg, rgba(245,158,11,.13), rgba(16,185,129,.08));
            animation: fpRise .35s ease-out;
        }

        .fp-quote-author {
            font-weight: 800;
            color: var(--fp-secondary);
        }

        .fp-badge {
            display: inline-block;
            padding: .28rem .65rem;
            margin: .12rem .18rem .12rem 0;
            border-radius: 999px;
            background: rgba(245,158,11,.14);
            border: 1px solid rgba(245,158,11,.28);
            font-size: .82rem;
            font-weight: 700;
        }

        .fp-xp {
            font-weight: 900;
            color: var(--fp-secondary);
        }

        .fp-yellow {
            border: 1px solid rgba(245,158,11,.55);
            border-left: 7px solid #F59E0B;
            border-radius: 16px;
            padding: 1rem 1.1rem;
            background: rgba(245,158,11,.10);
        }

        .fp-safe {
            border: 1px solid rgba(16,185,129,.35);
            border-left: 6px solid #10B981;
            border-radius: 16px;
            padding: .9rem 1rem;
            background: rgba(16,185,129,.08);
        }
    </style>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# ESTADO DE SESIÓN
# ============================================================


st.markdown(
    """
    <style>
        html, body, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {
            background:
                radial-gradient(circle at top left, rgba(16,185,129,.18), transparent 30%),
                radial-gradient(circle at top right, rgba(249,115,22,.16), transparent 28%),
                linear-gradient(180deg, #F4FBF8 0%, #FFF8EF 48%, #F7FAFC 100%);
        }

        [data-testid="stSidebar"] {
            background: linear-gradient(180deg, rgba(255,255,255,.93), rgba(248,250,252,.94));
            backdrop-filter: blur(10px);
        }

        div[data-testid="stMetric"] {
            border: 1px solid rgba(128,128,128,.10);
            padding: .8rem .85rem;
            border-radius: 16px;
            background: rgba(255,255,255,.76);
            backdrop-filter: blur(6px);
            box-shadow: 0 8px 24px rgba(15,23,42,.04);
        }

        .fp-card {
            border: 1px solid rgba(128,128,128,.18);
            border-radius: 18px;
            padding: 1rem 1.1rem;
            margin: .55rem 0 1rem 0;
            background: rgba(255,255,255,.82);
            backdrop-filter: blur(8px);
            box-shadow: 0 10px 28px rgba(15,23,42,.05);
        }

        .fp-card strong {
            font-size: 1.02rem;
        }

        .fp-muted {
            opacity: .68;
            font-size: .9rem;
        }

        @keyframes fpFloat {
            0% { transform: translateY(0px); }
            50% { transform: translateY(-5px); }
            100% { transform: translateY(0px); }
        }

        .fp-calendar-wrap {
            animation: fpRise .45s ease-out;
            display: flex;
            justify-content: center;
            margin: .55rem 0 1.1rem 0;
        }

        .fp-calendar {
            width: min(100%, 520px);
            border-radius: 24px;
            overflow: hidden;
            background: #fffef9;
            box-shadow: 0 16px 38px rgba(15,23,42,.16);
            border: 1px solid rgba(15,23,42,.08);
            animation: fpFloat 5s ease-in-out infinite;
        }

        .fp-calendar-top {
            background: linear-gradient(90deg, var(--fp-secondary), var(--fp-accent));
            color: #fff;
            text-align: center;
            padding: .9rem 1rem .75rem 1rem;
            position: relative;
        }

        .fp-calendar-rings {
            position: absolute;
            inset: 10px 0 auto 0;
            display: flex;
            justify-content: center;
            gap: 46px;
        }

        .fp-ring {
            width: 12px;
            height: 12px;
            background: rgba(17,24,39,.55);
            border-radius: 50%;
            box-shadow: 0 16px 0 rgba(17,24,39,.35);
        }

        .fp-calendar-month {
            margin-top: 16px;
            font-size: 2rem;
            font-weight: 900;
            letter-spacing: .08em;
        }

        .fp-calendar-meta {
            margin-top: .2rem;
            font-size: .9rem;
            font-weight: 600;
            opacity: .92;
        }

        .fp-calendar-body {
            padding: 1rem 1.3rem 1.35rem 1.3rem;
            text-align: center;
            background:
                linear-gradient(180deg, rgba(255,255,255,.85), rgba(255,249,235,.88));
        }

        .fp-calendar-day {
            font-size: 6rem;
            line-height: 1;
            font-weight: 900;
            color: #374151;
            margin: .4rem 0 .75rem 0;
            letter-spacing: -.06em;
        }

        .fp-calendar-title {
            font-size: .82rem;
            font-weight: 900;
            letter-spacing: .16em;
            color: var(--fp-primary);
            margin-bottom: .65rem;
        }

        .fp-calendar-quote {
            font-size: 1.12rem;
            line-height: 1.6;
            color: #374151;
            margin: 0 auto;
            max-width: 90%;
        }

        .fp-calendar-author {
            margin-top: .95rem;
            font-weight: 900;
            font-size: 1.05rem;
            color: var(--fp-deep);
        }

        .fp-calendar-foot {
            margin-top: .45rem;
            font-size: .82rem;
            color: #6B7280;
        }

        .fp-calendar-mood {
            display: inline-block;
            margin-top: .9rem;
            padding: .26rem .72rem;
            border-radius: 999px;
            background: rgba(16,185,129,.10);
            border: 1px solid rgba(16,185,129,.18);
            font-weight: 700;
            color: #0F766E;
        }
    </style>
    """,
    unsafe_allow_html=True,
)



st.markdown(
    """
    <style>
        .fp-section-hero {
            border-radius: 22px;
            padding: 1.2rem 1.3rem;
            margin: .35rem 0 1rem 0;
            background:
                linear-gradient(135deg, rgba(17,24,39,.96), rgba(16,185,129,.88));
            color: white;
            box-shadow: 0 16px 36px rgba(15,23,42,.13);
        }

        .fp-section-hero h2 {
            margin: 0;
            color: white;
        }

        .fp-section-hero p {
            margin: .35rem 0 0 0;
            opacity: .86;
        }

        .fp-term {
            border-radius: 18px;
            padding: 1rem 1.05rem;
            background: rgba(255,255,255,.80);
            border: 1px solid rgba(15,23,42,.08);
            margin-bottom: .7rem;
        }

        .fp-term-cat {
            font-size: .76rem;
            font-weight: 900;
            letter-spacing: .08em;
            text-transform: uppercase;
            color: var(--fp-primary);
        }

        .fp-source {
            font-size: .77rem;
            opacity: .62;
        }

        .fp-manifesto {
            border-radius: 26px;
            padding: 1.45rem;
            color: white;
            background:
                radial-gradient(circle at 15% 20%, rgba(245,158,11,.32), transparent 26%),
                radial-gradient(circle at 90% 80%, rgba(249,115,22,.25), transparent 24%),
                linear-gradient(135deg, #111827, #1F2937 55%, #064E3B);
            box-shadow: 0 18px 46px rgba(15,23,42,.18);
        }

        .fp-manifesto-title {
            font-size: 2rem;
            font-weight: 900;
            letter-spacing: -.02em;
        }

        .fp-forum-topic {
            border-left: 5px solid var(--fp-secondary);
            border-radius: 14px;
            padding: .9rem 1rem;
            background: rgba(255,255,255,.78);
            margin: .45rem 0;
        }
    </style>
    """,
    unsafe_allow_html=True,
)



st.markdown(
    """
    <style>
        :root {
            --stoic-ink: #18211B;
            --stoic-olive: #5F6F52;
            --stoic-gold: #C4A15A;
            --stoic-bronze: #9A6B3F;
            --stoic-marble: #F3F0E8;
            --stoic-paper: #FBF9F3;
        }

        html, body, [data-testid="stAppViewContainer"] {
            background:
                radial-gradient(circle at 12% 8%, rgba(196,161,90,.13), transparent 28%),
                radial-gradient(circle at 88% 22%, rgba(95,111,82,.12), transparent 24%),
                linear-gradient(180deg, #F8F6F0 0%, #EFF4EE 55%, #F8F6F0 100%);
        }

        .block-container {
            max-width: 1240px !important;
            padding-top: 1rem !important;
        }

        [data-testid="stSidebar"] {
            background:
                linear-gradient(180deg, rgba(24,33,27,.98), rgba(32,43,36,.96)) !important;
            color: #F7F1E3;
            border-right: 1px solid rgba(196,161,90,.28);
        }

        [data-testid="stSidebar"] * {
            color: #F7F1E3;
        }

        [data-testid="stSidebar"] input,
        [data-testid="stSidebar"] [data-baseweb="select"] * {
            color: initial;
        }

        [data-testid="stSidebar"] hr {
            border-color: rgba(196,161,90,.20);
        }

        .fp-brand {
            padding: .55rem .2rem 1rem .2rem;
            text-align: center;
        }

        .fp-brand-mark {
            font-family: Georgia, 'Times New Roman', serif;
            font-size: 2rem;
            font-weight: 900;
            letter-spacing: .05em;
            color: #E4C47A;
        }

        .fp-brand-sub {
            font-size: .78rem;
            letter-spacing: .11em;
            text-transform: uppercase;
            opacity: .70;
            margin-top: .2rem;
        }

        .fp-profile-card {
            border: 1px solid rgba(196,161,90,.28);
            border-radius: 18px;
            padding: .8rem;
            background: rgba(255,255,255,.055);
            margin: .25rem 0 .8rem 0;
            text-align: center;
        }

        .fp-avatar-placeholder {
            width: 74px;
            height: 74px;
            border-radius: 50%;
            margin: 0 auto .55rem auto;
            display: flex;
            align-items: center;
            justify-content: center;
            border: 2px solid rgba(228,196,122,.58);
            background: linear-gradient(135deg, rgba(196,161,90,.28), rgba(95,111,82,.35));
            font-family: Georgia, serif;
            font-size: 1.8rem;
            font-weight: 900;
            color: #F7E8BC;
        }

        .fp-page-title {
            border-bottom: 1px solid rgba(154,107,63,.18);
            padding-bottom: .65rem;
            margin-bottom: 1rem;
        }

        .fp-page-title h1 {
            font-family: Georgia, 'Times New Roman', serif;
            margin: 0;
            color: var(--stoic-ink);
            letter-spacing: -.02em;
        }

        .fp-kicker {
            text-transform: uppercase;
            letter-spacing: .14em;
            font-size: .72rem;
            font-weight: 900;
            color: var(--stoic-bronze);
        }

        .fp-stoic-card {
            border: 1px solid rgba(154,107,63,.16);
            border-radius: 20px;
            padding: 1rem 1.1rem;
            background: rgba(251,249,243,.88);
            box-shadow: 0 14px 32px rgba(24,33,27,.05);
        }

        .fp-quick {
            border-radius: 18px;
            padding: .9rem 1rem;
            background:
                linear-gradient(145deg, rgba(251,249,243,.92), rgba(238,241,231,.92));
            border: 1px solid rgba(95,111,82,.16);
            min-height: 112px;
        }

        .fp-quick b {
            font-family: Georgia, serif;
            color: #243229;
        }

        div.stButton > button {
            border-radius: 12px;
            font-weight: 750;
        }

        div.stButton > button[kind="primary"] {
            background: linear-gradient(90deg, #5F6F52, #8B744C) !important;
            border: 1px solid rgba(196,161,90,.25) !important;
        }

        [data-testid="stMetric"] {
            background: rgba(251,249,243,.88) !important;
            border: 1px solid rgba(154,107,63,.13) !important;
        }

        .fp-version {
            display: inline-block;
            border: 1px solid rgba(196,161,90,.30);
            border-radius: 999px;
            padding: .2rem .55rem;
            font-size: .72rem;
            background: rgba(196,161,90,.10);
            color: #765828;
            font-weight: 800;
        }
    </style>
    """,
    unsafe_allow_html=True,
)


if "favoritos" not in st.session_state:
    st.session_state.favoritos = []

if "lista_compra" not in st.session_state:
    st.session_state.lista_compra = []

if "ultimo_plan_batch" not in st.session_state:
    st.session_state.ultimo_plan_batch = []


# ============================================================
# UTILIDADES DE DATOS
# ============================================================

def normalizar(texto):
    texto = str(texto or "").strip().lower()
    texto = unicodedata.normalize("NFKD", texto)
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    texto = re.sub(r"[^a-z0-9+% ]+", " ", texto)
    return re.sub(r"\s+", " ", texto).strip()


def encontrar_archivo(nombre):
    """
    Busca primero el nombre exacto.
    Si no existe, tolera errores típicos como .json.json.
    """
    exacto = DATA_DIR / nombre
    if exacto.exists():
        return exacto

    base = nombre.lower()
    candidatos = list(DATA_DIR.glob("*"))
    for candidato in candidatos:
        n = candidato.name.lower()
        if n == base + ".json" or n.startswith(base):
            return candidato

    return exacto


@st.cache_data
def cargar_json(nombre, clave_lista=None):
    ruta = encontrar_archivo(nombre)

    if not ruta.exists():
        return ([] if clave_lista else None), f"No existe: data/{nombre}"

    try:
        with open(ruta, "r", encoding="utf-8") as f:
            data = json.load(f)

        if clave_lista:
            if isinstance(data, list):
                return data, None
            if isinstance(data, dict):
                valor = data.get(clave_lista, [])
                return valor if isinstance(valor, list) else [], None
            return [], None

        return data, None

    except json.JSONDecodeError as exc:
        return ([] if clave_lista else None), (
            f"JSON inválido en {ruta.name}: línea {exc.lineno}, columna {exc.colno}"
        )
    except Exception as exc:
        return ([] if clave_lista else None), f"No se pudo leer {ruta.name}: {exc}"


def guardar_json(nombre, data):
    ruta = DATA_DIR / nombre
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    st.cache_data.clear()


def ingrediente_nombre(item):
    if isinstance(item, dict):
        return str(item.get("nombre", "")).strip()
    return str(item).strip()


def ingrediente_cantidad(item):
    if isinstance(item, dict):
        cantidad = item.get("cantidad")
        if cantidad not in (None, "", "None"):
            return str(cantidad)
    return ""


def objetivos_legibles(objetivos):
    mapa = {
        "perder_grasa": "Perder grasa",
        "mantener_peso": "Mantener peso",
        "mantener": "Mantener peso",
        "ganar_masa_muscular": "Ganar masa muscular",
        "ganar_musculo": "Ganar masa muscular",
        "mejorar_rendimiento": "Mejorar rendimiento",
        "mejorar_condicion_fisica": "Mejorar condición física",
        "salud_general": "Salud general",
    }
    if isinstance(objetivos, str):
        objetivos = [objetivos]
    return [mapa.get(x, str(x).replace("_", " ").title()) for x in (objetivos or [])]


def objetivo_codigo(texto):
    mapa = {
        "Perder grasa": "perder_grasa",
        "Mantener peso": "mantener_peso",
        "Ganar masa muscular": "ganar_masa_muscular",
        "Mejorar rendimiento": "mejorar_rendimiento",
        "Salud general": "salud_general",
    }
    return mapa.get(texto, normalizar(texto).replace(" ", "_"))


def contiene_alias(ingrediente, producto):
    """
    Matching simple para que 'huevos frescos camperos' pueda encajar con 'huevos',
    o 'tiras de pollo al natural' con 'pollo'.
    """
    i = normalizar(ingrediente)
    p = normalizar(producto)

    if not i or not p:
        return False

    if i in p or p in i:
        return True

    aliases = {
        "huevos": ["huevo", "claras de huevo"],
        "huevo": ["huevos", "claras de huevo"],
        "patatas": ["patata"],
        "patata": ["patatas"],
        "jamon en tacos o picadillo": ["jamon", "jamon de trevelez"],
        "pimientos troceados": ["pimiento", "pimientos"],
        "salsa de tomate": ["tomate triturado", "tomate entero pelado", "tomate troceado"],
        "tomate en rodajas": ["tomate"],
        "calabacin o berenjena": ["calabacin", "berenjena"],
        "claras de huevo": ["claras"],
        "aceite": ["aceite de oliva", "aceite de aguacate", "aceite de coco"],
        "pollo": ["tiras de pollo"],
        "atun": ["tacos de atun"],
    }

    for clave, opciones in aliases.items():
        if i == clave and any(normalizar(o) in p for o in opciones):
            return True

    # Coincidencia por palabras importantes
    stop = {"de", "en", "al", "la", "el", "y", "o", "con", "sin", "del"}
    wi = {x for x in i.split() if len(x) > 3 and x not in stop}
    wp = {x for x in p.split() if len(x) > 3 and x not in stop}
    return bool(wi & wp)


BASICOS_NO_PENALIZAN = {
    "sal",
    "pimienta",
    "especias",
    "aceite",
    "ajo",
    "hierbas provenzales",
    "paprika",
    "limon",
}

BARATOS = {
    "arroz", "patata", "patatas", "huevo", "huevos", "avena", "lenteja",
    "lentejas", "garbanzo", "garbanzos", "cebolla", "ajo", "pasta",
    "tomate", "verduras", "pollo", "pan", "maiz"
}

CAROS = {
    "chatka", "cangrejo real", "salmon ahumado", "bacalao ahumado",
    "arandanos", "moras", "frambuesas", "aceite de aguacate",
    "nuez pecana", "pistacho"
}


def principales_receta(receta):
    ingredientes = [
        ingrediente_nombre(x)
        for x in receta.get("ingredientes", [])
        if ingrediente_nombre(x)
    ]
    principales = [
        x for x in ingredientes
        if normalizar(x) not in {normalizar(y) for y in BASICOS_NO_PENALIZAN}
    ]
    return principales or ingredientes


def coincidencia_ingredientes(receta, disponibles):
    principales = principales_receta(receta)

    if not principales:
        return 0, [], []

    if not disponibles:
        return 0, [], principales

    encontrados = []
    faltantes = []

    for ing in principales:
        if any(contiene_alias(ing, d) for d in disponibles):
            encontrados.append(ing)
        else:
            faltantes.append(ing)

    porcentaje = round(100 * len(encontrados) / len(principales))
    return porcentaje, encontrados, faltantes


def puntuacion_barato(receta):
    nombres = [normalizar(x) for x in principales_receta(receta)]
    puntuacion = 50

    for ing in nombres:
        if any(p in ing for p in BARATOS):
            puntuacion += 8
        if any(p in ing for p in CAROS):
            puntuacion -= 15

    return max(0, min(100, puntuacion))


def score_receta(receta, disponibles, objetivo, comida, tiempo_max, modo_barato):
    cobertura, encontrados, faltantes = coincidencia_ingredientes(receta, disponibles)

    score = cobertura * 0.60

    objetivos = receta.get("objetivos", receta.get("objetivo", []))
    if isinstance(objetivos, str):
        objetivos = [objetivos]
    if objetivo_codigo(objetivo) in objetivos:
        score += 18

    categoria = normalizar(receta.get("categoria", ""))
    comida_n = normalizar(comida)
    if comida == "Cualquiera" or comida_n in categoria:
        score += 8

    tiempo = receta.get("tiempo_min_aprox", receta.get("tiempo"))
    if isinstance(tiempo, (int, float)):
        if tiempo <= tiempo_max:
            score += 8
        else:
            score -= min(15, (tiempo - tiempo_max) * 0.5)

    barato = puntuacion_barato(receta)
    if modo_barato:
        score += barato * 0.06

    return round(score, 1), cobertura, encontrados, faltantes, barato


def favorito_es(receta_id):
    return receta_id in st.session_state.favoritos


def alternar_favorito(receta_id):
    if receta_id in st.session_state.favoritos:
        st.session_state.favoritos.remove(receta_id)
    else:
        st.session_state.favoritos.append(receta_id)


def agregar_receta_compra(receta, multiplicador=1):
    rid = receta.get("id", receta.get("nombre", "receta"))

    for item in receta.get("ingredientes", []):
        nombre = ingrediente_nombre(item)
        cantidad = ingrediente_cantidad(item)

        if not nombre:
            continue

        st.session_state.lista_compra.append(
            {
                "receta_id": rid,
                "receta": receta.get("nombre", "Receta"),
                "ingrediente": nombre,
                "cantidad": cantidad,
                "multiplicador": multiplicador,
            }
        )


def texto_lista_compra():
    if not st.session_state.lista_compra:
        return "Lista de compra vacía."

    agrupado = defaultdict(list)
    for item in st.session_state.lista_compra:
        key = normalizar(item["ingrediente"])
        agrupado[key].append(item)

    lineas = ["FITPRAGMATIC — LISTA DE COMPRA", ""]

    for _, items in sorted(agrupado.items(), key=lambda kv: kv[0]):
        nombre = items[0]["ingrediente"]
        detalles = []
        for item in items:
            cant = item.get("cantidad") or "cantidad por definir"
            mult = item.get("multiplicador", 1)
            if mult != 1:
                cant = f"{cant} × {mult}"
            detalles.append(cant)

        detalles_unicos = []
        for d in detalles:
            if d not in detalles_unicos:
                detalles_unicos.append(d)

        lineas.append(f"- {nombre}: " + " + ".join(detalles_unicos))

    return "\n".join(lineas)


def mostrar_receta(receta, prefijo="receta", score=None, cobertura=None, faltantes=None, barato=None):
    rid = receta.get("id", normalizar(receta.get("nombre", "receta")).replace(" ", "_"))
    nombre = receta.get("nombre", "Receta")

    cabecera = nombre
    if cobertura is not None:
        cabecera += f" · {cobertura}% disponible"

    with st.expander(cabecera, expanded=False):
        cols = st.columns(4)

        tiempo = receta.get("tiempo_min_aprox", receta.get("tiempo"))
        kcal = receta.get("kcal_racion", receta.get("calorias"))
        proteina = receta.get("proteina_racion_g", receta.get("proteina"))
        batch = receta.get("batch_cooking")

        cols[0].metric("Tiempo", f"{tiempo} min" if tiempo else "—")
        cols[1].metric("Kcal", f"{kcal}" if kcal is not None else "Pendiente")
        cols[2].metric("Proteína", f"{proteina} g" if proteina is not None else "Pendiente")
        cols[3].metric("Batch", "Sí" if batch else "No")

        if score is not None:
            st.markdown(f'<span class="fp-score">Encaje: {score}/100</span>', unsafe_allow_html=True)

        objetivos = objetivos_legibles(receta.get("objetivos", receta.get("objetivo", [])))
        if objetivos:
            st.write("**Objetivos:** " + " · ".join(objetivos))

        if barato is not None:
            st.caption(f"Índice económico orientativo por ingredientes: {barato}/100")

        if faltantes:
            st.warning("Te faltaría: " + ", ".join(faltantes))

        st.markdown("**Ingredientes**")
        for item in receta.get("ingredientes", []):
            n = ingrediente_nombre(item)
            c = ingrediente_cantidad(item)
            if n:
                st.markdown(f"- {n}" + (f": {c}" if c else ""))

        st.markdown("**Preparación**")
        for i, paso in enumerate(receta.get("preparacion", []), 1):
            st.markdown(f"{i}. {paso}")

        if receta.get("notas"):
            st.caption(receta["notas"])

        b1, b2 = st.columns(2)
        texto_fav = "💔 Quitar de favoritos" if favorito_es(rid) else "❤️ Guardar favorito"

        if b1.button(texto_fav, key=f"{prefijo}_fav_{rid}", use_container_width=True):
            alternar_favorito(rid)
            st.rerun()

        if b2.button("🛒 Añadir a la compra", key=f"{prefijo}_shop_{rid}", use_container_width=True):
            agregar_receta_compra(receta)
            st.success("Ingredientes añadidos a la lista de compra.")


def formato_serie(serie):
    if not isinstance(serie, dict):
        return str(serie)

    partes = []

    if "repeticiones" in serie:
        partes.append(f'{serie["repeticiones"]} reps')
    if "repeticiones_por_pierna" in serie:
        partes.append(f'{serie["repeticiones_por_pierna"]} reps/pierna')
    if "peso_kg" in serie and serie["peso_kg"] is not None:
        partes.append(f'{serie["peso_kg"]} kg')
    if "peso_kg_por_lado" in serie and serie["peso_kg_por_lado"] is not None:
        partes.append(f'{serie["peso_kg_por_lado"]} kg/lado')
    if "peso_kg_por_mancuerna" in serie and serie["peso_kg_por_mancuerna"] is not None:
        partes.append(f'{serie["peso_kg_por_mancuerna"]} kg/mancuerna')

    return " · ".join(partes) if partes else "Serie"



# ============================================================
# USUARIOS LOCALES + GAMIFICACIÓN
# ============================================================

THEMES = {
    "Estoico": {
        "primary": "#5F6F52",
        "secondary": "#C4A15A",
        "accent": "#9A6B3F",
        "deep": "#18211B",
    },
    "Energía": {
        "primary": "#10B981",
        "secondary": "#F59E0B",
        "accent": "#F97316",
        "deep": "#111827",
    },
    "Olivo": {
        "primary": "#667A55",
        "secondary": "#BDA36A",
        "accent": "#7D8F69",
        "deep": "#253229",
    },
    "Bronce": {
        "primary": "#7C5D3E",
        "secondary": "#C89A5B",
        "accent": "#A66A3F",
        "deep": "#2D241D",
    },
    "Mármol": {
        "primary": "#64748B",
        "secondary": "#C89B3C",
        "accent": "#94A3B8",
        "deep": "#1E293B",
    },
    "Bosque": {
        "primary": "#16A34A",
        "secondary": "#84CC16",
        "accent": "#CA8A04",
        "deep": "#14532D",
    },
    "Noche": {
        "primary": "#6366F1",
        "secondary": "#F59E0B",
        "accent": "#A855F7",
        "deep": "#0F172A",
    },
    "Imperio": {
        "primary": "#7C3AED",
        "secondary": "#D4AF37",
        "accent": "#DC2626",
        "deep": "#18181B",
    },
}

MOODS = [
    "🔥 Motivado",
    "😐 Normal",
    "😴 Cansado",
    "😤 Frustrado",
    "😔 Mal día",
    "🧠 Necesito centrarme",
]

JUSTIFICACIONES = [
    "— Selecciona —",
    "Enfermedad / fiebre",
    "Lesión / molestias",
    "Acontecimiento familiar o social",
    "Viaje",
    "Trabajo / estudios",
    "Descanso programado",
    "Sin justificar",
]

LOGROS_BASE = {
    "primera_frase": {
        "nombre": "🏛️ Primera lección",
        "descripcion": "Descubre tu primera idea estoica.",
        "xp": 20,
        "premio": "Título: Aprendiz de constancia",
    },
    "lector_10": {
        "nombre": "📖 Coleccionista",
        "descripcion": "Descubre 10 ideas.",
        "xp": 50,
        "premio": "Tema Mármol",
    },
    "lector_50": {
        "nombre": "🧠 Filósofo práctico",
        "descripcion": "Descubre 50 ideas.",
        "xp": 150,
        "premio": "Tema Noche",
    },
    "constancia_7": {
        "nombre": "🔥 Una semana",
        "descripcion": "Entra 7 días distintos.",
        "xp": 60,
        "premio": "Título: Constante",
    },
    "constancia_30": {
        "nombre": "🛡️ Un mes de constancia",
        "descripcion": "Entra 30 días distintos.",
        "xp": 250,
        "premio": "Tema Bosque",
    },
}


def cargar_usuarios_locales():
    ruta = DATA_DIR / "usuarios_locales.json"
    if not ruta.exists():
        return {"version": 1, "usuarios": {}}
    try:
        data = json.loads(ruta.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            return {"version": 1, "usuarios": {}}
        data.setdefault("version", 1)
        data.setdefault("usuarios", {})
        return data
    except Exception:
        return {"version": 1, "usuarios": {}}


def guardar_usuarios_locales(store):
    ruta = DATA_DIR / "usuarios_locales.json"
    ruta.write_text(
        json.dumps(store, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def nuevo_usuario(nombre):
    uid = uuid.uuid4().hex[:12]
    hoy = date.today().isoformat()
    return uid, {
        "id": uid,
        "nombre": nombre.strip(),
        "creado": hoy,
        "ultima_entrada": hoy,
        "dias_activos": [hoy],
        "ausencias": [],
        "frases_diarias": {},
        "frases_descubiertas": [],
        "xp": 0,
        "logros": [],
        "tarjetas_amarillas": [],
        "reto_pendiente": None,
        "perfil": {
            "peso": 70.0,
            "altura": 175,
            "objetivo": "Perder grasa",
            "actividad": "Moderado (3-4 días/semana)",
            "preferencia_deportiva": "General",
        },
        "tema": "Estoico",
        "titulo": "Miembro FitPragmatic",
        "foto_perfil": None,
        "preferencias_ui": {
            "frase_diaria": True,
            "resumen": True,
            "acciones_rapidas": True,
            "referente": True,
            "biblioteca": True,
            "actualizaciones": True
        },
        "preferencias_entreno": {
            "dias": 3,
            "minutos": 60,
            "nivel": "iniciado",
            "enfoque": "hombre",
            "material": "Gimnasio completo"
        },
    }


def parse_fecha(s):
    try:
        return date.fromisoformat(s)
    except Exception:
        return None


def registrar_entrada(store, uid):
    user = store["usuarios"][uid]
    hoy = date.today()
    changed = False

    ultima = parse_fecha(user.get("ultima_entrada"))
    activos = set(user.get("dias_activos", []))
    ausencias = user.setdefault("ausencias", [])
    fechas_ausencia = {a.get("fecha") for a in ausencias}

    if ultima and ultima < hoy:
        d = ultima + timedelta(days=1)
        while d < hoy:
            ds = d.isoformat()
            if ds not in activos and ds not in fechas_ausencia:
                ausencias.append({
                    "fecha": ds,
                    "estado": "pendiente",
                    "motivo": None,
                })
                changed = True
            d += timedelta(days=1)

    hs = hoy.isoformat()
    if hs not in activos:
        user.setdefault("dias_activos", []).append(hs)
        changed = True

    if user.get("ultima_entrada") != hs:
        user["ultima_entrada"] = hs
        changed = True

    user["dias_activos"] = sorted(set(user.get("dias_activos", [])))

    if changed:
        guardar_usuarios_locales(store)

    return changed


def ausencias_justificadas(user):
    return {
        a.get("fecha")
        for a in user.get("ausencias", [])
        if a.get("estado") == "justificada"
    }


def racha_actual(user):
    activos = set(user.get("dias_activos", []))
    validos = activos | ausencias_justificadas(user)

    cursor = date.today()
    racha = 0

    while cursor.isoformat() in validos:
        racha += 1
        cursor -= timedelta(days=1)

    return racha


def frases_por_id(frases):
    return {f.get("id"): f for f in frases}


def conteo_autores(user, frases):
    mapa = frases_por_id(frases)
    c = {}
    for fid in user.get("frases_descubiertas", []):
        autor = mapa.get(fid, {}).get("autor")
        if autor:
            c[autor] = c.get(autor, 0) + 1
    return c


def catalogo_logros(user, frases):
    descubiertas = len(set(user.get("frases_descubiertas", [])))
    dias = len(set(user.get("dias_activos", [])))
    autores = conteo_autores(user, frases)

    catalogo = dict(LOGROS_BASE)
    catalogo["primera_frase"]["cumplido"] = descubiertas >= 1
    catalogo["lector_10"]["cumplido"] = descubiertas >= 10
    catalogo["lector_50"]["cumplido"] = descubiertas >= 50
    catalogo["constancia_7"]["cumplido"] = dias >= 7
    catalogo["constancia_30"]["cumplido"] = dias >= 30

    totales_autor = {}
    for f in frases:
        autor = f.get("autor")
        if autor:
            totales_autor[autor] = totales_autor.get(autor, 0) + 1

    for autor, total in sorted(totales_autor.items()):
        for hito, xp in [(3, 25), (10, 80), (total, 200)]:
            aid = normalizar(autor).replace(" ", "_")
            lid = f"autor_{aid}_{hito}"
            final = hito == total
            catalogo[lid] = {
                "nombre": f"{'👑' if final else '🏛️'} {autor} {hito}/{total}",
                "descripcion": f"Descubre {hito} ideas de {autor}.",
                "xp": xp,
                "premio": (
                    f"Título: Discípulo de {autor}" if final
                    else ("Tema Imperio" if hito == 10 else "XP de colección")
                ),
                "cumplido": autores.get(autor, 0) >= hito,
            }

    return catalogo


def actualizar_logros(store, uid, frases):
    user = store["usuarios"][uid]
    catalogo = catalogo_logros(user, frases)
    conseguidos = set(user.get("logros", []))
    nuevos = []

    for lid, logro in catalogo.items():
        if logro.get("cumplido") and lid not in conseguidos:
            conseguidos.add(lid)
            user["xp"] = int(user.get("xp", 0)) + int(logro.get("xp", 0))
            nuevos.append(lid)

    user["logros"] = sorted(conseguidos)
    guardar_usuarios_locales(store)
    return nuevos


def temas_disponibles(user):
    logros = set(user.get("logros", []))
    disponibles = ["Estoico", "Mármol", "Olivo", "Bronce", "Energía", "Bosque", "Noche"]
    if any(l.startswith("autor_") and l.endswith("_10") for l in logros):
        disponibles.append("Imperio")
    return list(dict.fromkeys(disponibles))


def titulos_disponibles(user, frases):
    titulos = ["Miembro FitPragmatic"]
    logros = set(user.get("logros", []))

    if "primera_frase" in logros:
        titulos.append("Aprendiz de constancia")
    if "constancia_7" in logros:
        titulos.append("Constante")

    autores_total = {}
    for f in frases:
        autor = f.get("autor")
        autores_total[autor] = autores_total.get(autor, 0) + 1

    for autor, total in autores_total.items():
        aid = normalizar(autor).replace(" ", "_")
        if f"autor_{aid}_{total}" in logros:
            titulos.append(f"Discípulo de {autor}")

    return titulos


def aplicar_tema(nombre):
    tema = THEMES.get(nombre, THEMES["Energía"])
    st.markdown(
        f"""
        <style>
            :root {{
                --fp-primary: {tema['primary']};
                --fp-secondary: {tema['secondary']};
                --fp-accent: {tema['accent']};
                --fp-deep: {tema['deep']};
            }}

            div.stButton > button[kind="primary"] {{
                background: linear-gradient(90deg, var(--fp-primary), var(--fp-accent));
                border: 0;
            }}

            [data-testid="stSidebar"] {{
                border-right: 1px solid rgba(128,128,128,.12);
            }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def descubrir_frase(store, uid, frases, mood):
    user = store["usuarios"][uid]
    hoy = date.today().isoformat()

    existente = user.get("frases_diarias", {}).get(hoy)
    if existente:
        fmap = frases_por_id(frases)
        return fmap.get(existente.get("frase_id")), False

    elegibles = [
        f for f in frases
        if mood in f.get("moods", []) or not f.get("moods")
    ]
    if not elegibles:
        elegibles = list(frases)

    descubiertas = set(user.get("frases_descubiertas", []))
    no_descubiertas = [f for f in elegibles if f.get("id") not in descubiertas]
    candidatos = no_descubiertas or elegibles

    # Evita repetir la misma frase a dos perfiles locales el mismo día,
    # mientras haya alternativas disponibles.
    usadas_hoy = set()
    for otro_uid, otro in store.get("usuarios", {}).items():
        if otro_uid == uid:
            continue
        asignada = otro.get("frases_diarias", {}).get(hoy)
        if asignada:
            usadas_hoy.add(asignada.get("frase_id"))

    libres = [f for f in candidatos if f.get("id") not in usadas_hoy]
    if libres:
        candidatos = libres

    semilla = hashlib.sha256(f"{uid}|{hoy}|{mood}".encode("utf-8")).hexdigest()
    indice = int(semilla[:12], 16) % len(candidatos)
    frase = candidatos[indice]

    user.setdefault("frases_diarias", {})[hoy] = {
        "frase_id": frase["id"],
        "mood": mood,
    }

    if frase["id"] not in descubiertas:
        user.setdefault("frases_descubiertas", []).append(frase["id"])
        user["xp"] = int(user.get("xp", 0)) + 10

    guardar_usuarios_locales(store)
    actualizar_logros(store, uid, frases)
    return frase, True



MESES_ES = {
    1: "ENERO", 2: "FEBRERO", 3: "MARZO", 4: "ABRIL",
    5: "MAYO", 6: "JUNIO", 7: "JULIO", 8: "AGOSTO",
    9: "SEPTIEMBRE", 10: "OCTUBRE", 11: "NOVIEMBRE", 12: "DICIEMBRE",
}

def render_calendario_frase(frase, mood_texto=None):
    hoy = date.today()
    mes = MESES_ES.get(hoy.month, hoy.strftime("%B").upper())
    autor = frase.get("autor", "Autor")
    texto = frase.get("texto", "")
    etiqueta = frase.get("etiqueta", "Idea del día")

    mood_html = f'<div class="fp-calendar-mood">{mood_texto}</div>' if mood_texto else ""

    st.markdown(
        f"""
        <div class="fp-calendar-wrap">
            <div class="fp-calendar">
                <div class="fp-calendar-top">
                    <div class="fp-calendar-rings">
                        <span class="fp-ring"></span>
                        <span class="fp-ring"></span>
                    </div>
                    <div class="fp-calendar-month">{mes}</div>
                    <div class="fp-calendar-meta">FITPRAGMATIC · Idea del día · {hoy.year}</div>
                </div>
                <div class="fp-calendar-body">
                    <div class="fp-calendar-day">{hoy.day}</div>
                    <div class="fp-calendar-title">IDEA DEL DÍA</div>
                    <div class="fp-calendar-quote">“{texto}”</div>
                    <div class="fp-calendar-author">{autor}</div>
                    <div class="fp-calendar-foot">{etiqueta}</div>
                    {mood_html}
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def reto_seguro(preferencia):
    retos = {
        "Running": {
            "titulo": "🏃 Vuelta al camino",
            "texto": (
                "En tu próxima sesión, añade 10 minutos de Z2 muy suave o hasta 1 km fácil "
                "solo si estás recuperado. No es un sprint ni una deuda de entrenamiento."
            ),
        },
        "Fuerza": {
            "titulo": "🏋️ Técnica antes que castigo",
            "texto": (
                "En tu próxima sesión, dedica 5 minutos extra a movilidad y haz 1 serie técnica "
                "muy ligera de un ejercicio básico. No añadas una serie dura por obligación."
            ),
        },
        "Híbrido": {
            "titulo": "🔥 Reinicio híbrido",
            "texto": (
                "Haz 8 minutos de SkiErg, remo o bici a intensidad fácil al inicio o final "
                "de tu próxima sesión, únicamente si estás recuperado."
            ),
        },
        "General": {
            "titulo": "✅ Recupera el impulso",
            "texto": (
                "Deja preparada hoy una acción para mañana: comida, ropa de entrenamiento "
                "o 10 minutos de paseo. El objetivo es volver al sistema, no castigarte."
            ),
        },
    }
    return retos.get(preferencia, retos["General"])


def emitir_tarjetas_si_corresponde(store, uid):
    user = store["usuarios"][uid]
    aus = sorted(
        [
            a for a in user.get("ausencias", [])
            if a.get("estado") == "sin_justificar"
        ],
        key=lambda x: x.get("fecha", ""),
    )

    runs = []
    actual = []

    for a in aus:
        d = parse_fecha(a.get("fecha"))
        if not d:
            continue

        if not actual:
            actual = [d]
        elif d == actual[-1] + timedelta(days=1):
            actual.append(d)
        else:
            if len(actual) >= 2:
                runs.append(actual)
            actual = [d]

    if len(actual) >= 2:
        runs.append(actual)

    cards = user.setdefault("tarjetas_amarillas", [])
    changed = False

    for run in runs:
        inicio = run[0].isoformat()
        fin = run[-1].isoformat()
        existente = next((c for c in cards if c.get("inicio") == inicio), None)

        if existente:
            if existente.get("fin") != fin:
                existente["fin"] = fin
                existente["dias"] = len(run)
                changed = True
            continue

        cards.append({
            "id": uuid.uuid4().hex[:10],
            "inicio": inicio,
            "fin": fin,
            "dias": len(run),
            "xp_penalizacion": 25,
        })
        user["xp"] = max(0, int(user.get("xp", 0)) - 25)

        if not user.get("reto_pendiente"):
            reto = reto_seguro(
                user.get("perfil", {}).get("preferencia_deportiva", "General")
            )
            user["reto_pendiente"] = {
                "id": uuid.uuid4().hex[:10],
                "titulo": reto["titulo"],
                "texto": reto["texto"],
                "xp_recuperable": 25,
                "estado": "pendiente",
            }

        changed = True

    if changed:
        guardar_usuarios_locales(store)

    return changed


def completar_reto(store, uid):
    user = store["usuarios"][uid]
    reto = user.get("reto_pendiente")
    if not reto or reto.get("estado") != "pendiente":
        return False

    reto["estado"] = "completado"
    reto["completado"] = date.today().isoformat()
    user["xp"] = int(user.get("xp", 0)) + int(reto.get("xp_recuperable", 0))
    user["reto_pendiente"] = None
    guardar_usuarios_locales(store)
    return True




# ============================================================
# CARGA DE BIBLIOTECAS
# ============================================================

alimentos, error_alimentos = cargar_json("alimentos_mercadona.json", "productos")
recetas, error_recetas = cargar_json("recetas.json", "recetas")
rutinas, error_rutinas = cargar_json("entrenamientos.json", "rutinas")
especializaciones, _ = cargar_json("entrenamientos.json", "especializaciones")
rutinas_hibridas, _ = cargar_json("entrenamientos.json", "hibrido")
running_lib, _ = cargar_json("entrenamientos.json", "running")
sesiones, error_registro = cargar_json("registro_entrenamientos.json", "sesiones")
planes_batch, _ = cargar_json("batch_cooking.json", "planes")
frases_estoicas, _ = cargar_json("frases_inspiracion.json", "frases")
enciclopedia_data, _ = cargar_json("enciclopedia.json")
if not isinstance(enciclopedia_data, dict):
    enciclopedia_data = {"entradas": []}
enciclopedia = enciclopedia_data.get("entradas", [])

sociedad_data, _ = cargar_json("sociedad_mente.json")
if not isinstance(sociedad_data, dict):
    sociedad_data = {"articulos": [], "reflexiones": [], "manifiesto": {}}

redes_data, _ = cargar_json("redes_recomendadas.json")
if not isinstance(redes_data, dict):
    redes_data = {"cuentas": []}
redes_recomendadas = redes_data.get("cuentas", [])

changelog_data, _ = cargar_json("changelog.json")
if not isinstance(changelog_data, dict):
    changelog_data = {"version_actual": "9.0", "cambios": []}

referentes_data, _ = cargar_json("referentes.json")
if not isinstance(referentes_data, dict):
    referentes_data = {"referentes": []}
referentes = referentes_data.get("referentes", [])
aprende_data, _ = cargar_json("aprende.json")
if not isinstance(aprende_data, dict):
    aprende_data = {"explicaciones": [], "libros": []}

usuarios_store = cargar_usuarios_locales()

errores = [x for x in [error_alimentos, error_recetas, error_rutinas, error_registro] if x]

progreso_raw, _ = cargar_json("progreso.json")
if not isinstance(progreso_raw, dict):
    progreso_raw = {"peso": []}

if "peso" not in progreso_raw or not isinstance(progreso_raw["peso"], list):
    progreso_raw["peso"] = []



def cargar_foro():
    ruta = DATA_DIR / "foro.json"
    if not ruta.exists():
        return {"version": 1, "temas": []}
    try:
        data = json.loads(ruta.read_text(encoding="utf-8"))
        data.setdefault("temas", [])
        return data
    except Exception:
        return {"version": 1, "temas": []}


def guardar_foro(data):
    (DATA_DIR / "foro.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )



def iniciales(nombre):
    partes = [p for p in str(nombre).strip().split() if p]
    if not partes:
        return "FP"
    if len(partes) == 1:
        return partes[0][:2].upper()
    return (partes[0][0] + partes[-1][0]).upper()


def ruta_foto_perfil(uid):
    user_dir = DATA_DIR / "profile_photos"
    user_dir.mkdir(exist_ok=True)
    for ext in [".png", ".jpg", ".jpeg", ".webp"]:
        p = user_dir / f"{uid}{ext}"
        if p.exists():
            return p
    return None


def guardar_foto_perfil(uploaded, uid):
    if uploaded is None:
        return None
    raw = uploaded.getvalue()
    if len(raw) > 5 * 1024 * 1024:
        raise ValueError("La imagen supera 5 MB.")
    image = Image.open(BytesIO(raw))
    image = ImageOps.exif_transpose(image).convert("RGB")
    side = min(image.size)
    left = (image.width - side) // 2
    top = (image.height - side) // 2
    image = image.crop((left, top, left + side, top + side))
    image = image.resize((512, 512))
    path = DATA_DIR / "profile_photos" / f"{uid}.jpg"
    image.save(path, "JPEG", quality=90, optimize=True)
    return path


def mostrar_avatar_sidebar(user, uid):
    path = ruta_foto_perfil(uid)
    if path:
        st.image(str(path), width=92)
    else:
        st.markdown(
            f'<div class="fp-avatar-placeholder">{iniciales(user.get("nombre","FP"))}</div>',
            unsafe_allow_html=True,
        )


def rutina_recomendada(rutinas_lib, user, objetivo_actual):
    prefs = user.get("preferencias_entreno", {})
    dias = int(prefs.get("dias", 3))
    nivel = prefs.get("nivel", "iniciado")
    enfoque = prefs.get("enfoque", "hombre")
    objetivo_cod = objetivo_codigo(objetivo_actual)
    candidatos = []
    for r in rutinas_lib:
        puntos = 0
        if r.get("dias_semana") == dias:
            puntos += 5
        else:
            puntos -= abs(int(r.get("dias_semana", dias)) - dias)
        if r.get("nivel") == nivel:
            puntos += 4
        if r.get("genero_enfoque") == enfoque:
            puntos += 2
        if r.get("objetivo") == objetivo_cod:
            puntos += 5
        candidatos.append((puntos, r))
    candidatos.sort(key=lambda x: x[0], reverse=True)
    return candidatos[0][1] if candidatos else None


def auditar_bibliotecas():
    resultados = []
    archivos = [
        "alimentos_mercadona.json", "recetas.json", "entrenamientos.json",
        "registro_entrenamientos.json", "batch_cooking.json", "progreso.json",
        "frases_inspiracion.json", "referentes.json", "enciclopedia.json",
        "sociedad_mente.json", "redes_recomendadas.json", "foro.json",
        "aprende.json", "usuarios_locales.json", "changelog.json"
    ]
    for name in archivos:
        p = DATA_DIR / name
        if not p.exists():
            resultados.append((name, False, "No existe"))
            continue
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
            resultados.append((name, True, "JSON válido"))
        except Exception as exc:
            resultados.append((name, False, f"Error: {exc}"))
    return resultados



# ============================================================
# SIDEBAR + PERFIL LOCAL
# ============================================================

with st.sidebar:
    st.markdown(
        """
        <div class="fp-brand">
            <div class="fp-brand-mark">FITPRAGMATIC</div>
            <div class="fp-brand-sub">Mens sana · Corpus validum</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    usuarios = usuarios_store.get("usuarios", {})
    ids = list(usuarios.keys())

    st.markdown("### 👤 Perfil local")
    opciones = ["__crear__"] + ids

    activo = st.session_state.get("active_user_id")
    indice = opciones.index(activo) if activo in opciones else (1 if ids else 0)

    perfil_sel = st.selectbox(
        "Usuario",
        opciones,
        index=indice,
        format_func=lambda x: (
            "➕ Crear perfil"
            if x == "__crear__"
            else usuarios.get(x, {}).get("nombre", "Usuario")
        ),
    )

    if perfil_sel == "__crear__":
        nuevo_nombre = st.text_input("Nombre del perfil", placeholder="Ej.: Luis")
        if st.button("Crear perfil", use_container_width=True, type="primary"):
            if nuevo_nombre.strip():
                uid, payload = nuevo_usuario(nuevo_nombre)
                usuarios_store["usuarios"][uid] = payload
                guardar_usuarios_locales(usuarios_store)
                st.session_state.active_user_id = uid
                st.rerun()
            else:
                st.warning("Escribe un nombre.")
        st.caption(
            "Perfil local de prueba. No es todavía una cuenta online ni un sistema de autenticación."
        )
        st.stop()

    st.session_state.active_user_id = perfil_sel
    current_uid = perfil_sel

    registrar_entrada(usuarios_store, current_uid)
    usuarios_store = cargar_usuarios_locales()
    current_user = usuarios_store["usuarios"][current_uid]

    aplicar_tema(current_user.get("tema", "Estoico"))

    st.markdown('<div class="fp-profile-card">', unsafe_allow_html=True)
    mostrar_avatar_sidebar(current_user, current_uid)
    st.markdown(
        f"**{current_user.get('nombre')}**  \n"
        f"{current_user.get('titulo', 'Miembro FitPragmatic')} · "
        f"✨ {int(current_user.get('xp', 0))} XP"
    )
    st.markdown("</div>", unsafe_allow_html=True)

    pagina = st.radio(
        "Navegación",
        [
            "🏠 Inicio",
            "👤 Mi perfil",
            "⚙️ Personalizar",
            "🏛️ Colecciones",
            "⭐ Referentes",
            "📖 Enciclopedia",
            "🧠 Mente & sociedad",
            "💬 Foro",
            "📱 Redes recomendadas",
            "🔥 Constancia",
            "🏆 Logros",
            "🧠 Aprende",
            "🍽️ Qué como hoy",
            "🥗 Recetas",
            "🍱 Batch cooking",
            "🛒 Lista de compra",
            "🧺 Alimentos",
            "🏋️ Entrenamientos",
            "📈 Progreso",
            "📊 Registro",
        ],
        label_visibility="collapsed",
    )

    st.divider()
    st.markdown("### Datos rápidos")

    perfil_guardado = current_user.setdefault("perfil", {})
    objetivos_op = [
        "Perder grasa",
        "Mantener peso",
        "Ganar masa muscular",
        "Mejorar rendimiento",
        "Salud general",
    ]
    actividad_op = [
        "Sedentario",
        "Ligero (1-2 días/semana)",
        "Moderado (3-4 días/semana)",
        "Alto (5-6 días/semana)",
        "Muy alto",
    ]
    preferencias = ["General", "Fuerza", "Running", "Híbrido"]

    peso = st.number_input(
        "Peso (kg)",
        min_value=30.0,
        max_value=300.0,
        value=float(perfil_guardado.get("peso", 70.0)),
        step=0.5,
        key=f"peso_{current_uid}",
    )

    altura = st.number_input(
        "Altura (cm)",
        min_value=120,
        max_value=230,
        value=int(perfil_guardado.get("altura", 175)),
        step=1,
        key=f"altura_{current_uid}",
    )

    obj_actual = perfil_guardado.get("objetivo", "Perder grasa")
    objetivo = st.selectbox(
        "Objetivo",
        objetivos_op,
        index=objetivos_op.index(obj_actual) if obj_actual in objetivos_op else 0,
        key=f"objetivo_{current_uid}",
    )

    act_actual = perfil_guardado.get("actividad", "Moderado (3-4 días/semana)")
    actividad = st.selectbox(
        "Actividad",
        actividad_op,
        index=actividad_op.index(act_actual) if act_actual in actividad_op else 2,
        key=f"actividad_{current_uid}",
    )

    pref_actual = perfil_guardado.get("preferencia_deportiva", "General")
    preferencia_deportiva = st.selectbox(
        "Preferencia deportiva",
        preferencias,
        index=preferencias.index(pref_actual) if pref_actual in preferencias else 0,
        key=f"preferencia_{current_uid}",
    )

    if st.button("Guardar perfil", use_container_width=True):
        current_user["perfil"] = {
            "peso": float(peso),
            "altura": int(altura),
            "objetivo": objetivo,
            "actividad": actividad,
            "preferencia_deportiva": preferencia_deportiva,
        }
        guardar_usuarios_locales(usuarios_store)
        st.success("Perfil guardado.")

    st.divider()

    disponibles_tema = temas_disponibles(current_user)
    tema_actual = current_user.get("tema", "Energía")
    if tema_actual not in disponibles_tema:
        tema_actual = "Energía"

    tema_sel = st.selectbox(
        "🎨 Tema",
        disponibles_tema,
        index=disponibles_tema.index(tema_actual),
        key=f"tema_{current_uid}",
    )

    titulos = titulos_disponibles(current_user, frases_estoicas)
    titulo_actual = current_user.get("titulo", "Miembro FitPragmatic")
    if titulo_actual not in titulos:
        titulo_actual = titulos[0]

    titulo_sel = st.selectbox(
        "🏷️ Título",
        titulos,
        index=titulos.index(titulo_actual),
        key=f"titulo_{current_uid}",
    )

    if tema_sel != current_user.get("tema") or titulo_sel != current_user.get("titulo"):
        current_user["tema"] = tema_sel
        current_user["titulo"] = titulo_sel
        guardar_usuarios_locales(usuarios_store)

    st.divider()
    st.success("Biblioteca local activa")
    st.caption("Sin API y sin coste por consulta.")


# ============================================================
# CABECERA
# ============================================================

st.markdown(
    f"""
    <div class="fp-hero">
        <div style="font-size:.78rem;opacity:.78;letter-spacing:.15em;">FITPRAGMATIC · V9</div>
        <div style="font-size:2.15rem;font-weight:900;letter-spacing:-.03em;">
            Hola, {current_user.get('nombre', 'usuario')}
        </div>
        <div style="margin-top:.3rem;">
            Entrena. Come bien. Aprende. Sé constante.
        </div>
        <div style="margin-top:.65rem;">
            🔥 {racha_actual(current_user)} días de racha &nbsp; · &nbsp;
            ✨ {int(current_user.get('xp', 0))} XP &nbsp; · &nbsp;
            🏛️ {len(set(current_user.get('frases_descubiertas', [])))} ideas
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

if errores:
    with st.expander("⚠️ Archivos de datos con problemas"):
        for error in errores:
            st.write("•", error)


# ============================================================
# INICIO
# ============================================================

if pagina == "🏠 Inicio":
    prefs_ui = current_user.setdefault(
        "preferencias_ui",
        {
            "frase_diaria": True, "resumen": True, "acciones_rapidas": True,
            "referente": True, "biblioteca": True, "actualizaciones": True
        }
    )

    st.markdown(
        """
        <div class="fp-page-title">
            <div class="fp-kicker">HODIE · HOY</div>
            <h1>Tu centro de mando</h1>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.caption(
        f"{len(frases_estoicas)} ideas de inspiración · {len(rutinas)} rutinas de gimnasio · "
        f"{len(running_lib)} sesiones de running · {len(enciclopedia)} términos."
    )

    if prefs_ui.get("acciones_rapidas", True):
        qa1, qa2, qa3 = st.columns(3)
        qa1.markdown(
            '<div class="fp-quick"><b>🏋️ Entrena</b><br>Encuentra una rutina según tus días y objetivo.</div>',
            unsafe_allow_html=True,
        )
        qa2.markdown(
            '<div class="fp-quick"><b>🥗 Come</b><br>Busca qué preparar con lo que ya tienes.</div>',
            unsafe_allow_html=True,
        )
        qa3.markdown(
            '<div class="fp-quick"><b>🧠 Aprende</b><br>Enciclopedia, referentes y filosofía práctica.</div>',
            unsafe_allow_html=True,
        )

    if prefs_ui.get("referente", True) and referentes:
        semilla_ref = int(hashlib.sha256(f"{current_uid}|{date.today().isoformat()}|ref".encode()).hexdigest()[:8], 16)
        ref = referentes[semilla_ref % len(referentes)]
        st.markdown("### ⭐ Referente de hoy")
        st.markdown(
            f"""
            <div class="fp-stoic-card">
                <span class="fp-kicker">{ref.get('categoria','Referente')}</span><br>
                <b style="font-family:Georgia,serif;font-size:1.25rem;">{ref.get('nombre')}</b><br><br>
                {ref.get('idea_clave','')}
            </div>
            """,
            unsafe_allow_html=True,
        )

    recomendada = rutina_recomendada(rutinas, current_user, objetivo)
    if recomendada:
        st.markdown("### 🎯 Tu rutina recomendada")
        r1, r2, r3 = st.columns([2,1,1])
        r1.markdown(f"**{recomendada.get('nombre')}**")
        r2.metric("Días", recomendada.get("dias_semana","—"))
        r3.metric("Duración", recomendada.get("duracion_sesion","—"))

    hoy = date.today().isoformat()
    asignada = current_user.get("frases_diarias", {}).get(hoy)
    fmap = frases_por_id(frases_estoicas)

    if asignada and asignada.get("frase_id") in fmap:
        frase = fmap[asignada["frase_id"]]
        render_calendario_frase(
            frase,
            mood_texto="Mood: " + str(asignada.get("mood", "—")),
        )
    else:
        st.markdown("### 🏛️ Descubre tu idea del día")
        st.write(
            "Elige cómo estás hoy. La frase se selecciona para tu perfil y no se vuelve a sortear ese día."
        )
        mood_hoy = st.selectbox(
            "¿Cómo estás?",
            MOODS,
            index=1,
            key=f"mood_{current_uid}_{hoy}",
        )
        st.info(
            "Tu frase saldrá en una tarjeta de calendario animada y con estilo, "
            "inspirada en un calendario diario clásico pero sin horóscopos ni relleno."
        )
        if st.button(
            "Descubrir frase",
            type="primary",
            use_container_width=True,
            key=f"discover_{current_uid}_{hoy}",
        ):
            frase, nueva = descubrir_frase(
                usuarios_store,
                current_uid,
                frases_estoicas,
                mood_hoy,
            )
            st.rerun()

    st.markdown(
        """
        <div class="fp-card">
            <strong>Tu día de un vistazo</strong><br>
            <span class="fp-muted">
                Más color, más identidad visual y una portada menos sosa para que la app se sienta más viva.
            </span>
        </div>
        """,
        unsafe_allow_html=True,
    )
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("🔥 Racha", f"{racha_actual(current_user)} días")
    c2.metric("✨ XP", int(current_user.get("xp", 0)))
    c3.metric("🏛️ Colección", len(set(current_user.get("frases_descubiertas", []))))
    c4.metric("🟨 Amarillas", len(current_user.get("tarjetas_amarillas", [])))

    pendientes = [
        a for a in current_user.get("ausencias", [])
        if a.get("estado") == "pendiente"
    ]
    if pendientes:
        st.warning(
            f"Tienes {len(pendientes)} día(s) pendiente(s) de revisar. "
            "Ve a **🔥 Constancia** para justificar una pausa o dejarla sin justificar."
        )

    reto = current_user.get("reto_pendiente")
    if reto:
        st.markdown(
            f"""
            <div class="fp-yellow">
                <b>{reto.get('titulo')}</b><br>
                {reto.get('texto')}<br><br>
                <b>Recuperas:</b> +{reto.get('xp_recuperable', 0)} XP
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("### Biblioteca")
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Recetas", len(recetas))
    m2.metric("Enciclopedia", len(enciclopedia))
    m3.metric("Ideas", len(frases_estoicas))
    m4.metric("Referentes", len(referentes))



# ============================================================
# MI PERFIL
# ============================================================

elif pagina == "👤 Mi perfil":
    st.markdown(
        """
        <div class="fp-page-title">
            <div class="fp-kicker">IDENTITAS</div>
            <h1>Mi perfil</h1>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col_photo, col_info = st.columns([1, 2])

    with col_photo:
        p = ruta_foto_perfil(current_uid)
        if p:
            st.image(str(p), use_container_width=True)
        else:
            st.markdown(
                f'<div class="fp-avatar-placeholder" style="width:150px;height:150px;font-size:3rem;">'
                f'{iniciales(current_user.get("nombre"))}</div>',
                unsafe_allow_html=True,
            )

        uploaded = st.file_uploader(
            "Cambiar foto",
            type=["jpg", "jpeg", "png", "webp"],
            accept_multiple_files=False,
            key=f"avatar_{current_uid}",
        )
        if uploaded and st.button("Guardar foto de perfil", type="primary", use_container_width=True):
            try:
                new_path = guardar_foto_perfil(uploaded, current_uid)
                current_user["foto_perfil"] = str(new_path.name) if new_path else None
                guardar_usuarios_locales(usuarios_store)
                st.success("Foto guardada.")
                st.rerun()
            except Exception as exc:
                st.error(f"No se pudo procesar la foto: {exc}")

        if p and st.button("Eliminar foto", use_container_width=True):
            try:
                p.unlink(missing_ok=True)
                current_user["foto_perfil"] = None
                guardar_usuarios_locales(usuarios_store)
                st.rerun()
            except Exception as exc:
                st.error(str(exc))

        st.caption("Máximo 5 MB. La app recorta la imagen a formato cuadrado.")

    with col_info:
        st.markdown(f"## {current_user.get('nombre')}")
        st.write(current_user.get("titulo", "Miembro FitPragmatic"))
        m1,m2,m3 = st.columns(3)
        m1.metric("XP", int(current_user.get("xp",0)))
        m2.metric("Racha", f"{racha_actual(current_user)} días")
        m3.metric("Ideas", len(set(current_user.get("frases_descubiertas",[]))))

        with st.form(f"profile_extended_{current_uid}"):
            nombre_edit = st.text_input("Nombre visible", value=current_user.get("nombre",""))
            bio = st.text_area(
                "Bio",
                value=current_user.get("bio",""),
                max_chars=240,
                placeholder="Ej.: Corro, entreno fuerza y busco constancia sin complicarme."
            )
            ciudad = st.text_input("Ciudad (opcional)", value=current_user.get("ciudad",""))
            guardar = st.form_submit_button("Guardar perfil", type="primary", use_container_width=True)
        if guardar:
            current_user["nombre"] = nombre_edit.strip() or current_user.get("nombre","Usuario")
            current_user["bio"] = bio.strip()
            current_user["ciudad"] = ciudad.strip()
            guardar_usuarios_locales(usuarios_store)
            st.success("Perfil actualizado.")
            st.rerun()


# ============================================================
# PERSONALIZAR
# ============================================================

elif pagina == "⚙️ Personalizar":
    st.markdown(
        """
        <div class="fp-page-title">
            <div class="fp-kicker">TU APP</div>
            <h1>Personaliza FitPragmatic</h1>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("### 🎨 Apariencia")
    temas = temas_disponibles(current_user)
    tema_actual = current_user.get("tema","Estoico")
    if tema_actual not in temas:
        tema_actual = temas[0]
    tema_new = st.selectbox("Tema", temas, index=temas.index(tema_actual), key="personal_theme")

    st.markdown("### 🏠 Qué quieres ver en Inicio")
    pui = current_user.setdefault("preferencias_ui", {})
    c1,c2 = st.columns(2)
    show_quote = c1.toggle("Frase / calendario diario", value=pui.get("frase_diaria",True))
    show_summary = c1.toggle("Racha y resumen", value=pui.get("resumen",True))
    show_quick = c1.toggle("Acciones rápidas", value=pui.get("acciones_rapidas",True))
    show_ref = c2.toggle("Referente del día", value=pui.get("referente",True))
    show_lib = c2.toggle("Estadísticas de biblioteca", value=pui.get("biblioteca",True))
    show_updates = c2.toggle("Actualizaciones", value=pui.get("actualizaciones",True))

    st.markdown("### 🏋️ Preferencias de entrenamiento")
    pe = current_user.setdefault("preferencias_entreno", {})
    c1,c2,c3 = st.columns(3)
    dias_pref = c1.selectbox("Días por semana", [2,3,4,5,6], index=[2,3,4,5,6].index(int(pe.get("dias",3))))
    mins_opts = [30,45,60,75,90]
    minutos_pref = c2.selectbox("Tiempo por sesión", mins_opts, index=mins_opts.index(int(pe.get("minutos",60))) if int(pe.get("minutos",60)) in mins_opts else 2)
    nivel_opts = {
        "nuevo":"Nuevo en esto",
        "iniciado":"Llevo un poco",
        "constante":"Entreno todas las semanas",
        "avanzado":"Más de 2 años",
    }
    nivel_keys = list(nivel_opts.keys())
    nivel_actual = pe.get("nivel","iniciado")
    nivel_pref = c3.selectbox("Nivel", nivel_keys, index=nivel_keys.index(nivel_actual) if nivel_actual in nivel_keys else 1, format_func=lambda x:nivel_opts[x])

    c4,c5 = st.columns(2)
    enf_opts = ["hombre","mujer"]
    enf_actual = pe.get("enfoque","hombre")
    enfoque_pref = c4.selectbox("Enfoque de rutina", enf_opts, index=enf_opts.index(enf_actual) if enf_actual in enf_opts else 0, format_func=lambda x:x.title())
    material_pref = c5.selectbox("Material", ["Gimnasio completo","Mancuernas + banco","Peso corporal"], index=0)

    if st.button("Guardar personalización", type="primary", use_container_width=True):
        current_user["tema"] = tema_new
        current_user["preferencias_ui"] = {
            "frase_diaria": show_quote,
            "resumen": show_summary,
            "acciones_rapidas": show_quick,
            "referente": show_ref,
            "biblioteca": show_lib,
            "actualizaciones": show_updates,
        }
        current_user["preferencias_entreno"] = {
            "dias": dias_pref,
            "minutos": minutos_pref,
            "nivel": nivel_pref,
            "enfoque": enfoque_pref,
            "material": material_pref,
        }
        guardar_usuarios_locales(usuarios_store)
        st.success("Personalización guardada.")
        st.rerun()

    st.markdown("### 🧪 Estado de la app")
    with st.expander("Ver diagnóstico"):
        resultados = auditar_bibliotecas()
        for nombre, ok, msg in resultados:
            st.write(("✅" if ok else "❌"), nombre, "—", msg)

        st.write("**Entrenamientos:**", len(rutinas))
        st.write("**Running:**", len(running_lib))
        st.write("**Enciclopedia:**", len(enciclopedia))
        st.write("**Ideas:**", len(frases_estoicas))

        if changelog_data.get("cambios"):
            st.markdown("**V" + str(changelog_data.get("version_actual","9.0")) + "**")
            for cambio in changelog_data.get("cambios",[]):
                st.write("•", cambio)



# ============================================================
# COLECCIONES
# ============================================================

elif pagina == "🏛️ Colecciones":
    st.subheader("🏛️ Colecciones")
    st.caption(
        "Cada idea descubierta queda guardada en tu perfil. "
        "Las frases son paráfrasis originales inspiradas en estos autores."
    )

    fmap = frases_por_id(frases_estoicas)
    descubiertas = set(current_user.get("frases_descubiertas", []))

    autores = {}
    for frase in frases_estoicas:
        autores.setdefault(frase.get("autor", "Autor"), []).append(frase)

    for autor, items in autores.items():
        conseguidas = [f for f in items if f.get("id") in descubiertas]
        pct = int(round(100 * len(conseguidas) / len(items))) if items else 0

        st.markdown(f"### {autor}")
        st.progress(pct)
        st.write(f"**{len(conseguidas)} / {len(items)}** descubiertas")

        hitos = []
        if len(conseguidas) >= 3:
            hitos.append("🥉 3")
        if len(conseguidas) >= 10:
            hitos.append("🥈 10")
        if len(conseguidas) >= len(items):
            hitos.append("👑 Colección completa")

        if hitos:
            st.markdown(" ".join(f'<span class="fp-badge">{h}</span>' for h in hitos), unsafe_allow_html=True)

        with st.expander("Ver colección"):
            if not conseguidas:
                st.caption("Todavía no has descubierto ninguna.")
            else:
                for f in conseguidas:
                    st.markdown(f"**“{f.get('texto')}”**")
                    st.caption(f"{f.get('autor')} · {f.get('etiqueta', 'Paráfrasis')}")
                    st.divider()



# ============================================================
# REFERENTES
# ============================================================

elif pagina == "⭐ Referentes":
    st.subheader("⭐ Personas en las que inspirarse")
    st.caption(
        "Historias reales, contexto y lecciones prácticas. "
        "Las lecciones y 'idea clave' son redacción propia de FitPragmatic; "
        "solo lo marcado como cita verificada se presenta como cita textual."
    )

    if not referentes:
        st.info("Todavía no hay referentes cargados.")
    else:
        categorias_ref = ["Todos"] + sorted({r.get("categoria", "Otros") for r in referentes})
        ambitos_ref = ["Todos"] + sorted({r.get("ambito", "Otros") for r in referentes})

        c1, c2, c3 = st.columns([2, 1, 1])
        q_ref = c1.text_input(
            "Buscar referente",
            placeholder="Ej.: Nadal, Goggins, resiliencia...",
            key="buscar_referente",
        )
        cat_ref = c2.selectbox("Categoría", categorias_ref, key="cat_ref")
        amb_ref = c3.selectbox("Ámbito", ambitos_ref, key="amb_ref")

        qn = normalizar(q_ref)
        filtrados = []

        for ref in referentes:
            texto = " ".join([
                ref.get("nombre", ""),
                ref.get("categoria", ""),
                ref.get("ambito", ""),
                ref.get("historia", ""),
                ref.get("idea_clave", ""),
                " ".join(ref.get("lecciones", [])),
            ])
            ok_q = not qn or qn in normalizar(texto)
            ok_cat = cat_ref == "Todos" or ref.get("categoria") == cat_ref
            ok_amb = amb_ref == "Todos" or ref.get("ambito") == amb_ref
            if ok_q and ok_cat and ok_amb:
                filtrados.append(ref)

        st.caption(f"{len(filtrados)} referente(s)")

        for ref in filtrados:
            with st.expander(f"⭐ {ref.get('nombre')} · {ref.get('categoria')}"):
                st.markdown(f"**Ámbito:** {ref.get('ambito', '—')}")
                st.markdown("#### Historia")
                st.write(ref.get("historia", ""))

                st.markdown("#### Qué puedes sacar de aquí")
                for leccion in ref.get("lecciones", []):
                    st.write("•", leccion)

                st.markdown(
                    f"""
                    <div class="fp-card">
                        <strong>Idea FitPragmatic</strong><br>
                        {ref.get('idea_clave', '')}
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

                if ref.get("cita_verificada"):
                    st.markdown("#### Cita breve verificada")
                    st.write(f'“{ref.get("cita_verificada")}”')
                    st.caption(ref.get("nombre", ""))

                if ref.get("fuente"):
                    st.caption("Fuente de la historia: " + ref.get("fuente", ""))




# ============================================================
# ENCICLOPEDIA
# ============================================================

elif pagina == "📖 Enciclopedia":
    st.markdown(
        """
        <div class="fp-section-hero">
            <h2>📖 Enciclopedia FitPragmatic</h2>
            <p>Del RIR al mal humor; de las agujetas a la soledad. Conceptos explicados sin postureo.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if not enciclopedia:
        st.info("Todavía no hay términos cargados.")
    else:
        categorias = ["Todas"] + sorted({e.get("categoria", "Otros") for e in enciclopedia})
        c1, c2 = st.columns([2,1])
        q = c1.text_input("Buscar término", placeholder="Ej.: dolor de rodilla, humor, Z2, alcohol...")
        cat = c2.selectbox("Categoría", categorias)

        qn = normalizar(q)
        filtradas = []
        for e in enciclopedia:
            texto = " ".join([
                e.get("termino",""),
                e.get("definicion",""),
                e.get("por_que_importa",""),
                e.get("que_hacer",""),
                " ".join(e.get("tags", [])),
            ])
            if (not qn or qn in normalizar(texto)) and (cat == "Todas" or e.get("categoria") == cat):
                filtradas.append(e)

        st.caption(f"{len(filtradas)} de {len(enciclopedia)} términos")

        for e in filtradas:
            with st.expander(f"{e.get('termino')} · {e.get('categoria')}"):
                st.markdown("**Qué es**")
                st.write(e.get("definicion",""))
                st.markdown("**Por qué importa**")
                st.write(e.get("por_que_importa",""))
                st.markdown("**Qué hacer en la práctica**")
                st.write(e.get("que_hacer",""))
                if e.get("alerta"):
                    st.warning("⚠️ " + e.get("alerta"))
                if e.get("fuente_orientativa"):
                    st.caption("Base orientativa: " + e.get("fuente_orientativa"))

        st.info(
            "La enciclopedia es educativa y no diagnostica. "
            "Si un síntoma es intenso, nuevo, persistente o viene con señales de alarma, busca valoración profesional."
        )


# ============================================================
# MENTE & SOCIEDAD
# ============================================================

elif pagina == "🧠 Mente & sociedad":
    manifiesto = sociedad_data.get("manifiesto", {})
    st.markdown(
        f"""
        <div class="fp-manifesto">
            <div style="font-size:.78rem;font-weight:900;letter-spacing:.14em;opacity:.72;">FILOSOFÍA FITPRAGMATIC</div>
            <div class="fp-manifesto-title">{manifiesto.get('titulo','Mens sana in corpore sano')}</div>
            <div style="font-size:1.05rem;margin-top:.3rem;opacity:.9;">
                {manifiesto.get('subtitulo','')}
            </div>
            <div style="margin-top:1rem;line-height:1.7;">
                {manifiesto.get('texto','')}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    pilares = manifiesto.get("pilares", [])
    if pilares:
        st.markdown(
            "".join(f'<span class="fp-badge">{x}</span>' for x in pilares),
            unsafe_allow_html=True,
        )

    tab_art, tab_ref = st.tabs(["Ensayos breves", "Reflexiones"])

    with tab_art:
        articulos = sociedad_data.get("articulos", [])
        cats = ["Todas"] + sorted({a.get("categoria","Otros") for a in articulos})
        cat_soc = st.selectbox("Filtrar", cats, key="soc_cat")
        for art in articulos:
            if cat_soc != "Todas" and art.get("categoria") != cat_soc:
                continue
            with st.expander(art.get("titulo","Artículo")):
                st.caption(art.get("categoria",""))
                st.write(art.get("tesis",""))
                if art.get("practica"):
                    st.markdown("**Aplicación práctica**")
                    for x in art.get("practica", []):
                        st.write("•", x)
                if art.get("fuentes"):
                    st.caption("Fuentes base: " + " · ".join(art.get("fuentes", [])))

    with tab_ref:
        for ref in sociedad_data.get("reflexiones", []):
            st.markdown(
                f"""
                <div class="fp-card">
                    <strong>{ref.get('autor')}</strong><br>
                    <span class="fp-muted">{ref.get('tipo')}</span><br><br>
                    “{ref.get('texto')}”
                </div>
                """,
                unsafe_allow_html=True,
            )

        st.info(
            "Estas reflexiones se muestran como paráfrasis FitPragmatic salvo que una ficha diga expresamente que es una cita verificada."
        )


# ============================================================
# FORO
# ============================================================

elif pagina == "💬 Foro":
    st.markdown(
        """
        <div class="fp-section-hero">
            <h2>💬 Foro FitPragmatic</h2>
            <p>Debate ideas, no ataques personas. Un foro para discutir salud, disciplina, valores y sociedad.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.warning(
        "Esta V8 usa un foro LOCAL de prueba: funciona entre los perfiles guardados en este ordenador. "
        "Para un foro público real necesitaremos base de datos, cuentas y moderación."
    )

    st.markdown("**Reglas:** sin amenazas, acoso, datos privados, spam ni ataques por sexo, orientación, origen, religión o familia. "
                "Se pueden defender posturas fuertes, pero con argumentos.")

    foro = cargar_foro()

    with st.expander("➕ Proponer un tema"):
        with st.form(f"nuevo_tema_{current_uid}"):
            titulo_tema = st.text_input("Título", placeholder="Ej.: ¿Normalizamos demasiado el alcohol?")
            categoria_tema = st.selectbox(
                "Categoría",
                ["Entrenamiento", "Nutrición", "Mente", "Sociedad y valores", "Relaciones", "Filosofía", "Otro"]
            )
            cuerpo_tema = st.text_area(
                "Planteamiento",
                placeholder="Explica qué quieres debatir y por qué.",
                max_chars=1600
            )
            crear_tema = st.form_submit_button("Publicar tema", type="primary", use_container_width=True)

        if crear_tema:
            if len(titulo_tema.strip()) < 6 or len(cuerpo_tema.strip()) < 15:
                st.warning("Añade un título y un planteamiento un poco más completos.")
            else:
                foro["temas"].append({
                    "id": uuid.uuid4().hex[:12],
                    "titulo": titulo_tema.strip(),
                    "categoria": categoria_tema,
                    "autor_id": current_uid,
                    "autor_nombre": current_user.get("nombre","Usuario"),
                    "fecha": date.today().isoformat(),
                    "contenido": cuerpo_tema.strip(),
                    "votos": 0,
                    "votantes": [],
                    "comentarios": []
                })
                guardar_foro(foro)
                st.rerun()

    categorias_foro = ["Todos"] + sorted({t.get("categoria","Debate") for t in foro.get("temas",[])})
    filtro_foro = st.selectbox("Ver categoría", categorias_foro)
    temas = [
        t for t in foro.get("temas",[])
        if filtro_foro == "Todos" or t.get("categoria") == filtro_foro
    ]
    temas = sorted(temas, key=lambda x: (x.get("votos",0), x.get("fecha","")), reverse=True)

    for tema in temas:
        with st.expander(f"💬 {tema.get('titulo')} · ▲ {tema.get('votos',0)}"):
            st.caption(f"{tema.get('categoria')} · {tema.get('autor_nombre')} · {tema.get('fecha')}")
            st.write(tema.get("contenido",""))

            b1, b2 = st.columns([1,4])
            votantes = tema.setdefault("votantes", [])
            ya_voto = current_uid in votantes
            if b1.button(
                "Quitar voto" if ya_voto else "▲ Votar",
                key=f"vote_{tema.get('id')}",
                use_container_width=True
            ):
                foro = cargar_foro()
                real = next((x for x in foro["temas"] if x.get("id") == tema.get("id")), None)
                if real:
                    real.setdefault("votantes", [])
                    if current_uid in real["votantes"]:
                        real["votantes"].remove(current_uid)
                    else:
                        real["votantes"].append(current_uid)
                    real["votos"] = len(real["votantes"])
                    guardar_foro(foro)
                    st.rerun()

            st.markdown("**Comentarios**")
            for c in tema.get("comentarios", []):
                st.markdown(f"**{c.get('autor_nombre')}** · {c.get('fecha')}")
                st.write(c.get("texto",""))

            with st.form(f"comment_{tema.get('id')}"):
                comentario = st.text_area(
                    "Responder",
                    placeholder="Argumenta tu punto...",
                    max_chars=1200,
                    key=f"txt_{tema.get('id')}"
                )
                enviar = st.form_submit_button("Comentar", use_container_width=True)
            if enviar and comentario.strip():
                foro = cargar_foro()
                real = next((x for x in foro["temas"] if x.get("id") == tema.get("id")), None)
                if real:
                    real.setdefault("comentarios", []).append({
                        "id": uuid.uuid4().hex[:10],
                        "autor_id": current_uid,
                        "autor_nombre": current_user.get("nombre","Usuario"),
                        "fecha": date.today().isoformat(),
                        "texto": comentario.strip()
                    })
                    guardar_foro(foro)
                    st.rerun()


# ============================================================
# REDES RECOMENDADAS
# ============================================================

elif pagina == "📱 Redes recomendadas":
    st.markdown(
        """
        <div class="fp-section-hero">
            <h2>📱 Redes que sí merece la pena seguir</h2>
            <p>Menos ruido, más deporte, salud y fuentes oficiales.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if not redes_recomendadas:
        st.info("No hay cuentas cargadas.")
    else:
        cats = ["Todas"] + sorted({r.get("categoria","Otros") for r in redes_recomendadas})
        c1, c2 = st.columns([2,1])
        qred = c1.text_input("Buscar cuenta", placeholder="Ej.: running, salud, nutrición...")
        cred = c2.selectbox("Categoría", cats)
        qn = normalizar(qred)

        for r in redes_recomendadas:
            texto = " ".join([r.get("nombre",""), r.get("usuario",""), r.get("categoria",""), r.get("por_que","")])
            if qn and qn not in normalizar(texto):
                continue
            if cred != "Todas" and r.get("categoria") != cred:
                continue
            st.markdown(
                f"""
                <div class="fp-card">
                    <strong>{r.get('nombre')}</strong> · {r.get('usuario')}<br>
                    <span class="fp-muted">{r.get('plataforma')} · {r.get('categoria')}</span><br><br>
                    {r.get('por_que')}
                </div>
                """,
                unsafe_allow_html=True,
            )
            st.link_button(f"Abrir {r.get('usuario')}", r.get("url"), use_container_width=True)

        st.caption(
            "Las cuentas se seleccionan por ser oficiales o institucionales. "
            "La información de redes cambia con el tiempo y conviene revisar siempre la fuente original."
        )



# ============================================================
# CONSTANCIA
# ============================================================

elif pagina == "🔥 Constancia":
    st.subheader("🔥 Constancia")
    st.caption(
        "La aplicación distingue una pausa razonable de abandonar sin registrar qué ocurrió. "
        "Los días justificados pueden mantener la racha."
    )

    c1, c2, c3 = st.columns(3)
    c1.metric("Racha actual", f"{racha_actual(current_user)} días")
    c2.metric("Días activos", len(set(current_user.get("dias_activos", []))))
    c3.metric("Tarjetas amarillas", len(current_user.get("tarjetas_amarillas", [])))

    pendientes = [
        a for a in current_user.get("ausencias", [])
        if a.get("estado") == "pendiente"
    ]

    if pendientes:
        st.markdown("### Pausas pendientes")
        st.write(
            "Selecciona el motivo real. Enfermedad, lesión, viajes y compromisos ocurren; "
            "la idea es registrar la realidad, no inventar excusas."
        )

        with st.form(f"pausas_{current_uid}"):
            decisiones = {}
            for a in pendientes:
                fecha_a = a.get("fecha")
                decisiones[fecha_a] = st.selectbox(
                    f"{fecha_a}",
                    JUSTIFICACIONES,
                    key=f"just_{current_uid}_{fecha_a}",
                )

            guardar_pausas = st.form_submit_button(
                "Guardar decisiones",
                type="primary",
                use_container_width=True,
            )

        if guardar_pausas:
            for a in current_user.get("ausencias", []):
                fecha_a = a.get("fecha")
                eleccion = decisiones.get(fecha_a)
                if a.get("estado") != "pendiente" or not eleccion or eleccion == "— Selecciona —":
                    continue

                a["motivo"] = eleccion
                a["estado"] = (
                    "sin_justificar"
                    if eleccion == "Sin justificar"
                    else "justificada"
                )

            guardar_usuarios_locales(usuarios_store)
            emitir_tarjetas_si_corresponde(usuarios_store, current_uid)
            usuarios_store = cargar_usuarios_locales()
            actualizar_logros(usuarios_store, current_uid, frases_estoicas)
            st.rerun()
    else:
        st.success("No tienes pausas pendientes de revisar.")

    usuarios_store = cargar_usuarios_locales()
    current_user = usuarios_store["usuarios"][current_uid]

    tarjetas = current_user.get("tarjetas_amarillas", [])
    if tarjetas:
        st.markdown("### 🟨 Tarjetas amarillas")
        for card in reversed(tarjetas):
            st.markdown(
                f"""
                <div class="fp-yellow">
                    <b>Tarjeta amarilla</b><br>
                    {card.get('dias')} días consecutivos sin justificar
                    ({card.get('inicio')} → {card.get('fin')}).<br>
                    Penalización de juego: -{card.get('xp_penalizacion', 25)} XP.
                </div>
                """,
                unsafe_allow_html=True,
            )

    reto = current_user.get("reto_pendiente")
    if reto:
        st.markdown("### Reto para recuperar el impulso")
        st.markdown(
            f"""
            <div class="fp-safe">
                <b>{reto.get('titulo')}</b><br>
                {reto.get('texto')}<br><br>
                <b>Recompensa:</b> +{reto.get('xp_recuperable', 0)} XP
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.caption(
            "No lo completes si estás enfermo, lesionado o no te has recuperado. "
            "No se usan sprints, series duras ni volumen intenso como castigo."
        )

        c1, c2 = st.columns(2)
        if c1.button("✅ Marcar reto completado", use_container_width=True):
            if completar_reto(usuarios_store, current_uid):
                st.success("XP recuperado. Vuelve al plan normal.")
                st.rerun()

        if c2.button("🔄 Cambiar a reto no físico", use_container_width=True):
            current_user["reto_pendiente"] = {
                "id": uuid.uuid4().hex[:10],
                "titulo": "🧺 Prepara el terreno",
                "texto": (
                    "Deja preparada una comida, la ropa de entrenamiento o tu horario de mañana. "
                    "La recuperación de disciplina consiste en facilitar la siguiente buena decisión."
                ),
                "xp_recuperable": 25,
                "estado": "pendiente",
            }
            guardar_usuarios_locales(usuarios_store)
            st.rerun()


# ============================================================
# LOGROS
# ============================================================

elif pagina == "🏆 Logros":
    st.subheader("🏆 Logros y recompensas")

    nuevos = actualizar_logros(usuarios_store, current_uid, frases_estoicas)
    if nuevos:
        st.success(f"Has desbloqueado {len(nuevos)} logro(s) nuevo(s).")
        usuarios_store = cargar_usuarios_locales()
        current_user = usuarios_store["usuarios"][current_uid]

    catalogo = catalogo_logros(current_user, frases_estoicas)
    conseguidos = set(current_user.get("logros", []))

    c1, c2, c3 = st.columns(3)
    c1.metric("XP", int(current_user.get("xp", 0)))
    c2.metric("Logros", len(conseguidos))
    c3.metric("Temas", len(temas_disponibles(current_user)))

    st.markdown("### Desbloqueados")
    if not conseguidos:
        st.caption("Aún no tienes logros. Descubre tu primera frase.")
    else:
        for lid in sorted(conseguidos):
            logro = catalogo.get(lid)
            if not logro:
                continue
            st.markdown(
                f"""
                <div class="fp-card">
                    <b>{logro.get('nombre')}</b><br>
                    {logro.get('descripcion')}<br>
                    <span class="fp-xp">+{logro.get('xp', 0)} XP</span> · {logro.get('premio')}
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.markdown("### Próximos")
    bloqueados = [
        logro for lid, logro in catalogo.items()
        if lid not in conseguidos
    ]
    for logro in bloqueados[:12]:
        st.write(
            f"🔒 **{logro.get('nombre')}** — {logro.get('descripcion')} · "
            f"+{logro.get('xp', 0)} XP"
        )


# ============================================================
# APRENDE
# ============================================================

elif pagina == "🧠 Aprende":
    st.subheader("🧠 Aprende")
    tab1, tab2 = st.tabs(["¿Por qué?", "📚 Libros"])

    with tab1:
        explicaciones = aprende_data.get("explicaciones", [])
        categorias = ["Todas"] + sorted({x.get("categoria", "Otros") for x in explicaciones})
        c1, c2 = st.columns([2, 1])
        q = c1.text_input("Buscar explicación", placeholder="Ej.: Z2, proteína, descanso...")
        cat = c2.selectbox("Categoría", categorias)

        qn = normalizar(q)
        filtradas = []
        for item in explicaciones:
            texto = " ".join([
                item.get("titulo", ""),
                item.get("respuesta_corta", ""),
                item.get("explicacion", ""),
            ])
            if (not qn or qn in normalizar(texto)) and (
                cat == "Todas" or item.get("categoria") == cat
            ):
                filtradas.append(item)

        for item in filtradas:
            with st.expander(item.get("titulo", "Explicación")):
                st.markdown("**Respuesta rápida:** " + item.get("respuesta_corta", ""))
                st.write(item.get("explicacion", ""))
                st.caption(item.get("categoria", ""))

    with tab2:
        st.caption(
            "Resúmenes y aplicaciones propias de FitPragmatic; no se reproducen capítulos de los libros."
        )
        for libro in aprende_data.get("libros", []):
            with st.expander(f"{libro.get('titulo')} — {libro.get('autor')}"):
                st.write("**Qué puede aportar:** " + " · ".join(libro.get("que_aporta", [])))
                st.markdown("**Aplicación FitPragmatic:**")
                st.write(libro.get("idea_fitpragmatic", ""))
                st.caption(libro.get("categoria", ""))




# ============================================================
# QUÉ COMO HOY
# ============================================================

elif pagina == "🍽️ Qué como hoy":
    st.subheader("🍽️ ¿Qué como hoy?")
    st.caption("Recomendación local: no utiliza IA.")

    productos_catalogo = sorted(
        {p.get("nombre", "") for p in alimentos if p.get("nombre")}
        |
        {
            ingrediente_nombre(i)
            for r in recetas
            for i in r.get("ingredientes", [])
            if ingrediente_nombre(i)
        }
    )

    with st.form("form_que_como"):
        c1, c2, c3 = st.columns(3)

        with c1:
            comida = st.selectbox(
                "Comida",
                ["Cualquiera", "Desayuno", "Comida", "Cena"],
            )

        with c2:
            tiempo_max = st.slider(
                "Tiempo máximo", min_value=10, max_value=90, value=30, step=5
            )

        with c3:
            modo_barato = st.toggle("💰 Priorizar barato", value=True)

        disponibles = st.multiselect(
            "¿Qué tienes en casa?",
            productos_catalogo,
            placeholder="Selecciona tus ingredientes...",
        )

        buscar = st.form_submit_button(
            "Buscar qué preparar",
            type="primary",
            use_container_width=True,
        )

    if buscar:
        if not recetas:
            st.warning("Todavía no tienes recetas en la biblioteca.")
        elif not disponibles:
            st.warning("Selecciona al menos un ingrediente.")
        else:
            ranking = []

            for receta in recetas:
                s, cobertura, encontrados, faltantes, barato = score_receta(
                    receta,
                    disponibles,
                    objetivo,
                    comida,
                    tiempo_max,
                    modo_barato,
                )
                ranking.append(
                    {
                        "score": s,
                        "cobertura": cobertura,
                        "encontrados": encontrados,
                        "faltantes": faltantes,
                        "barato": barato,
                        "receta": receta,
                    }
                )

            ranking.sort(
                key=lambda x: (-x["score"], -x["cobertura"], len(x["faltantes"]))
            )

            st.markdown("### Mejor opción")
            top = ranking[0]

            mostrar_receta(
                top["receta"],
                prefijo="hoy_top",
                score=top["score"],
                cobertura=top["cobertura"],
                faltantes=top["faltantes"],
                barato=top["barato"],
            )

            if len(ranking) > 1:
                st.markdown("### Alternativas")
                for pos, item in enumerate(ranking[1:4], 1):
                    mostrar_receta(
                        item["receta"],
                        prefijo=f"hoy_alt_{pos}",
                        score=item["score"],
                        cobertura=item["cobertura"],
                        faltantes=item["faltantes"],
                        barato=item["barato"],
                    )

            if all(x["cobertura"] < 50 for x in ranking[:3]):
                st.info(
                    "Con la biblioteca actual no hay una coincidencia muy buena. "
                    "A medida que añadamos recetas, esta función mejorará."
                )


# ============================================================
# RECETAS
# ============================================================

elif pagina == "🥗 Recetas":
    st.subheader("🥗 Biblioteca de recetas")

    if not recetas:
        st.warning("No hay recetas cargadas.")
    else:
        c1, c2 = st.columns([2, 1])

        with c1:
            buscar = st.text_input(
                "Buscar receta o ingrediente",
                placeholder="Ej.: huevo, patata, tortilla...",
            )

        categorias = sorted(
            {r.get("categoria", "Sin categoría") for r in recetas}
        )

        with c2:
            categoria = st.selectbox("Categoría", ["Todas"] + categorias)

        f1, f2 = st.columns(2)
        solo_batch = f1.checkbox("Solo batch cooking")
        solo_favoritos = f2.checkbox("Solo favoritos")

        q = normalizar(buscar)
        filtradas = []

        for receta in recetas:
            rid = receta.get("id")
            texto = " ".join(
                [receta.get("nombre", "")]
                + [ingrediente_nombre(x) for x in receta.get("ingredientes", [])]
            )

            ok_texto = not q or q in normalizar(texto)
            ok_categoria = categoria == "Todas" or receta.get("categoria") == categoria
            ok_batch = not solo_batch or receta.get("batch_cooking") is True
            ok_fav = not solo_favoritos or rid in st.session_state.favoritos

            if ok_texto and ok_categoria and ok_batch and ok_fav:
                filtradas.append(receta)

        st.caption(f"{len(filtradas)} receta(s)")

        for i, receta in enumerate(filtradas):
            mostrar_receta(receta, prefijo=f"biblioteca_{i}")


# ============================================================
# BATCH COOKING
# ============================================================

elif pagina == "🍱 Batch cooking":
    st.subheader("🍱 Batch cooking")
    st.caption("Monta varios días de comida con las recetas marcadas para cocinar por tandas.")

    recetas_batch = [r for r in recetas if r.get("batch_cooking") is True]

    if planes_batch:
        st.markdown("### Planes guardados")
        for i, plan in enumerate(planes_batch):
            with st.expander(plan.get("nombre", f"Plan {i + 1}")):
                st.json(plan)

    if not recetas_batch:
        st.warning("Todavía no hay recetas aptas para batch cooking.")
    else:
        with st.form("batch_form"):
            c1, c2, c3 = st.columns(3)
            dias = c1.slider("Días", 3, 7, 3)
            comidas_dia = c2.selectbox("Comidas preparadas al día", [1, 2])
            personas = c3.selectbox("Personas", [1, 2, 3, 4])
            crear_plan = st.form_submit_button(
                "Crear plan",
                type="primary",
                use_container_width=True,
            )

        if crear_plan:
            total_huecos = dias * comidas_dia
            plan = []

            for i in range(total_huecos):
                receta = recetas_batch[i % len(recetas_batch)]
                plan.append(receta)

            st.session_state.ultimo_plan_batch = [
                r.get("id", r.get("nombre")) for r in plan
            ]

            st.markdown("### Tu plan")

            idx = 0
            contador_recetas = Counter()

            for d in range(1, dias + 1):
                st.markdown(f"**Día {d}**")
                for comida_n in range(1, comidas_dia + 1):
                    receta = plan[idx]
                    contador_recetas[receta.get("id", receta.get("nombre"))] += 1
                    etiqueta = "Comida" if comidas_dia == 1 else f"Comida {comida_n}"
                    st.write(f"- {etiqueta}: **{receta.get('nombre', 'Receta')}**")
                    idx += 1

            st.markdown("### Preparación por tandas")
            for rid, veces in contador_recetas.items():
                receta = next(
                    (
                        r for r in recetas_batch
                        if r.get("id", r.get("nombre")) == rid
                    ),
                    None,
                )
                if receta:
                    st.write(
                        f"**{receta.get('nombre')}** — preparar {veces * personas} ración(es)"
                    )

            if st.button("🛒 Añadir todo a la lista de compra", use_container_width=True):
                for rid, veces in contador_recetas.items():
                    receta = next(
                        (
                            r for r in recetas_batch
                            if r.get("id", r.get("nombre")) == rid
                        ),
                        None,
                    )
                    if receta:
                        agregar_receta_compra(receta, multiplicador=veces * personas)
                st.success("Plan añadido a la lista de compra.")

        st.markdown("### Recetas disponibles para batch")
        for i, receta in enumerate(recetas_batch):
            mostrar_receta(receta, prefijo=f"batch_receta_{i}")


# ============================================================
# LISTA DE COMPRA
# ============================================================

elif pagina == "🛒 Lista de compra":
    st.subheader("🛒 Lista de compra")

    if not st.session_state.lista_compra:
        st.info("Tu lista está vacía. Añade ingredientes desde una receta o desde Batch cooking.")
    else:
        agrupado = defaultdict(list)

        for item in st.session_state.lista_compra:
            agrupado[normalizar(item["ingrediente"])].append(item)

        st.caption(f"{len(agrupado)} ingrediente(s) distinto(s)")

        for key in sorted(agrupado):
            items = agrupado[key]
            nombre = items[0]["ingrediente"]

            detalles = []
            for item in items:
                cantidad = item.get("cantidad") or "cantidad por definir"
                mult = item.get("multiplicador", 1)
                receta_origen = item.get("receta", "")
                detalles.append(
                    f"{cantidad}" +
                    (f" × {mult}" if mult != 1 else "") +
                    (f" · {receta_origen}" if receta_origen else "")
                )

            st.markdown(f"**{nombre}**")
            for detalle in detalles:
                st.caption("• " + detalle)

        texto = texto_lista_compra()

        st.download_button(
            "⬇️ Descargar lista .txt",
            data=texto,
            file_name="lista_compra_fitpragmatic.txt",
            mime="text/plain",
            use_container_width=True,
        )

        if st.button("🗑️ Vaciar lista", use_container_width=True):
            st.session_state.lista_compra = []
            st.rerun()


# ============================================================
# ALIMENTOS
# ============================================================

elif pagina == "🧺 Alimentos":
    st.subheader("🧺 Biblioteca de alimentos")

    if not alimentos:
        st.warning("No hay alimentos cargados.")
    else:
        categorias = sorted(
            {p.get("categoria", "Sin categoría") for p in alimentos}
        )
        tags = sorted(
            {tag for p in alimentos for tag in p.get("tags", [])}
        )

        c1, c2, c3 = st.columns([2, 1, 1])

        buscar = c1.text_input(
            "Buscar alimento",
            placeholder="Ej.: pollo, avena, yogur...",
        )
        categoria = c2.selectbox("Categoría", ["Todas"] + categorias)
        tag = c3.selectbox("Tipo", ["Todos"] + tags)

        q = normalizar(buscar)
        filtrados = []

        for producto in alimentos:
            ok_q = not q or q in normalizar(producto.get("nombre", ""))
            ok_cat = categoria == "Todas" or producto.get("categoria") == categoria
            ok_tag = tag == "Todos" or tag in producto.get("tags", [])

            if ok_q and ok_cat and ok_tag:
                filtrados.append(producto)

        st.caption(f"{len(filtrados)} producto(s)")

        for producto in filtrados:
            with st.expander(producto.get("nombre", "Producto")):
                st.caption(producto.get("categoria", ""))

                tags_producto = producto.get("tags", [])
                if tags_producto:
                    chips = "".join(
                        f'<span class="fp-chip">{x}</span>' for x in tags_producto
                    )
                    st.markdown(chips, unsafe_allow_html=True)

                cols = st.columns(3)
                kcal = producto.get("kcal_100g")
                prot = producto.get("proteina_100g")
                precio = producto.get("precio_aprox")

                cols[0].metric("kcal / 100 g", kcal if kcal is not None else "Pendiente")
                cols[1].metric("Proteína / 100 g", f"{prot} g" if prot is not None else "Pendiente")
                cols[2].metric("Precio", precio if precio is not None else "Pendiente")

                if producto.get("notas"):
                    st.write(producto["notas"])


# ============================================================
# ENTRENAMIENTOS
# ============================================================

elif pagina == "🏋️ Entrenamientos":
    st.subheader("🏋️ Entrenamientos")
    st.caption("Gimnasio, híbrido tipo HYROX y running en una sola sección.")

    tab_gym, tab_hybrid, tab_run = st.tabs(
        ["🏋️ Gimnasio", "🔥 Híbrido / HYROX", "🏃 Running"]
    )

    # --------------------------------------------------------
    # GIMNASIO
    # --------------------------------------------------------
    with tab_gym:
        st.markdown("### Rutinas de gimnasio")

        c1, c2, c3 = st.columns(3)
        genero_sel = c1.selectbox(
            "Enfoque",
            ["Todos", "Hombre", "Mujer"],
            key="gym_genero"
        )
        nivel_sel = c2.selectbox(
            "Nivel",
            ["Todos", "Nuevo en esto", "Llevo un poco", "Entreno todas las semanas", "Llevo más de 2 años"],
            key="gym_nivel"
        )
        objetivo_sel = c3.selectbox(
            "Objetivo",
            ["Todos", "Ganar masa muscular", "Definición", "Aumentar fuerza"],
            key="gym_obj"
        )
        estructuras = ["Todas"] + sorted({r.get("estructura","Sin estructura") for r in rutinas})
        estructura_sel = st.selectbox("Estructura", estructuras, key="gym_struct")

        mapa_nivel = {
            "Nuevo en esto": "nuevo",
            "Llevo un poco": "iniciado",
            "Entreno todas las semanas": "constante",
            "Llevo más de 2 años": "avanzado",
        }
        mapa_obj = {
            "Ganar masa muscular": "masa_muscular",
            "Definición": "definicion",
            "Aumentar fuerza": "fuerza",
        }

        filtradas = []
        for r in rutinas:
            ok_genero = genero_sel == "Todos" or r.get("genero_enfoque") == genero_sel.lower()
            ok_nivel = nivel_sel == "Todos" or r.get("nivel") == mapa_nivel[nivel_sel]
            ok_obj = objetivo_sel == "Todos" or r.get("objetivo") == mapa_obj[objetivo_sel]
            ok_struct = estructura_sel == "Todas" or r.get("estructura","Sin estructura") == estructura_sel
            if ok_genero and ok_nivel and ok_obj and ok_struct:
                filtradas.append(r)

        st.caption(f"{len(filtradas)} rutina(s)")

        for rutina in filtradas:
            with st.expander(rutina.get("nombre", "Rutina")):
                info = st.columns(4)
                info[0].metric("Días", rutina.get("dias_semana", "—"))
                info[1].metric("Duración", rutina.get("duracion_sesion", "—"))
                info[2].metric("Nivel", rutina.get("nivel", "—"))
                info[3].metric("Objetivo", str(rutina.get("objetivo", "—")).replace("_", " ").title())

                if rutina.get("nota_objetivo"):
                    st.info(rutina["nota_objetivo"])

                for dia in rutina.get("dias", []):
                    st.markdown(f"#### Día {dia.get('dia')}: {dia.get('nombre')}")
                    for ejercicio in dia.get("ejercicios", []):
                        st.write(
                            f"**{ejercicio.get('nombre')}** — "
                            f"{ejercicio.get('series')} × {ejercicio.get('repeticiones')} · "
                            f"descanso {ejercicio.get('descanso')} · RIR {ejercicio.get('rir')}"
                        )
                    if dia.get("finisher_opcional"):
                        st.caption("Finisher opcional: " + dia["finisher_opcional"])

                st.markdown("**Progresión:** " + rutina.get("progresion", ""))

        if genero_sel in ("Todos", "Mujer") and especializaciones:
            st.markdown("### 🍑 Especialización de glúteos")
            st.caption("Opcional. Puede sustituir el día de pierna o añadirse solo si la recuperación lo permite.")
            for esp in especializaciones:
                if nivel_sel != "Todos" and esp.get("nivel") != mapa_nivel[nivel_sel]:
                    continue
                with st.expander(esp.get("nombre", "Glúteos")):
                    for ejercicio in esp.get("ejercicios", []):
                        st.write(
                            f"**{ejercicio.get('nombre')}** — "
                            f"{ejercicio.get('series')} × {ejercicio.get('repeticiones')} · "
                            f"descanso {ejercicio.get('descanso')} · RIR {ejercicio.get('rir')}"
                        )

    # --------------------------------------------------------
    # HÍBRIDO / HYROX
    # --------------------------------------------------------
    with tab_hybrid:
        st.markdown("### Híbrido tipo HYROX")

        c1, c2 = st.columns(2)
        h_genero = c1.selectbox("Categoría de referencia", ["Mujer", "Hombre"], key="hy_gender")
        h_nivel = c2.selectbox(
            "Nivel",
            ["Nuevo en esto", "Llevo un poco", "Entreno todas las semanas", "Llevo más de 2 años"],
            key="hy_level"
        )

        objetivo_nivel = mapa_nivel[h_nivel]
        opciones = [
            r for r in rutinas_hibridas
            if r.get("genero_enfoque") == h_genero.lower()
            and r.get("nivel") == objetivo_nivel
        ]

        if opciones:
            r = opciones[0]
            st.markdown(f"## {r.get('nombre')}")
            st.write(f"**Sesiones/semana:** {r.get('sesiones_semana')} · **Bloque:** {r.get('bloque_recomendado')}")

            with st.expander("Referencia de pesos Open"):
                for k, v in r.get("referencia_open_actual", {}).items():
                    st.write(f"**{k.replace('_', ' ').title()}:** {v}")
                st.caption(r.get("nota_sled", ""))

            for ses in r.get("sesiones", []):
                with st.expander(ses.get("nombre", "Sesión")):
                    for bloque in ses.get("bloques", []):
                        st.write("•", bloque)
                    if ses.get("intensidad"):
                        st.caption(ses["intensidad"])
                    if ses.get("opcional"):
                        st.caption(str(ses["opcional"]))

            st.info(r.get("progresion", ""))
        else:
            st.warning("No hay una rutina híbrida para ese filtro.")

    # --------------------------------------------------------
    # RUNNING
    # --------------------------------------------------------
    with tab_run:
        st.markdown("### Running")
        st.caption("El ritmo se adapta a tu nivel individual; por eso estas sesiones son unisex.")

        c1, c2 = st.columns(2)
        r_nivel = c1.selectbox(
            "Nivel",
            ["Nuevo en esto", "Llevo un poco", "Entreno todas las semanas", "Llevo más de 2 años"],
            key="run_level"
        )
        tipos_disp = sorted({x.get("tipo") for x in running_lib if x.get("tipo")})
        nombres_tipo = {
            "z2": "Z2", "series": "Series", "long_run": "Long run",
            "tempo": "Tempo", "cuestas": "Cuestas",
            "recuperacion": "Recuperación", "progresivo": "Progresivo"
        }
        opciones_tipo = ["Todos"] + tipos_disp
        r_tipo = c2.selectbox(
            "Tipo de entrenamiento",
            opciones_tipo,
            format_func=lambda x: "Todos" if x == "Todos" else nombres_tipo.get(x, x.replace("_"," ").title()),
            key="run_type"
        )

        nivel_cod = mapa_nivel[r_nivel]

        runs = [
            x for x in running_lib
            if x.get("nivel") == nivel_cod
            and (r_tipo == "Todos" or x.get("tipo") == r_tipo)
        ]

        for run in runs:
            with st.expander(run.get("nombre", "Running"), expanded=True):
                if run.get("calentamiento"):
                    st.write("**Calentamiento:**", run["calentamiento"])
                st.write("**Sesión:**", run.get("sesion", "—"))
                if run.get("intensidad"):
                    st.write("**Intensidad:**", run["intensidad"])
                if run.get("vuelta_calma"):
                    st.write("**Vuelta a la calma:**", run["vuelta_calma"])
                if run.get("frecuencia_semanal_orientativa"):
                    st.caption("Frecuencia orientativa: " + run["frecuencia_semanal_orientativa"])
                if run.get("progresion"):
                    st.caption("Progresión: " + run["progresion"])


# ============================================================
# PROGRESO
# ============================================================

elif pagina == "📈 Progreso":
    st.subheader("📈 Progreso")

    with st.form("nuevo_peso"):
        c1, c2 = st.columns(2)
        fecha_peso = c1.date_input("Fecha", value=date.today())
        nuevo_peso = c2.number_input(
            "Peso (kg)",
            min_value=30.0,
            max_value=300.0,
            value=float(peso),
            step=0.1,
        )
        guardar_peso = st.form_submit_button(
            "Guardar peso",
            type="primary",
            use_container_width=True,
        )

    if guardar_peso:
        entrada = {
            "fecha": fecha_peso.isoformat(),
            "peso_kg": float(nuevo_peso),
        }

        # Si ya existe esa fecha, la actualiza.
        existentes = [
            x for x in progreso_raw["peso"]
            if x.get("fecha") != entrada["fecha"]
        ]
        existentes.append(entrada)
        existentes.sort(key=lambda x: x.get("fecha", ""))

        progreso_raw["peso"] = existentes
        guardar_json("progreso.json", progreso_raw)
        st.success("Peso guardado.")
        st.rerun()

    pesos = progreso_raw.get("peso", [])

    if pesos:
        df = pd.DataFrame(pesos)
        df["fecha"] = pd.to_datetime(df["fecha"])
        df = df.sort_values("fecha")

        c1, c2, c3 = st.columns(3)
        actual = float(df.iloc[-1]["peso_kg"])
        inicial = float(df.iloc[0]["peso_kg"])
        cambio = actual - inicial

        c1.metric("Último peso", f"{actual:.1f} kg")
        c2.metric("Primer registro", f"{inicial:.1f} kg")
        c3.metric("Cambio", f"{cambio:+.1f} kg")

        st.line_chart(df.set_index("fecha")["peso_kg"])

        with st.expander("Ver registros"):
            st.dataframe(
                df.rename(columns={"fecha": "Fecha", "peso_kg": "Peso (kg)"}),
                use_container_width=True,
                hide_index=True,
            )
    else:
        st.info("Guarda tu primer peso para empezar a ver la evolución.")

    # Resumen del historial deportivo
    km_running = 0.0
    metros_natacion = 0
    prs = defaultdict(float)

    for sesion in sesiones:
        for act in sesion.get("actividades", []):
            nombre_act = normalizar(act.get("actividad", ""))
            if "carrera" in nombre_act:
                km_running += float(act.get("distancia_km", 0) or 0)
            if "natacion" in nombre_act:
                metros_natacion += int(act.get("distancia_m", 0) or 0)

        for ejercicio in sesion.get("ejercicios", []):
            nombre_e = ejercicio.get("nombre", "Ejercicio")
            series = ejercicio.get("series", [])
            if isinstance(series, list):
                for serie in series:
                    pesos_posibles = [
                        serie.get("peso_kg"),
                        serie.get("peso_kg_por_lado"),
                        serie.get("peso_kg_por_mancuerna"),
                    ]
                    for p in pesos_posibles:
                        if isinstance(p, (int, float)):
                            prs[nombre_e] = max(prs[nombre_e], float(p))

    st.markdown("### Resumen deportivo")
    m1, m2, m3 = st.columns(3)
    m1.metric("Sesiones registradas", len(sesiones))
    m2.metric("Running acumulado", f"{km_running:.2f} km")
    m3.metric("Natación acumulada", f"{metros_natacion} m")

    if prs:
        with st.expander("Mejores cargas registradas"):
            for nombre_e, carga in sorted(prs.items()):
                st.write(f"**{nombre_e}:** {carga:g} kg")


# ============================================================
# REGISTRO
# ============================================================

elif pagina == "📊 Registro":
    st.subheader("📊 Registro de entrenamientos")

    st.markdown("### Añadir sesión")
    with st.form("nueva_sesion"):
        c1, c2 = st.columns(2)
        fecha_sesion = c1.date_input("Fecha de la sesión", value=date.today())
        tipo_sesion = c2.selectbox(
            "Tipo",
            ["fuerza", "running", "natacion", "cardio", "mixto", "otro"],
        )
        titulo = st.text_input(
            "Título",
            placeholder="Ej.: Pierna + core",
        )
        notas = st.text_area(
            "Qué hiciste",
            placeholder=(
                "Ej.: prensa 3x12 65 kg, sentadilla 3x8 40 kg..."
            ),
        )

        guardar_sesion = st.form_submit_button(
            "Guardar entrenamiento",
            type="primary",
            use_container_width=True,
        )

    if guardar_sesion:
        ruta = encontrar_archivo("registro_entrenamientos.json")

        if ruta.exists():
            with open(ruta, "r", encoding="utf-8") as f:
                registro_completo = json.load(f)
        else:
            registro_completo = {
                "nombre_biblioteca": "FitPragmatic - Registro de entrenamientos",
                "version": 1,
                "sesiones": [],
            }

        if not isinstance(registro_completo, dict):
            registro_completo = {"version": 1, "sesiones": []}

        registro_completo.setdefault("sesiones", [])

        registro_completo["sesiones"].append(
            {
                "fecha": fecha_sesion.isoformat(),
                "tipo": tipo_sesion,
                "titulo": titulo.strip() or tipo_sesion.title(),
                "notas": notas.strip(),
            }
        )

        guardar_json("registro_entrenamientos.json", registro_completo)
        st.success("Entrenamiento guardado.")
        st.rerun()

    st.markdown("### Historial")

    if not sesiones:
        st.info("Todavía no hay entrenamientos registrados.")
    else:
        sesiones_ordenadas = sorted(
            sesiones,
            key=lambda x: x.get("fecha", ""),
            reverse=True,
        )

        for sesion in sesiones_ordenadas:
            fecha_s = sesion.get("fecha", "Sin fecha")
            titulo_s = sesion.get("titulo", sesion.get("tipo", "Sesión"))

            with st.expander(f"{fecha_s} · {titulo_s}"):
                for act in sesion.get("actividades", []):
                    actividad = normalizar(act.get("actividad", ""))

                    if "natacion" in actividad:
                        st.write(f"🏊 **Natación:** {act.get('distancia_m', '—')} m")
                    elif "carrera" in actividad:
                        st.write(
                            f"🏃 **Carrera:** {act.get('distancia_km', '—')} km "
                            f"· {act.get('ritmo_min_km', '—')} min/km"
                        )
                    else:
                        st.write(act)

                for ejercicio in sesion.get("ejercicios", []):
                    st.markdown(f"**{ejercicio.get('nombre', 'Ejercicio')}**")
                    series = ejercicio.get("series")

                    if isinstance(series, list):
                        textos = [
                            f"{i}. {formato_serie(serie)}"
                            for i, serie in enumerate(series, 1)
                        ]
                        st.write(" | ".join(textos))
                    elif isinstance(series, int):
                        dur = ejercicio.get("duracion_por_serie", "")
                        st.write(
                            f"{series} series" + (f" · {dur}" if dur else "")
                        )

                    if ejercicio.get("notas"):
                        st.caption(ejercicio["notas"])

                if sesion.get("notas"):
                    st.write(sesion["notas"])


# ============================================================
# PIE
# ============================================================

st.divider()
st.caption(
    "FitPragmatic V9 · Mens sana in corpore sano · Constancia > perfección. Orientación general de salud, nutrición y entrenamiento. "
    "Las cifras nutricionales son aproximadas cuando estén disponibles. "
    "Los perfiles de esta V5 son locales y no equivalen a cuentas online seguras. "
    "No sustituye atención médica o nutricional individualizada."
)
