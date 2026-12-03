# -*- coding: utf-8 -*-
"""
LOLA DECO STUDIO
================
Portal web empresarial profesional (Streamlit + Pandas + Plotly) para un
estudio de **diseño, ambientación y decoración de eventos e interiores**.

Problemática que resuelve:
    No se controla adecuadamente el presupuesto de materiales, el tiempo de
    montaje en sitio ni la disponibilidad del inventario decorativo por cada
    proyecto asignado. Este portal centraliza, por proyecto, el presupuesto,
    el costo de materiales, las horas de montaje, el costo total, la utilidad
    neta y el margen de rentabilidad, con alertas y reportes.

Seis módulos conectados (menú lateral):
    1. Inicio      -> empresa, problema, objetivo.
    2. Dashboard   -> 4 indicadores calculados, 2 gráficos interactivos, alertas.
    3. Registros   -> crear, consultar, buscar, filtrar, editar, eliminar (confirmación).
    4. Operaciones -> registrar avance y consumo; actualizar estado.
    5. Reportes    -> tabla filtrable, estadísticas, exportación CSV.
    6. Acerca de   -> autor/alias, tecnologías, asistencia de IA, limitaciones.

Datos:
    * 100 % FICTICIOS (mínimo 8 registros de ejemplo).
    * Se guardan ÚNICAMENTE en `st.session_state` durante la sesión.
    * NO son permanentes y NO se comparten entre usuarios.
    * Sin base de datos externa, sin modelos locales, sin Docker, sin JavaScript,
      sin claves API, sin servicios de pago.

Punto de entrada en la raíz del proyecto:
    streamlit run app.py

Arquitectura pedagógica (Python puro + Streamlit):
    * Constantes claras, variables con nombres descriptivos.
    * Tipos: `str`, `int`, `float`, `bool`, listas y diccionarios.
    * Funciones sencillas y PURAS (no dependen de Streamlit) -> testeables.
    * Validaciones: campos vacíos, identificadores duplicados, rangos,
      divisiones por cero, operaciones inconsistentes, lista vacía.
    * Operación inválida se RECHAZA sin modificar los datos.
    * Formularios (`st.form`) con claves de widgets únicas.
    * Comentarios en español que explican los procesos importantes.

Etapas de construcción (se conserva lo que funciona en cada etapa):
    ETAPA 1: navegación + datos de ejemplo.
    ETAPA 2: módulo Registros (CRUD + validación).
    ETAPA 3: módulo Operaciones (cálculos + validación + recálculo).
    ETAPA 4: módulo Dashboard (indicadores + gráficos + alertas).
    ETAPA 5: módulo Reportes (filtros + estadísticas + CSV).
"""
from __future__ import annotations

import html
import math
from copy import deepcopy
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any

import pandas as pd
import plotly.express as px
import streamlit as st

# ----------------------------------------------------------------------------
# CONSTANTES GENERALES (datos del negocio; todo es ficticio)
# ----------------------------------------------------------------------------
NOMBRE_PORTAL = "LOLA DECO STUDIO"
ESLOGAN = "Diseño, ambientación y decoración de eventos e interiores"
TIPO_EMPRESA = (
    "Estudio de diseño, ambientación y decoración de eventos e interiores"
)
AUTOR_ALIAS = "Lola Deco Studio (alias ficticio de un proyecto académico)"

PROBLEMATICA = (
    "No se controla adecuadamente el presupuesto de materiales, el tiempo de "
    "montaje en sitio ni la disponibilidad del inventario decorativo por cada "
    "proyecto asignado."
)
OBJETIVO = (
    "Centralizar, por cada proyecto, el control del presupuesto de materiales, "
    "el tiempo de montaje en sitio y la disponibilidad del inventario "
    "decorativo, calculando automáticamente el costo total, la utilidad neta y "
    "el margen de rentabilidad, con alertas y reportes para tomar decisiones "
    "con datos claros de la sesión."
)

# Menú lateral (seis módulos conectados)
PAGINAS = [
    "Inicio",
    "Dashboard",
    "Registros",
    "Operaciones",
    "Reportes",
    "Acerca de",
]

# Líneas de servicio (campo 'linea_servicio'; enum cerrado)
LINEAS_SERVICIO = [
    "Eventos Sociales",
    "Eventos Corporativos",
    "Diseño de Interiores",
]

# Estados del proyecto (campo 'estado'; enum cerrado)
ESTADOS = ["En diseño", "En montaje", "Finalizado"]
# Estados hacia los que permite avanzar el proceso "Actualizar estado"
ESTADOS_ACTUALIZABLES = ["En montaje", "Finalizado"]

# Moneda FICTICIA (no hay pagos, ni conversión, ni datos sensibles)
MONEDA = "$"
MONEDA_CODIGO = "COP"

# Costo por hora de montaje en sitio (valor ficticio, ajustable en sesión).
# Operación: costo_total = costo_materiales + costo_por_hora * horas_estimadas
COSTO_HORA_MONTAJE_DEFAULT = 45.0

# Umbral de alerta de rentabilidad (%): por debajo se avisa.
UMBRAL_MARGEN_ALERTA = 20.0

# Rangos de validación (números enteros y decimales)
METROS_MAX = 1_000_000.0          # float m²
HORAS_MAX = 100_000               # int horas de montaje
MONTO_MAX = 1_000_000_000.0       # float moneda ficticia
AVANCE_MIN = 0                    # int % avance
AVANCE_MAX = 100                  # int % avance
CONSUMO_MAX = MONTO_MAX           # float consumo adicional de materiales
CODIGO_MAX_LEN = 40               # int longitud máxima del código
TEXTO_MAX_LEN = 200               # int longitud máxima de textos

# Claves de `st.session_state`
CLAVE_REGISTROS = "proyectos"                 # list[dict] de proyectos
CLAVE_COSTO_HORA = "costo_por_hora_montaje"   # float
CLAVE_MENU = "menu_navegacion"                # str

# Paleta de colores coherente y CÁLIDA: terracota + espresso + ámbar sobre crema
# Combina con logo_usuario.png (fondo crema #FBF4EC, terracota #C2553F, ámbar #E0A458).
COLOR_PRIMARIO = "#C2553F"     # terracota/arcilla cálida
COLOR_SECUNDARIO = "#7A4E3A"   # espresso/canela
COLOR_ACENTO = "#E0A458"       # ámbar/dorado cálido
COLOR_FONDO = "#FBF4EC"        # crema cálida (igual que fondo del logo)
COLOR_TARJETA = "#FFFFFF"
COLOR_TEXTO = "#3A2E28"        # marrón oscuro cálido (no negro puro)
COLOR_ERROR = "#B3261E"
COLOR_EXITO = "#1E7F4F"

# Logo proporcionado por el usuario, copiado DENTRO del proyecto (no hay servicios externos)
RUTA_LOGO_USUARIO = Path(__file__).with_name("logo_usuario.png")

# Campos base requeridos por el usuario (los cinco datos/variables del proyecto
# se mapean a estos nueve campos; 'avance_pct' es un dato de sesión extra).
CAMPOS_PROYECTO = [
    "codigo",                  # str  : identificador único del proyecto
    "nombre_cliente",          # str  : nombre del cliente o del evento
    "linea_servicio",          # str  : Eventos Sociales / Corporativos / Diseño de Interiores
    "fecha_montaje",           # str  : fecha del montaje AAAA-MM-DD
    "metros_cuadrados",        # float: metros cuadrados a intervenir (m²)
    "horas_estimadas_montaje", # int   : horas estimadas de montaje en sitio
    "costo_materiales",        # float: costo de materiales e insumos
    "presupuesto_cobrado",     # float: presupuesto cobrado al cliente
    "estado",                  # str  : En diseño / En montaje / Finalizado
    "avance_pct",              # int  : % de avance (extra de sesión, no inventado)
]

COLUMNAS_BASE = list(CAMPOS_PROYECTO)
COLUMNAS_CALCULADAS = [
    "costo_mano_obra",        # float: costo_por_hora * horas_estimadas
    "costo_total",            # float: materiales + mano de obra
    "utilidad_neta",          # float: presupuesto_cobrado - costo_total
    "margen_rentabilidad",    # float: utilidad / presupuesto * 100 (0 si presupuesto==0)
]
COLUMNAS_TABLA = COLUMNAS_BASE + COLUMNAS_CALCULADAS

# ----------------------------------------------------------------------------
# DATOS DE EJEMPLO (100 % ficticios; mínimo 8 registros adecuados al tema)
# No contienen datos sensibles. Se copian profundamente al iniciar la sesión.
# ----------------------------------------------------------------------------
PROYECTOS_EJEMPLO: list[dict[str, Any]] = [
    {
        "codigo": "LDS-001",
        "nombre_cliente": "Boda Martínez – Jardín secreto",
        "linea_servicio": "Eventos Sociales",
        "fecha_montaje": "2026-12-14",
        "metros_cuadrados": 180.0,
        "horas_estimadas_montaje": 10,
        "costo_materiales": 1_250_000.0,
        "presupuesto_cobrado": 3_200_000.0,
        "estado": "En montaje",
        "avance_pct": 45,
    },
    {
        "codigo": "LDS-002",
        "nombre_cliente": "Congreso Innovación 2026 – Hotel Central",
        "linea_servicio": "Eventos Corporativos",
        "fecha_montaje": "2026-12-20",
        "metros_cuadrados": 420.0,
        "horas_estimadas_montaje": 24,
        "costo_materiales": 2_400_000.0,
        "presupuesto_cobrado": 6_800_000.0,
        "estado": "En diseño",
        "avance_pct": 15,
    },
    {
        "codigo": "LDS-003",
        "nombre_cliente": "Renovación sala de juntas – Estudio Norte",
        "linea_servicio": "Diseño de Interiores",
        "fecha_montaje": "2026-11-28",
        "metros_cuadrados": 45.5,
        "horas_estimadas_montaje": 14,
        "costo_materiales": 880_000.0,
        "presupuesto_cobrado": 1_950_000.0,
        "estado": "Finalizado",
        "avance_pct": 100,
    },
    {
        "codigo": "LDS-004",
        "nombre_cliente": "Cumpleaños XV Sofía – Quinta Los Pinos",
        "linea_servicio": "Eventos Sociales",
        "fecha_montaje": "2027-01-09",
        "metros_cuadrados": 150.0,
        "horas_estimadas_montaje": 8,
        "costo_materiales": 980_000.0,
        "presupuesto_cobrado": 2_400_000.0,
        "estado": "En diseño",
        "avance_pct": 20,
    },
    {
        "codigo": "LDS-005",
        "nombre_cliente": "Lanzamiento marca Luna – Boutique Luna",
        "linea_servicio": "Eventos Corporativos",
        "fecha_montaje": "2026-12-05",
        "metros_cuadrados": 260.0,
        "horas_estimadas_montaje": 12,
        "costo_materiales": 1_600_000.0,
        "presupuesto_cobrado": 2_300_000.0,   # margen bajo: genera alerta
        "estado": "En montaje",
        "avance_pct": 60,
    },
    {
        "codigo": "LDS-006",
        "nombre_cliente": "Apartamento Japandi – Carlos y Ana",
        "linea_servicio": "Diseño de Interiores",
        "fecha_montaje": "2026-12-18",
        "metros_cuadrados": 78.0,
        "horas_estimadas_montaje": 16,
        "costo_materiales": 1_300_000.0,
        "presupuesto_cobrado": 2_900_000.0,
        "estado": "En montaje",
        "avance_pct": 70,
    },
    {
        "codigo": "LDS-007",
        "nombre_cliente": "Aniversario Café Aurora",
        "linea_servicio": "Eventos Corporativos",
        "fecha_montaje": "2026-11-30",
        "metros_cuadrados": 110.0,
        "horas_estimadas_montaje": 6,
        "costo_materiales": 700_000.0,
        "presupuesto_cobrado": 900_000.0,     # utilidad negativa: genera alerta
        "estado": "Finalizado",
        "avance_pct": 100,
    },
    {
        "codigo": "LDS-008",
        "nombre_cliente": "Baby shower Valentina",
        "linea_servicio": "Eventos Sociales",
        "fecha_montaje": "2026-12-07",
        "metros_cuadrados": 95.0,
        "horas_estimadas_montaje": 5,
        "costo_materiales": 520_000.0,
        "presupuesto_cobrado": 1_400_000.0,
        "estado": "En diseño",
        "avance_pct": 10,
    },
    {
        "codigo": "LDS-009",
        "nombre_cliente": "Oficina Innova Tech",
        "linea_servicio": "Diseño de Interiores",
        "fecha_montaje": "2027-02-02",
        "metros_cuadrados": 120.0,
        "horas_estimadas_montaje": 18,
        "costo_materiales": 1_500_000.0,
        "presupuesto_cobrado": 3_600_000.0,
        "estado": "En diseño",
        "avance_pct": 5,
    },
]

# ----------------------------------------------------------------------------
# ESTILOS (CSS puro; NO se usa JavaScript)
# ----------------------------------------------------------------------------
def inyectar_estilos() -> None:
    """Inserta un tema visual profesional y coherente mediante CSS puro."""
    st.markdown(
        f"""
        <style>
        /* =========================================================
           CONTRASTE GLOBAL (WCAG-like): texto oscuro sobre claro,
           texto blanco sobre oscuro. No se usa JavaScript.
           Se conservan TODAS las funcionalidades y cálculos.
           ========================================================= */

        /* Base app */
        .stApp {{
            background-color: {COLOR_FONDO};
            color: {COLOR_TEXTO};
        }}
        .stApp * {{
            /* Evita herencia accidental de blancos sobre fondos claros */
            --st-text-color: {COLOR_TEXTO};
        }}

        /* Títulos: oscuros sobre fondos claros */
        .stApp h1, .stApp h2, .stApp h3,
        .stApp h4, .stApp h5, .stApp h6 {{
            color: {COLOR_PRIMARIO} !important;
            font-weight: 700;
        }}
        .titulo-modulo {{
            border-bottom: 3px solid {COLOR_ACENTO};
            padding-bottom: 6px;
            color: {COLOR_PRIMARIO} !important;
        }}

        /* Párrafos, listas, etiquetas, captions: texto oscuro legible */
        .stApp p, .stApp li, .stApp label, .stApp small,
        .stApp .stMarkdown, .stApp .stMarkdownContainer,
        .stApp [data-testid="stMarkdownContainer"],
        .stApp [data-testid="stCaptionContainer"],
        .stApp [data-testid="stWidgetLabel"],
        .stApp [data-testid="stWidgetLabel"] *,
        .stApp .stCaption, .stApp .stText,
        .stApp .stSelectbox label, .stApp .stMultiSelect label,
        .stApp .stTextInput label, .stApp .stNumberInput label,
        .stApp .stDateInput label, .stApp .stRadio label,
        .stApp .stCheckbox label {{
            color: {COLOR_TEXTO} !important;
        }}
        .stApp .stCaption, .stApp [data-testid="stCaptionContainer"] {{
            color: {COLOR_SECUNDARIO} !important;   /* marrón/canela oscuro, no claro */
            opacity: 1 !important;
        }}
        .stApp code {{
            background-color: rgba(194,85,63,0.08);
            color: {COLOR_PRIMARIO};
        }}

        /* Inputs/selects: SIEMPRE blanco + texto oscuro + borde visible */
        .stApp input, .stApp textarea, .stApp select,
        .stApp [data-testid="stTextInput"] input,
        .stApp [data-testid="stNumberInput"] input,
        .stApp [data-testid="stDateInput"] input,
        .stApp [data-testid="stSelectbox"] div[data-baseweb="select"],
        .stApp [data-testid="stMultiSelect"] div[data-baseweb="select"] {{
            background-color: #FFFFFF !important;
            color: {COLOR_TEXTO} !important;
            -webkit-text-fill-color: {COLOR_TEXTO} !important;
            caret-color: {COLOR_TEXTO} !important;
            border: 1px solid rgba(194,85,63,0.45) !important;
            border-radius: 8px;
        }}
        .stApp input::placeholder, .stApp textarea::placeholder {{
            color: #6B5A52 !important;         /* placeholder oscuro, no claro */
            opacity: 1 !important;
        }}
        /* Baseweb selects (Streamlit) */
        .stApp div[data-baseweb="select"] > div,
        .stApp div[data-baseweb="select"] input,
        .stApp div[data-baseweb="select"] span {{
            background-color: #FFFFFF !important;
            color: {COLOR_TEXTO} !important;
            -webkit-text-fill-color: {COLOR_TEXTO} !important;
        }}
        .stApp [data-baseweb="tag"] {{
            background-color: rgba(194,85,63,0.10) !important;
            color: {COLOR_TEXTO} !important;
        }}
        .stApp [data-baseweb="popover"], .stApp [role="listbox"] {{
            background-color: #FFFFFF !important;
            color: {COLOR_TEXTO} !important;
        }}
        .stApp [role="option"] {{
            color: {COLOR_TEXTO} !important;
        }}
        .stApp [role="option"] * {{
            color: {COLOR_TEXTO} !important;
        }}

        /* ================= MENÚ LATERAL ================= */
        section[data-testid="stSidebar"] {{
            background-color: {COLOR_PRIMARIO};
            color: #FFFFFF;
        }}
        /* Todo texto suelto del menú: BLANCO sobre terracota oscura */
        section[data-testid="stSidebar"] h1,
        section[data-testid="stSidebar"] h2,
        section[data-testid="stSidebar"] h3,
        section[data-testid="stSidebar"] h4,
        section[data-testid="stSidebar"] p,
        section[data-testid="stSidebar"] li,
        section[data-testid="stSidebar"] label,
        section[data-testid="stSidebar"] small,
        section[data-testid="stSidebar"] span,
        section[data-testid="stSidebar"] .stCaption,
        section[data-testid="stSidebar"] [data-testid="stCaptionContainer"],
        section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"],
        section[data-testid="stSidebar"] [data-testid="stWidgetLabel"],
        section[data-testid="stSidebar"] [data-testid="stWidgetLabel"] *,
        section[data-testid="stSidebar"] .stRadio label,
        section[data-testid="stSidebar"] .stCheckbox label {{
            color: #FFFFFF !important;
            opacity: 1 !important;
        }}
        section[data-testid="stSidebar"] h1,
        section[data-testid="stSidebar"] h2,
        section[data-testid="stSidebar"] h3 {{
            color: #FFFFFF !important;
        }}
        section[data-testid="stSidebar"] hr {{
            border-color: rgba(255,255,255,0.25);
        }}
        /* Pero los campos del menú siguen siendo blanco + texto oscuro */
        section[data-testid="stSidebar"] input,
        section[data-testid="stSidebar"] textarea,
        section[data-testid="stSidebar"] select,
        section[data-testid="stSidebar"] [data-baseweb="select"] > div,
        section[data-testid="stSidebar"] [data-baseweb="select"] input,
        section[data-testid="stSidebar"] [data-baseweb="select"] span {{
            background-color: #FFFFFF !important;
            color: {COLOR_TEXTO} !important;
            -webkit-text-fill-color: {COLOR_TEXTO} !important;
            border: 1px solid rgba(255,255,255,0.55) !important;
        }}
        section[data-testid="stSidebar"] input::placeholder {{
            color: #6B5A52 !important;
        }}
        /* Radio/checkbox en menú: etiqueta blanca, control visible */
        section[data-testid="stSidebar"] [role="radio"] span,
        section[data-testid="stSidebar"] [role="checkbox"] span {{
            color: #FFFFFF !important;
        }}
        section[data-testid="stSidebar"] .stButton > button,
        section[data-testid="stSidebar"] .stFormSubmitButton > button {{
            background-color: {COLOR_ACENTO};
            color: {COLOR_TEXTO} !important;     /* oscuro sobre ámbar */
            border: none;
        }}

        /* ================= TARJETAS ================= */
        div[data-testid="stMetric"] {{
            background-color: {COLOR_TARJETA};
            color: {COLOR_TEXTO};
            border: 1px solid rgba(194,85,63,0.14);
            border-left: 5px solid {COLOR_PRIMARIO};
            border-radius: 12px; padding: 14px 16px;
            box-shadow: 0 2px 10px rgba(194,85,63,0.06);
        }}
        div[data-testid="stMetric"] * {{
            color: {COLOR_TEXTO} !important;
            opacity: 1 !important;
        }}
        div[data-testid="stMetricLabel"],
        div[data-testid="stMetricLabel"] * {{
            color: {COLOR_PRIMARIO} !important;
        }}
        div[data-testid="stMetricValue"],
        div[data-testid="stMetricValue"] * {{
            color: {COLOR_TEXTO} !important;     /* número oscuro sobre blanco */
            font-weight: 700;
        }}
        /* Tarjetas/formularios sobre fondo claro: texto oscuro */
        .stForm {{
            background-color: {COLOR_TARJETA};
            color: {COLOR_TEXTO};
            border-radius: 12px; padding: 16px;
            border: 1px solid rgba(194,85,63,0.14);
        }}
        .stForm * {{ color: {COLOR_TEXTO}; }}
        .stForm h1, .stForm h2, .stForm h3 {{ color: {COLOR_PRIMARIO} !important; }}
        .stForm label, .stForm p, .stForm span, .stForm small {{
            color: {COLOR_TEXTO} !important;
        }}
        /* Nota y badges sobre fondo claro */
        .nota-datos {{
            background-color: rgba(224,164,88,0.14);
            border-left: 4px solid {COLOR_ACENTO}; border-radius: 8px;
            padding: 10px 14px; margin: 8px 0 14px 0; font-size: 0.9rem;
            color: {COLOR_TEXTO};
        }}
        .nota-datos * {{ color: {COLOR_TEXTO}; }}
        .badge {{
            display:inline-block; padding:3px 10px; border-radius:999px;
            background-color: rgba(194,85,63,0.10); color: {COLOR_PRIMARIO};
            font-size:0.8rem; font-weight:600; margin-right:6px;
        }}

        /* ================= TABLAS ================= */
        .stApp table, .stApp .stTable,
        .stApp [data-testid="stTable"],
        .stApp [data-testid="stDataFrame"] {{
            background-color: #FFFFFF;
            color: {COLOR_TEXTO};
        }}
        .stApp table th, .stApp table td,
        .stApp [data-testid="stTable"] th, .stApp [data-testid="stTable"] td {{
            color: {COLOR_TEXTO} !important;
            border-color: rgba(194,85,63,0.18);
        }}
        .stApp table th {{
            background-color: rgba(194,85,63,0.08);
            color: {COLOR_PRIMARIO} !important;
            font-weight: 700;
        }}
        .stApp [data-testid="stDataFrame"] {{ border: 1px solid rgba(194,85,63,0.14); border-radius: 8px; }}

        /* ================= BOTONES ================= */
        .stApp .stButton > button,
        .stApp .stFormSubmitButton > button,
        .stApp button[kind="primary"],
        .stApp button[kind="secondary"] {{
            background-color: {COLOR_PRIMARIO};
            color: #FFFFFF !important;
            border: none; border-radius: 8px; font-weight: 600;
        }}
        .stApp .stButton > button:hover,
        .stApp .stFormSubmitButton > button:hover {{
            background-color: {COLOR_SECUNDARIO};
            color: #FFFFFF !important;
        }}
        .stApp .stButton > button *,
        .stApp .stFormSubmitButton > button * {{ color: #FFFFFF !important; }}
        .stApp .stDownloadButton > button {{
            background-color: {COLOR_ACENTO};
            color: {COLOR_TEXTO} !important;     /* oscuro sobre ámbar */
            border: none; border-radius: 8px; font-weight: 700;
        }}
        .stApp .stDownloadButton > button * {{ color: {COLOR_TEXTO} !important; }}
        .stApp button:disabled {{
            opacity: 0.6;                          /* sigue legible; no invertimos a claro */
        }}

        /* Alertas: texto oscuro sobre fondos claros */
        .stApp [data-testid="stAlert"],
        .stApp [data-testid="stAlert"] * {{
            color: {COLOR_TEXTO} !important;
        }}

        /* Prioridad final de contraste en el menú lateral */
        .stApp section[data-testid="stSidebar"] .stButton > button,
        .stApp section[data-testid="stSidebar"] .stFormSubmitButton > button {{
            background-color: {COLOR_ACENTO};
            color: {COLOR_TEXTO} !important;
        }}
        .stApp section[data-testid="stSidebar"] .stButton > button *,
        .stApp section[data-testid="stSidebar"] .stFormSubmitButton > button * {{
            color: {COLOR_TEXTO} !important;
        }}
        /* Prioridad final: botones claros con texto oscuro */
        .stApp .stDownloadButton > button,
        .stApp .stDownloadButton > button * {{
            color: {COLOR_TEXTO} !important;
        }}

        /* =========================================================
           RECUADROS DESTACADOS con contraste alto (fondo claro + texto oscuro).
           Problemática, Objetivo, Alertas, Fecha de montaje y Cálculos.
           ========================================================= */
        .recuadro {{
            border-radius: 10px;
            padding: 12px 14px;
            margin: 8px 0 12px 0;
            border-width: 1px;
            border-style: solid;
            line-height: 1.5;
            font-size: 0.95rem;
            opacity: 1;
        }}
        .recuadro, .recuadro * {{
            opacity: 1 !important;
        }}
        /* Problemática: rojo suave + rojo oscuro; NO fondo rojo con texto rojo */
        .recuadro-problematica {{
            background-color: #FFF1E6 !important;
            border-color: #C2553F !important;
            color: #7A3E2E !important;
        }}
        /* Objetivo del portal: verde suave + verde oscuro */
        .recuadro-objetivo {{
            background-color: #F2F7ED !important;
            border-color: #4A7C59 !important;
            color: #2F5233 !important;
        }}
        /* Alertas: ámbar suave + marrón/ámbar oscuro */
        .recuadro-alerta {{
            background-color: #FFF4D6 !important;
            border-color: #E0A458 !important;
            color: #5A3A00 !important;
        }}
        /* Cálculos: lavanda suave + texto oscuro; bloque de código legible */
        .stApp [data-testid="stCodeBlock"] {{
            background-color: #F8EEE3 !important;
            border: 1px solid #8B5E3C !important;
            border-radius: 10px;
            padding: 10px 12px;
            color: {COLOR_TEXTO} !important;
        }}
        .stApp [data-testid="stCodeBlock"] pre,
        .stApp [data-testid="stCodeBlock"] code,
        .stApp [data-testid="stCodeBlock"] code * {{
            background-color: transparent !important;
            color: {COLOR_TEXTO} !important;     /* oscuro sobre lavanda */
        }}
        /* Fecha de montaje: recuadro crema/terracota; campo interno blanco + texto oscuro */
        .stApp [data-testid="stDateInput"] {{
            background-color: #FFF7ED !important;
            border: 1px solid #C2553F !important;
            border-radius: 10px;
            padding: 8px 10px;
            color: {COLOR_TEXTO} !important;
        }}
        .stApp [data-testid="stDateInput"] label,
        .stApp [data-testid="stDateInput"] [data-testid="stWidgetLabel"],
        .stApp [data-testid="stDateInput"] [data-testid="stWidgetLabel"] * {{
            color: #7A3E2E !important;           /* etiqueta oscura sobre fondo cálido */
        }}
        .stApp [data-testid="stDateInput"] input {{
            background-color: #FFFFFF !important;
            color: {COLOR_TEXTO} !important;
            -webkit-text-fill-color: {COLOR_TEXTO} !important;
            border: 1px solid rgba(194,85,63,0.45) !important;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )

# ----------------------------------------------------------------------------
# UTILIDADES DE VALIDACIÓN (funciones sencillas, reutilizables y testeables)
# ----------------------------------------------------------------------------
def texto_limpio(valor: Any) -> str:
    """Convierte a texto sin espacios sobrantes; None -> cadena vacía."""
    return "" if valor is None else str(valor).strip()


def es_vacio(valor: Any) -> bool:
    """True si el valor es None o una cadena vacía (campo vacío)."""
    return texto_limpio(valor) == ""


def normalizar_codigo(valor: Any) -> str:
    """Identificador normalizado en MAYÚSCULAS sin espacios extra."""
    return texto_limpio(valor).upper()


def a_entero(
    valor: Any, nombre: str = "valor", minimo: int | None = None, maximo: int | None = None
) -> int:
    """
    Valida y convierte a `int` (número entero).
    Rechaza vacíos, booleanos, no numéricos, decimales con parte fraccionaria,
    NaN/infinito y valores fuera de rango. Lanza ValueError en español.
    """
    if valor is None or (isinstance(valor, str) and valor.strip() == ""):
        raise ValueError(f"El campo '{nombre}' es obligatorio y no puede estar vacío.")
    if isinstance(valor, bool):  # bool es subclase de int en Python; aquí no es válido
        raise ValueError(f"El campo '{nombre}' debe ser un número entero, no un booleano.")
    try:
        como_float = float(valor)
    except (TypeError, ValueError):
        raise ValueError(f"El campo '{nombre}' debe ser un número entero.") from None
    if not math.isfinite(como_float):
        raise ValueError(f"El campo '{nombre}' debe ser un número entero finito.")
    if not como_float.is_integer():
        raise ValueError(f"El campo '{nombre}' debe ser un número entero (sin decimales).")
    numero = int(como_float)
    if minimo is not None and numero < minimo:
        raise ValueError(f"El campo '{nombre}' debe ser >= {minimo} (recibido: {numero}).")
    if maximo is not None and numero > maximo:
        raise ValueError(f"El campo '{nombre}' debe ser <= {maximo} (recibido: {numero}).")
    return numero


def a_flotante(
    valor: Any, nombre: str = "valor", minimo: float | None = None, maximo: float | None = None
) -> float:
    """
    Valida y convierte a `float` (decimal/flotante).
    Rechaza vacíos, booleanos, no numéricos, NaN/infinito y valores fuera de rango.
    """
    if valor is None or (isinstance(valor, str) and valor.strip() == ""):
        raise ValueError(f"El campo '{nombre}' es obligatorio y no puede estar vacío.")
    if isinstance(valor, bool):
        raise ValueError(f"El campo '{nombre}' debe ser un número decimal, no un booleano.")
    try:
        numero = float(valor)
    except (TypeError, ValueError):
        raise ValueError(f"El campo '{nombre}' debe ser un número decimal.") from None
    if not math.isfinite(numero):
        raise ValueError(f"El campo '{nombre}' debe ser un número decimal finito.")
    if minimo is not None and numero < minimo:
        raise ValueError(f"El campo '{nombre}' debe ser >= {minimo} (recibido: {numero}).")
    if maximo is not None and numero > maximo:
        raise ValueError(f"El campo '{nombre}' debe ser <= {maximo} (recibido: {numero}).")
    return numero


def a_booleano(valor: Any, nombre: str = "valor") -> bool:
    """Valida un valor booleano (True/False)."""
    if isinstance(valor, bool):
        return valor
    if valor in (0, 1):
        return bool(valor)
    raise ValueError(f"El campo '{nombre}' debe ser booleano (True o False).")


def validar_fecha_iso(valor: Any, nombre: str = "Fecha del montaje") -> str:
    """Valida fecha AAAA-MM-DD (o datetime.date); devuelve cadena ISO."""
    if isinstance(valor, datetime):
        return valor.date().isoformat()
    if isinstance(valor, date):
        return valor.isoformat()
    texto = texto_limpio(valor)
    if not texto:
        raise ValueError(f"El campo '{nombre}' es obligatorio y no puede estar vacío.")
    try:
        d = datetime.strptime(texto, "%Y-%m-%d").date()
    except ValueError:
        raise ValueError(f"El campo '{nombre}' debe tener formato AAAA-MM-DD válido.") from None
    return d.isoformat()


def codigo_existe(registros: list[dict], codigo: Any, ignorar_codigo: str | None = None) -> bool:
    """True si el código de proyecto ya está usado (sin distinguir mayúsculas)."""
    buscado = normalizar_codigo(codigo)
    ignorar = normalizar_codigo(ignorar_codigo) if ignorar_codigo is not None else None
    for r in registros:
        actual = normalizar_codigo(r.get("codigo"))
        if actual == buscado and actual != ignorar:
            return True
    return False


def generar_codigo(registros: list[dict], prefijo: str = "LDS") -> str:
    """Genera un identificador único secuencial (p. ej. LDS-010)."""
    usados = {normalizar_codigo(r.get("codigo")) for r in registros}
    n = len(registros) + 1
    while f"{prefijo}-{n:03d}" in usados:
        n += 1
    return f"{prefijo}-{n:03d}"

# ----------------------------------------------------------------------------
# CÁLCULOS SENCILLOS (operaciones aritméticas + comparaciones + condicionales)
# ----------------------------------------------------------------------------
def calcular_costo_mano_obra(horas_estimadas_montaje: float, costo_por_hora: float) -> float:
    """Costo de mano de obra de montaje = horas * costo por hora (float)."""
    horas = a_flotante(horas_estimadas_montaje, "Horas estimadas de montaje", minimo=0.0, maximo=float(HORAS_MAX))
    tarifa = a_flotante(costo_por_hora, "Costo por hora de montaje", minimo=0.0, maximo=MONTO_MAX)
    return round(horas * tarifa, 2)


def calcular_costo_total(costo_materiales: float, horas_estimadas_montaje: float, costo_por_hora: float) -> float:
    """
    Costo total del proyecto = costo de materiales + costo por hora * horas.
    Operación aritmética central del portal (problemática: control de presupuesto).
    """
    materiales = a_flotante(costo_materiales, "Costo de materiales", minimo=0.0, maximo=MONTO_MAX)
    mano_obra = calcular_costo_mano_obra(horas_estimadas_montaje, costo_por_hora)
    return round(materiales + mano_obra, 2)


def calcular_utilidad_neta(presupuesto_cobrado: float, costo_total: float) -> float:
    """Utilidad neta = presupuesto cobrado al cliente - costo total."""
    presupuesto = a_flotante(presupuesto_cobrado, "Presupuesto cobrado", minimo=0.0, maximo=MONTO_MAX)
    total = a_flotante(costo_total, "Costo total", minimo=0.0, maximo=MONTO_MAX * 2)
    return round(presupuesto - total, 2)


def calcular_margen_rentabilidad(utilidad_neta: float, presupuesto_cobrado: float) -> float:
    """
    Margen de rentabilidad (%) = utilidad neta / presupuesto cobrado * 100.
    Comparación + condicional: si presupuesto == 0 -> 0.0 (evita división por cero).
    """
    presupuesto = float(presupuesto_cobrado)
    if presupuesto == 0:                 # guarda contra ZeroDivisionError
        return 0.0
    return round(float(utilidad_neta) / presupuesto * 100.0, 2)


def calcular_promedio(valores: list[float]) -> float:
    """Promedio de una lista; lista vacía -> 0.0 (caso de lista vacía)."""
    limpios = [float(v) for v in valores if v is not None]
    if not limpios:                      # lista vacía
        return 0.0
    return sum(limpios) / len(limpios)   # evita división por cero


def formato_moneda(valor: float) -> str:
    """Formato moneda ficticia COP: miles con '.', sin centavos. p. ej. $ 1.186.600 COP."""
    try:
        entero = round(float(valor))
        agrupado = f"{entero:,}".replace(",", ".")
        return f"{MONEDA} {agrupado} {MONEDA_CODIGO}"
    except (TypeError, ValueError):
        return f"{MONEDA} 0 {MONEDA_CODIGO}"

# ----------------------------------------------------------------------------
# VALIDACIÓN DE REGISTROS (CRUD) — rechaza sin modificar los datos
# ----------------------------------------------------------------------------
def validar_proyecto(
    datos: dict[str, Any], registros_existentes: list[dict], codigo_original: str | None = None
) -> dict[str, Any]:
    """
    Valida y normaliza un proyecto.
    - Rechaza campos vacíos.
    - Rechaza identificadores duplicados (insensible a mayúsculas/minúsculas).
    - Valida rangos (m² > 0, horas >= 0, montos >= 0 y finitos, presupuesto > 0...).
    - Rechaza fechas inválidas y operaciones inconsistentes.
    Devuelve un NUEVO diccionario; no modifica `datos` ni `registros_existentes`.
    Lanza ValueError con mensaje en español si algo es inválido.
    """
    # --- campos de texto obligatorios ---
    if es_vacio(datos.get("codigo")):
        raise ValueError("El campo 'Código de proyecto' es obligatorio y no puede estar vacío.")
    if es_vacio(datos.get("nombre_cliente")):
        raise ValueError("El campo 'Nombre del cliente o evento' es obligatorio y no puede estar vacío.")

    codigo = normalizar_codigo(datos.get("codigo"))
    if len(codigo) > CODIGO_MAX_LEN:
        raise ValueError(f"El código de proyecto no puede superar {CODIGO_MAX_LEN} caracteres.")
    if codigo_existe(registros_existentes, codigo, ignorar_codigo=codigo_original):
        raise ValueError(f"El identificador '{codigo}' ya existe; los códigos de proyecto deben ser únicos.")

    nombre_cliente = texto_limpio(datos.get("nombre_cliente"))
    if len(nombre_cliente) > TEXTO_MAX_LEN:
        raise ValueError(f"El nombre del cliente/evento no puede superar {TEXTO_MAX_LEN} caracteres.")

    # --- línea de servicio (enum cerrado) ---
    linea_servicio = texto_limpio(datos.get("linea_servicio"))
    if es_vacio(linea_servicio):
        raise ValueError("El campo 'Línea de servicio' es obligatorio.")
    if linea_servicio not in LINEAS_SERVICIO:
        raise ValueError(f"Línea de servicio '{linea_servicio}' no válida. Opciones: {', '.join(LINEAS_SERVICIO)}.")

    # --- estado (enum cerrado) ---
    estado = texto_limpio(datos.get("estado"))
    if es_vacio(estado):
        raise ValueError("El campo 'Estado' es obligatorio.")
    if estado not in ESTADOS:
        raise ValueError(f"Estado '{estado}' no válido. Opciones: {', '.join(ESTADOS)}.")

    # --- fecha del montaje ---
    fecha_montaje = validar_fecha_iso(datos.get("fecha_montaje"), "Fecha del montaje")

    # --- números: metros cuadrados (float) ---
    metros_cuadrados = a_flotante(
        datos.get("metros_cuadrados"), "Metros cuadrados a intervenir (m²)", minimo=0.0, maximo=METROS_MAX
    )
    if metros_cuadrados <= 0.0:
        raise ValueError("Los metros cuadrados a intervenir deben ser mayores que 0.")

    # --- número entero (int): horas estimadas de montaje ---
    horas_estimadas = a_entero(
        datos.get("horas_estimadas_montaje"), "Horas estimadas de montaje", minimo=0, maximo=HORAS_MAX
    )

    # --- números decimales/flotantes (float): costos y presupuesto ---
    costo_materiales = a_flotante(
        datos.get("costo_materiales"), "Costo de materiales e insumos", minimo=0.0, maximo=MONTO_MAX
    )
    presupuesto_cobrado = a_flotante(
        datos.get("presupuesto_cobrado"), "Presupuesto cobrado al cliente", minimo=0.0, maximo=MONTO_MAX
    )
    if presupuesto_cobrado <= 0.0:
        raise ValueError("El presupuesto cobrado al cliente debe ser mayor que 0 (evita división por cero del margen).")

    # --- número entero (int): avance (extra de sesión; rango 0..100) ---
    avance_pct = a_entero(
        datos.get("avance_pct", 0), "Avance (%)", minimo=AVANCE_MIN, maximo=AVANCE_MAX
    )

    # Coherencia de estado: un proyecto 'Finalizado' debe tener avance 100 (op inconsistente)
    if estado == "Finalizado" and avance_pct != AVANCE_MAX:
        raise ValueError("Un proyecto en estado 'Finalizado' debe tener avance del 100%.")

    return {
        "codigo": codigo,
        "nombre_cliente": nombre_cliente,
        "linea_servicio": linea_servicio,
        "fecha_montaje": fecha_montaje,
        "metros_cuadrados": round(float(metros_cuadrados), 2),
        "horas_estimadas_montaje": int(horas_estimadas),
        "costo_materiales": round(float(costo_materiales), 2),
        "presupuesto_cobrado": round(float(presupuesto_cobrado), 2),
        "estado": estado,
        "avance_pct": int(avance_pct),
    }

# ----------------------------------------------------------------------------
# OPERACIONES SOBRE LA LISTA (FUNCIONES PURAS: devuelven NUEVA lista)
# Una operación inválida lanza ValueError y NO modifica los datos originales.
# ----------------------------------------------------------------------------
def crear_proyecto(registros: list[dict], datos: dict[str, Any]) -> list[dict]:
    """Crea un proyecto validado. Rechaza duplicados/vacíos sin modificar `registros`."""
    nuevo = validar_proyecto(datos, registros, codigo_original=None)
    return deepcopy(registros) + [nuevo]


def editar_proyecto(registros: list[dict], codigo_original: str, datos: dict[str, Any]) -> list[dict]:
    """Edita un proyecto existente (valida contra duplicados sin contarse a sí mismo)."""
    original = normalizar_codigo(codigo_original)
    nueva = deepcopy(registros)
    for i, r in enumerate(nueva):
        if normalizar_codigo(r.get("codigo")) == original:
            validado = validar_proyecto(datos, registros, codigo_original=original)
            nueva[i] = validado
            return nueva
    raise ValueError(f"No existe un proyecto con código '{original}'.")  # operación inconsistente


def eliminar_proyecto(registros: list[dict], codigo: Any, confirmado: bool) -> list[dict]:
    """
    Elimina un proyecto ÚNICAMENTE si `confirmado` es True (confirmación explícita).
    Rechaza sin modificar datos si no se confirma o no existe. Lista vacía contemplada.
    """
    confirmacion = a_booleano(confirmado, "Confirmación de eliminación")
    if not confirmacion:
        raise ValueError("Debes confirmar la eliminación; no se ha modificado ningún dato.")
    objetivo = normalizar_codigo(codigo)
    if not objetivo:
        raise ValueError("El código de proyecto es obligatorio.")
    nueva = [r for r in deepcopy(registros) if normalizar_codigo(r.get("codigo")) != objetivo]
    if len(nueva) == len(registros):
        raise ValueError(f"No existe un proyecto con código '{objetivo}'.")
    return nueva


def registrar_avance_consumo(
    registros: list[dict],
    codigo: Any,
    avance_pct: Any,
    consumo_materiales_adicional: Any,
    costo_por_hora: float,
) -> list[dict]:
    """
    PROCESO 1 (Operaciones): "Registrar avance y consumo de un proyecto".

    - Valida que el proyecto exista (lista vacía / código inexistente -> error).
    - `avance_pct` entero 0..100; no puede retroceder respecto al avance actual
      (operación inconsistente).
    - `consumo_materiales_adicional` decimal >= 0; se SUMA al costo de materiales
      (registro de consumo de insumos), lo que RECALCULA costo total, utilidad
      neta y margen, y por tanto los indicadores generales del Dashboard.
    - No permite registrar consumo en un proyecto 'Finalizado' (inconsistente).
    - Recalcula costo total = materiales + costo_por_hora * horas_estimadas.
    Devuelve una NUEVA lista; operación inválida NO modifica los datos.
    `costo_por_hora` se valida como decimal >= 0. La división por cero del
    margen se protege en `calcular_margen_rentabilidad`.
    """
    if not registros:
        raise ValueError("No hay proyectos (lista vacía); no se puede registrar avance ni consumo.")

    objetivo = normalizar_codigo(codigo)
    if not objetivo:
        raise ValueError("El código de proyecto es obligatorio.")

    avance_v = a_entero(avance_pct, "Avance (%)", minimo=AVANCE_MIN, maximo=AVANCE_MAX)
    consumo_v = a_flotante(
        consumo_materiales_adicional, "Consumo adicional de materiales", minimo=0.0, maximo=CONSUMO_MAX
    )
    tarifa_v = a_flotante(costo_por_hora, "Costo por hora de montaje", minimo=0.0, maximo=MONTO_MAX)

    nueva = deepcopy(registros)
    for r in nueva:
        if normalizar_codigo(r.get("codigo")) == objetivo:
            if texto_limpio(r.get("estado")) == "Finalizado":
                raise ValueError("No se puede registrar avance ni consumo en un proyecto 'Finalizado'.")
            avance_actual = a_entero(r.get("avance_pct", 0), "Avance actual", minimo=AVANCE_MIN, maximo=AVANCE_MAX)
            if avance_v < avance_actual:
                raise ValueError(
                    f"El avance no puede retroceder: actual {avance_actual}%, recibido {avance_v}%."
                )
            materiales_actual = a_flotante(r.get("costo_materiales", 0.0), "Costo de materiales", minimo=0.0)
            nuevo_materiales = round(materiales_actual + consumo_v, 2)
            if nuevo_materiales > MONTO_MAX:
                raise ValueError("El costo de materiales resultante supera el máximo permitido.")
            r["avance_pct"] = int(avance_v)
            r["costo_materiales"] = nuevo_materiales
            # Recalcular costo total / utilidad / margen ocurre en construir_dataframe.
            # Validamos que la operación no deje datos inconsistentes:
            horas = a_entero(r.get("horas_estimadas_montaje", 0), "Horas estimadas", minimo=0, maximo=HORAS_MAX)
            costo_total = calcular_costo_total(nuevo_materiales, horas, tarifa_v)
            presupuesto = a_flotante(r.get("presupuesto_cobrado", 0.0), "Presupuesto cobrado", minimo=0.0)
            if presupuesto <= 0.0:
                raise ValueError("Presupuesto cobrado inválido; operación inconsistente.")
            # No se rechaza utilidad negativa (se marca como alerta); sí se recalcula.
            _ = calcular_utilidad_neta(presupuesto, costo_total)
            _ = calcular_margen_rentabilidad(_, presupuesto)
            return nueva
    raise ValueError(f"No existe un proyecto con código '{objetivo}'.")


def actualizar_estado(
    registros: list[dict], codigo: Any, nuevo_estado: Any
) -> list[dict]:
    """
    PROCESO 2 (Operaciones): "Actualizar estado de un proyecto".

    - `nuevo_estado` debe ser 'En montaje' o 'Finalizado'.
    - El proyecto debe existir (lista vacía / código inexistente -> error).
    - No permite quedarse en el mismo estado (no-op inconsistente).
    - No permite volver a 'En montaje' desde 'Finalizado' (inconsistente).
    - Un proyecto pasa a 'Finalizado' solo si su avance es 100% (coherencia).
    - Al cambiar el estado se RECALCULAN los indicadores generales
      (los KPI se recomputan en vivo desde los registros).
    Devuelve una NUEVA lista; operación inválida NO modifica los datos.
    """
    if not registros:
        raise ValueError("No hay proyectos (lista vacía); no se puede actualizar el estado.")

    objetivo = normalizar_codigo(codigo)
    if not objetivo:
        raise ValueError("El código de proyecto es obligatorio.")

    estado_nuevo = texto_limpio(nuevo_estado)
    if estado_nuevo not in ESTADOS_ACTUALIZABLES:
        raise ValueError(f"Estado '{estado_nuevo}' no válido. Opciones: {', '.join(ESTADOS_ACTUALIZABLES)}.")

    nueva = deepcopy(registros)
    for r in nueva:
        if normalizar_codigo(r.get("codigo")) == objetivo:
            estado_actual = texto_limpio(r.get("estado"))
            if estado_actual == estado_nuevo:
                raise ValueError(f"El proyecto ya está en estado '{estado_nuevo}'.")
            if estado_actual == "Finalizado" and estado_nuevo == "En montaje":
                raise ValueError("No se puede volver a 'En montaje' desde 'Finalizado'; operación inconsistente.")
            if estado_nuevo == "Finalizado":
                avance = a_entero(r.get("avance_pct", 0), "Avance", minimo=AVANCE_MIN, maximo=AVANCE_MAX)
                if avance < AVANCE_MAX:
                    # Al finalizar, marcamos avance 100 y recalculamos.
                    r["avance_pct"] = AVANCE_MAX
            r["estado"] = estado_nuevo
            return nueva
    raise ValueError(f"No existe un proyecto con código '{objetivo}'.")

# ----------------------------------------------------------------------------
# TABLA PANDAS + INDICADORES + ALERTAS (calculados en vivo; nada inventado)
# ----------------------------------------------------------------------------
def construir_dataframe(registros: list[dict], costo_por_hora: float) -> pd.DataFrame:
    """
    Convierte la lista de registros a un DataFrame de pandas y AÑADE columnas
    calculadas: costo_mano_obra, costo_total, utilidad_neta, margen_rentabilidad.
    Caso de lista vacía: DataFrame vacío con todas las columnas correctas.
    """
    columnas = list(COLUMNAS_TABLA)
    if not registros:
        return pd.DataFrame(columns=columnas)

    tarifa = a_flotante(costo_por_hora, "Costo por hora de montaje", minimo=0.0, maximo=MONTO_MAX)
    df = pd.DataFrame([deepcopy(r) for r in registros])

    # Asegura todas las columnas base (robustez ante registros incompletos)
    for col in COLUMNAS_BASE:
        if col not in df.columns:
            df[col] = pd.Series(dtype="object")

    # Tipos numéricos (int / float) con limpieza defensiva
    df["horas_estimadas_montaje"] = pd.to_numeric(df["horas_estimadas_montaje"], errors="coerce").fillna(0).astype(int)
    df["avance_pct"] = pd.to_numeric(df["avance_pct"], errors="coerce").fillna(0).astype(int)
    for col in ["metros_cuadrados", "costo_materiales", "presupuesto_cobrado"]:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0.0).astype(float)
    for col in ["codigo", "nombre_cliente", "linea_servicio", "fecha_montaje", "estado"]:
        df[col] = df[col].fillna("").astype(str)

    # --- Cálculos aritméticos con operadores (vectorizados por pandas) ---
    df["costo_mano_obra"] = (df["horas_estimadas_montaje"] * tarifa).round(2)
    df["costo_total"] = (df["costo_materiales"] + df["costo_mano_obra"]).round(2)
    df["utilidad_neta"] = (df["presupuesto_cobrado"] - df["costo_total"]).round(2)
    # Comparación + condicional por fila: si presupuesto == 0 -> margen 0.0 (evita división por cero)
    df["margen_rentabilidad"] = df.apply(
        lambda fila: calcular_margen_rentabilidad(fila["utilidad_neta"], fila["presupuesto_cobrado"]),
        axis=1,
    ).astype(float)

    return df[columnas]


def calcular_indicadores(registros: list[dict], costo_por_hora: float) -> dict[str, float]:
    """
    Calcula 4 indicadores principales + extras desde los registros de la sesión.
    NADA inventado. Caso de lista vacía: todos 0. División por cero protegida.
    """
    df = construir_dataframe(registros, costo_por_hora)
    total = int(len(df))
    if total == 0:
        return {
            "total_proyectos": 0.0, "costo_total_acumulado": 0.0, "utilidad_neta_total": 0.0,
            "margen_rentabilidad_promedio": 0.0, "costo_materiales_total": 0.0,
            "horas_montaje_totales": 0.0, "presupuesto_total": 0.0, "proyectos_rentables": 0.0,
        }
    return {
        "total_proyectos": float(total),
        "costo_total_acumulado": float(df["costo_total"].sum()),
        "utilidad_neta_total": float(df["utilidad_neta"].sum()),
        "margen_rentabilidad_promedio": calcular_promedio(list(df["margen_rentabilidad"])),
        "costo_materiales_total": float(df["costo_materiales"].sum()),
        "horas_montaje_totales": float(df["horas_estimadas_montaje"].sum()),
        "presupuesto_total": float(df["presupuesto_cobrado"].sum()),
        "proyectos_rentables": float(int((df["utilidad_neta"] > 0).sum())),
    }


def generar_alertas(registros: list[dict], costo_por_hora: float) -> list[str]:
    """
    Alertas pertinentes calculadas en vivo sobre los registros de la sesión.
    Comparaciones (relacionales) + condicionales. Caso de lista vacía contemplado.
    """
    alertas: list[str] = []
    if not registros:
        return ["No hay proyectos en la sesión. Crea uno en el módulo Registros."]

    df = construir_dataframe(registros, costo_por_hora)
    hoy = date.today()

    # 1) Proyectos con utilidad negativa (costo total > presupuesto cobrado)
    for _, fila in df[df["utilidad_neta"] < 0].iterrows():
        alertas.append(
            f"Utilidad negativa en {fila['codigo']} ({fila['nombre_cliente']}): "
            f"costo total {formato_moneda(fila['costo_total'])} > presupuesto {formato_moneda(fila['presupuesto_cobrado'])}."
        )

    # 2) Margen de rentabilidad por debajo del umbral
    bajos = df[(df["margen_rentabilidad"] < UMBRAL_MARGEN_ALERTA)]
    for _, fila in bajos.iterrows():
        alertas.append(
            f"Margen bajo en {fila['codigo']}: {fila['margen_rentabilidad']:.1f}% "
            f"(< {UMBRAL_MARGEN_ALERTA:.0f}%)."
        )

    # 3) Exceso de materiales: costo de materiales e insumos > presupuesto cobrado
    for _, fila in df[df["costo_materiales"] > df["presupuesto_cobrado"]].iterrows():
        alertas.append(
            f"Materiales sobre presupuesto en {fila['codigo']}: "
            f"materiales {formato_moneda(fila['costo_materiales'])} > presupuesto {formato_moneda(fila['presupuesto_cobrado'])}."
        )

    # 4) Proyectos 'En montaje' con fecha ya pasada (atraso de montaje)
    for _, fila in df[df["estado"] == "En montaje"].iterrows():
        try:
            fecha_ev = datetime.strptime(str(fila["fecha_montaje"]), "%Y-%m-%d").date()
        except ValueError:
            continue
        if fecha_ev < hoy:
            alertas.append(f"Montaje atrasado en {fila['codigo']}: fecha {fecha_ev.isoformat()} ya pasó y no está Finalizado.")

    # 5) Proyectos próximos (<=7 días) no finalizados
    for _, fila in df.iterrows():
        try:
            fecha_ev = datetime.strptime(str(fila["fecha_montaje"]), "%Y-%m-%d").date()
        except ValueError:
            continue
        if fila["estado"] != "Finalizado" and hoy <= fecha_ev <= hoy + timedelta(days=7):
            alertas.append(f"Montaje próximo en {fila['codigo']} ({fecha_ev.isoformat()}); revisa disponibilidad de inventario.")

    return alertas

# ----------------------------------------------------------------------------
# EXPORTACIÓN CSV (generada en memoria; no se escriben archivos)
# ----------------------------------------------------------------------------
def construir_csv(df: pd.DataFrame) -> bytes:
    """CSV UTF-8 con BOM (para Excel) de un DataFrame; tabla vacía -> solo encabezados."""
    if df is None:
        df = pd.DataFrame(columns=COLUMNAS_TABLA)
    return df.to_csv(index=False).encode("utf-8-sig")

# ----------------------------------------------------------------------------
# ESTADO DE SESIÓN (st.session_state): nada permanente ni compartido
# ----------------------------------------------------------------------------
def inicializar_estado() -> None:
    """Crea los datos de ejemplo SOLO en la sesión actual (deepcopy)."""
    if CLAVE_REGISTROS not in st.session_state:
        st.session_state[CLAVE_REGISTROS] = deepcopy(PROYECTOS_EJEMPLO)
    if CLAVE_COSTO_HORA not in st.session_state:
        st.session_state[CLAVE_COSTO_HORA] = float(COSTO_HORA_MONTAJE_DEFAULT)


def restablecer_datos() -> None:
    """Restablece los datos de ejemplo ficticios en esta sesión."""
    st.session_state[CLAVE_REGISTROS] = deepcopy(PROYECTOS_EJEMPLO)
    st.session_state[CLAVE_COSTO_HORA] = float(COSTO_HORA_MONTAJE_DEFAULT)

# ----------------------------------------------------------------------------
# COMPONENTES DE INTERFAZ (tarjetas, notas; sin botones decorativos)
# ----------------------------------------------------------------------------
def nota_datos_sesion() -> None:
    """Nota clara: datos ficticios, no permanentes, no compartidos entre usuarios."""
    st.markdown(
        "<div class='nota-datos'>📌 <b>Datos de la sesión:</b> toda la información es "
        "<b>ficticia</b> y se guarda únicamente en <code>st.session_state</code>. "
        "<b>No es permanente</b> ni se comparte entre usuarios; al recargar la app o iniciar otra "
        "sesión se restablecen los datos de ejemplo. No hay base de datos externa, servicios de pago, "
        "claves API ni datos sensibles.</div>",
        unsafe_allow_html=True,
    )


def tarjeta_kpi(columna, titulo: str, valor: str, ayuda: str) -> None:
    """Tarjeta de indicador (st.metric con ayuda); sin botones decorativos."""
    columna.metric(titulo, valor, help=ayuda)

# ----------------------------------------------------------------------------
# ETAPA 1 + MÓDULO 1: INICIO
# ----------------------------------------------------------------------------
def pagina_inicio() -> None:
    # Logo proporcionado por el usuario, almacenado dentro del proyecto; sin servicios externos.
    if RUTA_LOGO_USUARIO.exists():
        st.image(str(RUTA_LOGO_USUARIO), width=320)
    st.markdown(f"<h1 class='titulo-modulo'>{NOMBRE_PORTAL}</h1>", unsafe_allow_html=True)
    st.markdown(f"*{ESLOGAN}*")
    st.markdown(
        "<span class='badge'>Eventos Sociales</span>"
        "<span class='badge'>Eventos Corporativos</span>"
        "<span class='badge'>Diseño de Interiores</span>"
        "<span class='badge'>Datos ficticios</span>",
        unsafe_allow_html=True,
    )
    nota_datos_sesion()

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("🏢 La empresa")
        st.write(
            f"**{NOMBRE_PORTAL}** es un **{TIPO_EMPRESA.lower()}**. Combina criterio estético "
            "con control real de proyecto: diseño, ambientación, montaje en sitio, presupuesto "
            "de materiales y seguimiento de disponibilidad de inventario decorativo."
        )
        st.subheader("🧩 Líneas de servicio")
        for linea in LINEAS_SERVICIO:
            st.markdown(f"- **{linea}**")
    with col2:
        st.subheader("❗ Problemática")
        # Recuadro propio + texto escapado: contraste alto sin depender del alert nativo.
        st.markdown(
            f"<div class='recuadro recuadro-problematica'>{html.escape(PROBLEMATICA)}</div>",
            unsafe_allow_html=True,
        )
        st.subheader("🎯 Objetivo del portal")
        st.markdown(
            f"<div class='recuadro recuadro-objetivo'>{html.escape(OBJETIVO)}</div>",
            unsafe_allow_html=True,
        )

    st.subheader("🧩 Módulos conectados")
    st.markdown(
        "- **Inicio**: empresa, problema, objetivo.\n"
        "- **Dashboard**: 4 indicadores calculados, 2 gráficos interactivos, alertas.\n"
        "- **Registros**: crear, consultar, buscar, filtrar, editar, eliminar con confirmación.\n"
        "- **Operaciones**: registrar avance y consumo; actualizar estado.\n"
        "- **Reportes**: tabla filtrable, estadísticas, exportación CSV.\n"
        "- **Acerca de**: autor/alias, tecnologías, asistencia de IA, limitaciones."
    )
    st.caption(
        "Todos los módulos leen y actualizan los **mismos datos de la sesión**. "
        "El **costo por hora de montaje** es un parámetro ficticio ajustable en el menú lateral."
    )

    # Datos/variables por proyecto (los campos requeridos)
    st.subheader("🔢 Datos y variables por proyecto")
    variables = pd.DataFrame(
        [
            {"variable": "codigo", "tipo_python": "str", "descripcion": "Identificador único del proyecto", "ejemplo": '"LDS-001"'},
            {"variable": "nombre_cliente", "tipo_python": "str", "descripcion": "Nombre del cliente o evento", "ejemplo": '"Boda Martínez"'},
            {"variable": "linea_servicio", "tipo_python": "str", "descripcion": "Eventos Sociales / Corporativos / Diseño de Interiores", "ejemplo": '"Eventos Sociales"'},
            {"variable": "fecha_montaje", "tipo_python": "str", "descripcion": "Fecha del montaje AAAA-MM-DD", "ejemplo": '"2026-12-14"'},
            {"variable": "metros_cuadrados", "tipo_python": "float", "descripcion": "Metros cuadrados a intervenir", "ejemplo": "180.0"},
            {"variable": "horas_estimadas_montaje", "tipo_python": "int", "descripcion": "Horas estimadas de montaje", "ejemplo": "10"},
            {"variable": "costo_materiales", "tipo_python": "float", "descripcion": "Costo de materiales e insumos", "ejemplo": "1250000.0"},
            {"variable": "presupuesto_cobrado", "tipo_python": "float", "descripcion": "Presupuesto cobrado al cliente", "ejemplo": "3200000.0"},
            {"variable": "estado", "tipo_python": "str", "descripcion": "En diseño / En montaje / Finalizado", "ejemplo": '"En montaje"'},
        ]
    )
    st.dataframe(variables, width="stretch", hide_index=True)

# ----------------------------------------------------------------------------
# ETAPA 4 + MÓDULO 2: DASHBOARD
# ----------------------------------------------------------------------------
def pagina_dashboard() -> None:
    st.markdown("<h1 class='titulo-modulo'>📊 Dashboard</h1>", unsafe_allow_html=True)
    registros = st.session_state[CLAVE_REGISTROS]
    costo_por_hora = float(st.session_state[CLAVE_COSTO_HORA])

    ind = calcular_indicadores(registros, costo_por_hora)
    st.caption(
        f"Indicadores calculados en vivo desde los registros de esta sesión "
        f"(datos ficticios). Costo por hora de montaje: {formato_moneda(costo_por_hora)}."
    )

    # --- 4 indicadores calculados (tarjetas) ---
    c1, c2, c3, c4 = st.columns(4)
    tarjeta_kpi(c1, "Total de proyectos", str(int(ind["total_proyectos"])), "Número de registros en la sesión.")
    tarjeta_kpi(c2, "Costo total acumulado", formato_moneda(ind["costo_total_acumulado"]), "Suma de (materiales + mano de obra) por proyecto.")
    tarjeta_kpi(c3, "Utilidad neta total", formato_moneda(ind["utilidad_neta_total"]), "Suma de (presupuesto cobrado - costo total).")
    tarjeta_kpi(c4, "Margen rentabilidad promedio", f"{ind['margen_rentabilidad_promedio']:.2f}%", "Media del margen % por proyecto (0 si presupuesto 0).")

    st.caption(
        f"Detalle: costo de materiales total {formato_moneda(ind['costo_materiales_total'])} · "
        f"horas de montaje totales {ind['horas_montaje_totales']:.0f} h · "
        f"presupuesto total {formato_moneda(ind['presupuesto_total'])} · "
        f"proyectos rentables {int(ind['proyectos_rentables'])}."
    )
    st.divider()

    df = construir_dataframe(registros, costo_por_hora)

    # --- 2 gráficos interactivos (Plotly) con filtro conectado ---
    st.subheader("📈 Gráficos interactivos")
    if df.empty:
        st.info("No hay datos para graficar. Crea un proyecto en el módulo Registros.")
    else:
        lineas_sel = st.multiselect(
            "Filtrar por línea de servicio",
            options=LINEAS_SERVICIO,
            default=LINEAS_SERVICIO,
            key="dash_filtro_linea",
        )
        df_filtrado = df[df["linea_servicio"].isin(lineas_sel)] if lineas_sel else df.iloc[0:0]

        if df_filtrado.empty:
            st.info("No hay proyectos para las líneas seleccionadas.")
        else:
            col_izq, col_der = st.columns(2)

            # Gráfico 1: presupuesto cobrado vs costo total por proyecto (barras agrupadas)
            df_barras = df_filtrado.melt(
                id_vars=["codigo"],
                value_vars=["presupuesto_cobrado", "costo_total"],
                var_name="Concepto", value_name="Monto",
            )
            df_barras["Concepto"] = df_barras["Concepto"].map(
                {"presupuesto_cobrado": "Presupuesto cobrado", "costo_total": "Costo total"}
            )
            fig_barras = px.bar(
                df_barras, x="codigo", y="Monto", color="Concepto", barmode="group",
                title="Presupuesto cobrado vs Costo total por proyecto",
                color_discrete_map={"Presupuesto cobrado": COLOR_SECUNDARIO, "Costo total": COLOR_ACENTO},
            )
            fig_barras.update_layout(margin=dict(l=10, r=10, t=50, b=10), legend_title_text="")
            col_izq.plotly_chart(fig_barras, width="stretch")

            # Gráfico 2: distribución de proyectos por línea de servicio (donut)
            conteo_linea = df_filtrado["linea_servicio"].value_counts().reset_index()
            conteo_linea.columns = ["linea_servicio", "cantidad"]
            fig_dona = px.pie(
                conteo_linea, names="linea_servicio", values="cantidad", hole=0.45,
                title="Proyectos por línea de servicio",
                color_discrete_sequence=px.colors.qualitative.Set2,
            )
            fig_dona.update_layout(margin=dict(l=10, r=10, t=50, b=10))
            col_der.plotly_chart(fig_dona, width="stretch")

    st.divider()

    # --- Alertas pertinentes ---
    st.subheader("🚨 Alertas")
    alertas = generar_alertas(registros, costo_por_hora)
    if not alertas:
        st.success("Sin alertas: no se detectan problemas de presupuesto, margen, atraso ni inventario.")
    else:
        for alerta in alertas:
            # Alerta en recuadro propio + texto escapado (nombres de clientes no inyectan HTML).
            st.markdown(
                f"<div class='recuadro recuadro-alerta'>⚠️ {html.escape(alerta)}</div>",
                unsafe_allow_html=True,
            )

# ----------------------------------------------------------------------------
# ETAPA 2 + MÓDULO 3: REGISTROS (CRUD + búsqueda + filtros + confirmación)
# ----------------------------------------------------------------------------
def _formulario_campos(prefijo: str, registro: dict | None, registros: list[dict]) -> dict[str, Any]:
    """
    Renderiza los campos comunes de un formulario con CLAVES DE WIDGET ÚNICAS.
    Devuelve un diccionario con los valores ingresados (aún sin validar).
    `registro` permite precargar valores al editar.
    """
    registro = registro or {}
    sugerido = generar_codigo(registros)
    hoy = date.today()
    try:
        fecha_valor = datetime.strptime(str(registro.get("fecha_montaje", hoy.isoformat())), "%Y-%m-%d").date()
    except ValueError:
        fecha_valor = hoy

    codigo = st.text_input(
        "Código de proyecto (identificador único) *",
        value=str(registro.get("codigo", sugerido)),
        max_chars=CODIGO_MAX_LEN, key=f"{prefijo}_codigo",
        disabled=(prefijo == "editar"),  # al editar, el identificador no cambia
    )
    nombre_cliente = st.text_input(
        "Nombre del cliente o evento *", value=str(registro.get("nombre_cliente", "")),
        max_chars=TEXTO_MAX_LEN, key=f"{prefijo}_nombre_cliente",
    )
    linea_servicio = st.selectbox(
        "Línea de servicio *", LINEAS_SERVICIO,
        index=LINEAS_SERVICIO.index(registro["linea_servicio"]) if registro.get("linea_servicio") in LINEAS_SERVICIO else 0,
        key=f"{prefijo}_linea_servicio",
    )
    fecha_montaje = st.date_input(
        "Fecha del montaje *", value=fecha_valor, key=f"{prefijo}_fecha_montaje",
    )
    metros_cuadrados = st.number_input(
        "Metros cuadrados a intervenir (m²) *", min_value=0.0, max_value=METROS_MAX,
        value=float(registro.get("metros_cuadrados", 50.0)), step=0.5, key=f"{prefijo}_metros",
    )
    horas_estimadas = st.number_input(
        "Horas estimadas de montaje *", min_value=0, max_value=HORAS_MAX,
        value=int(registro.get("horas_estimadas_montaje", 4)), step=1, key=f"{prefijo}_horas",
    )
    costo_materiales = st.number_input(
        f"Costo de materiales e insumos ({MONEDA_CODIGO}) *", min_value=0.0, max_value=MONTO_MAX,
        value=float(registro.get("costo_materiales", 0.0)), step=1000.0, key=f"{prefijo}_materiales",
    )
    presupuesto_cobrado = st.number_input(
        f"Presupuesto cobrado al cliente ({MONEDA_CODIGO}) *", min_value=0.0, max_value=MONTO_MAX,
        value=float(registro.get("presupuesto_cobrado", 1000.0)), step=1000.0, key=f"{prefijo}_presupuesto",
    )
    estado = st.selectbox(
        "Estado *", ESTADOS,
        index=ESTADOS.index(registro["estado"]) if registro.get("estado") in ESTADOS else 0,
        key=f"{prefijo}_estado",
    )
    avance_pct = st.number_input(
        "Avance (%)", min_value=AVANCE_MIN, max_value=AVANCE_MAX,
        value=int(registro.get("avance_pct", AVANCE_MAX if registro.get("estado") == "Finalizado" else 0)),
        step=5, key=f"{prefijo}_avance",
    )

    return {
        "codigo": codigo,
        "nombre_cliente": nombre_cliente,
        "linea_servicio": linea_servicio,
        "fecha_montaje": fecha_montaje.isoformat() if isinstance(fecha_montaje, date) else str(fecha_montaje),
        "metros_cuadrados": float(metros_cuadrados),
        "horas_estimadas_montaje": int(horas_estimadas),
        "costo_materiales": float(costo_materiales),
        "presupuesto_cobrado": float(presupuesto_cobrado),
        "estado": estado,
        "avance_pct": int(avance_pct),
    }


def pagina_registros() -> None:
    st.markdown("<h1 class='titulo-modulo'>🗂️ Registros</h1>", unsafe_allow_html=True)
    nota_datos_sesion()
    registros: list[dict] = st.session_state[CLAVE_REGISTROS]

    st.subheader("🔎 Consultar, buscar y filtrar")
    df = construir_dataframe(registros, float(st.session_state[CLAVE_COSTO_HORA]))

    if df.empty:
        st.info("No hay registros todavía. Usa el formulario de **Crear** para añadir uno.")
    else:
        c1, c2, c3 = st.columns(3)
        texto_busqueda = c1.text_input("Buscar (código, cliente, evento)", value="", key="reg_buscar")
        lineas_sel = c2.multiselect("Línea de servicio", LINEAS_SERVICIO, default=LINEAS_SERVICIO, key="reg_filtro_linea")
        estados_sel = c3.multiselect("Estado", ESTADOS, default=ESTADOS, key="reg_filtro_estado")

        df_f = df.copy()
        if texto_busqueda.strip():
            q = texto_busqueda.strip().lower()
            mascara = (
                df_f["codigo"].str.lower().str.contains(q, na=False)
                | df_f["nombre_cliente"].str.lower().str.contains(q, na=False)
                | df_f["linea_servicio"].str.lower().str.contains(q, na=False)
            )
            df_f = df_f[mascara]
        if lineas_sel:
            df_f = df_f[df_f["linea_servicio"].isin(lineas_sel)]
        else:
            df_f = df_f.iloc[0:0]
        if estados_sel:
            df_f = df_f[df_f["estado"].isin(estados_sel)]
        else:
            df_f = df_f.iloc[0:0]

        st.caption(f"Mostrando {len(df_f)} de {len(df)} registro(s).")
        if df_f.empty:
            st.info("Ningún registro coincide con la búsqueda/filtros.")
        st.dataframe(df_f, width="stretch", hide_index=True)

    st.divider()

    # ---------------- CREAR ----------------
    st.subheader("➕ Crear proyecto")
    with st.form("form_crear_registro", clear_on_submit=False):
        datos_crear = _formulario_campos("crear", None, registros)
        enviar_crear = st.form_submit_button("Crear registro")
    if enviar_crear:
        try:
            nueva = crear_proyecto(registros, datos_crear)
            st.session_state[CLAVE_REGISTROS] = nueva
            st.success(f"Proyecto '{normalizar_codigo(datos_crear['codigo'])}' creado correctamente. "
                       "Los indicadores se han recalculado.")
        except ValueError as error:
            st.error(f"No se pudo crear el proyecto: {error}. No se ha modificado ningún dato.")

    st.divider()

    # ---------------- EDITAR ----------------
    st.subheader("✏️ Editar proyecto")
    if not registros:
        st.info("No hay registros que editar.")
    else:
        codigos = [r["codigo"] for r in registros]
        codigo_editar = st.selectbox("Selecciona el código a editar", codigos, key="reg_selector_editar")
        registro_actual = next((r for r in registros if r["codigo"] == codigo_editar), None)
        with st.form("form_editar_registro", clear_on_submit=False):
            datos_editar = _formulario_campos("editar", registro_actual, registros)
            enviar_editar = st.form_submit_button("Guardar cambios")
        if enviar_editar and registro_actual is not None:
            try:
                nueva = editar_proyecto(registros, codigo_editar, datos_editar)
                st.session_state[CLAVE_REGISTROS] = nueva
                st.success(f"Proyecto '{codigo_editar}' actualizado. Los indicadores se han recalculado.")
            except ValueError as error:
                st.error(f"No se pudo editar el proyecto: {error}. No se ha modificado ningún dato.")

    st.divider()

    # ---------------- ELIMINAR (con confirmación) ----------------
    st.subheader("🗑️ Eliminar proyecto (con confirmación)")
    if not registros:
        st.info("No hay registros que eliminar.")
    else:
        codigos = [r["codigo"] for r in registros]
        codigo_eliminar = st.selectbox("Selecciona el código a eliminar", codigos, key="reg_selector_eliminar")
        confirmado = st.checkbox(
            "Confirmo que quiero eliminar este proyecto de forma definitiva",
            value=False, key="reg_confirmar_eliminar",
        )
        with st.form("form_eliminar_registro", clear_on_submit=False):
            enviar_eliminar = st.form_submit_button("Eliminar definitivamente")
        if enviar_eliminar:
            try:
                nueva = eliminar_proyecto(registros, codigo_eliminar, confirmado)
                st.session_state[CLAVE_REGISTROS] = nueva
                st.success(f"Proyecto '{codigo_eliminar}' eliminado. Los indicadores se han recalculado.")
            except ValueError as error:
                st.error(f"No se pudo eliminar: {error}. No se ha modificado ningún dato.")

# ----------------------------------------------------------------------------
# ETAPA 3 + MÓDULO 4: OPERACIONES (al menos dos procesos con cálculos + validaciones)
# ----------------------------------------------------------------------------
def pagina_operaciones() -> None:
    st.markdown("<h1 class='titulo-modulo'>⚙️ Operaciones</h1>", unsafe_allow_html=True)
    nota_datos_sesion()
    registros: list[dict] = st.session_state[CLAVE_REGISTROS]
    costo_por_hora = float(st.session_state[CLAVE_COSTO_HORA])

    st.caption(
        "Costo total = **costo de materiales + costo por hora de montaje × horas estimadas**. "
        "Utilidad neta = presupuesto cobrado − costo total. "
        "Margen % = utilidad neta / presupuesto cobrado × 100 (0 si presupuesto = 0). "
        "Operación inválida se rechaza **sin modificar los datos**."
    )

    if not registros:
        st.info("No hay proyectos en la sesión (lista vacía). Crea uno en Registros antes de operar.")
        return

    codigos = [r["codigo"] for r in registros]

    # ---------- PROCESO 1: Registrar avance y consumo ----------
    st.subheader("1️⃣ Registrar avance y consumo de un proyecto")
    with st.form("form_op_avance_consumo", clear_on_submit=False):
        codigo_sel = st.selectbox("Código de proyecto", codigos, key="op1_codigo")
        c1, c2 = st.columns(2)
        avance = c1.number_input("Avance (%)", min_value=AVANCE_MIN, max_value=AVANCE_MAX, value=50, step=5, key="op1_avance")
        consumo = c2.number_input(
            f"Consumo adicional de materiales ({MONEDA_CODIGO})", min_value=0.0, max_value=CONSUMO_MAX,
            value=0.0, step=1000.0, key="op1_consumo",
        )
        st.caption(f"Costo por hora de montaje aplicado: {formato_moneda(costo_por_hora)}.")
        enviar1 = st.form_submit_button("Registrar avance y consumo")

    # Vista previa del cálculo automático (no modifica datos)
    proyecto_sel = next((r for r in registros if r["codigo"] == codigo_sel), None)
    if proyecto_sel is not None:
        materiales_preview = float(proyecto_sel.get("costo_materiales", 0.0))
        horas_preview = int(proyecto_sel.get("horas_estimadas_montaje", 0))
        presupuesto_preview = float(proyecto_sel.get("presupuesto_cobrado", 0.0))
        costo_total_preview = calcular_costo_total(materiales_preview, horas_preview, costo_por_hora)
        utilidad_preview = calcular_utilidad_neta(presupuesto_preview, costo_total_preview)
        margen_preview = calcular_margen_rentabilidad(utilidad_preview, presupuesto_preview)
        p1, p2, p3, p4 = st.columns(4)
        tarjeta_kpi(p1, "Costo total actual", formato_moneda(costo_total_preview), "Materiales + mano de obra.")
        tarjeta_kpi(p2, "Utilidad neta", formato_moneda(utilidad_preview), "Presupuesto − costo total.")
        tarjeta_kpi(p3, "Margen %", f"{margen_preview:.2f}%", "División protegida contra cero.")
        tarjeta_kpi(p4, "Avance actual", f"{int(proyecto_sel.get('avance_pct', 0))}%", "Avance registrado.")

    if enviar1:
        try:
            nueva = registrar_avance_consumo(registros, codigo_sel, avance, consumo, costo_por_hora)
            st.session_state[CLAVE_REGISTROS] = nueva
            st.success(
                f"Avance/consumo registrado en '{codigo_sel}'. Costo total, utilidad neta, margen e "
                "indicadores generales recalculados."
            )
        except ValueError as error:
            st.error(f"Operación inválida: {error}. No se ha modificado ningún dato.")

    st.divider()

    # ---------- PROCESO 2: Actualizar estado ----------
    st.subheader("2️⃣ Actualizar estado de un proyecto")
    st.caption("Actualiza el estado a **En montaje** o **Finalizado**, recalculando los indicadores generales.")
    with st.form("form_op_actualizar_estado", clear_on_submit=False):
        codigo_estado = st.selectbox("Código de proyecto", codigos, key="op2_codigo")
        nuevo_estado = st.selectbox("Nuevo estado", ESTADOS_ACTUALIZABLES, key="op2_estado")
        enviar2 = st.form_submit_button("Actualizar estado")

    if enviar2:
        try:
            nueva = actualizar_estado(registros, codigo_estado, nuevo_estado)
            st.session_state[CLAVE_REGISTROS] = nueva
            st.success(
                f"Estado de '{codigo_estado}' actualizado a '{nuevo_estado}'. "
                "Indicadores generales recalculados."
            )
        except ValueError as error:
            st.error(f"Operación inválida: {error}. No se ha modificado ningún dato.")

# ----------------------------------------------------------------------------
# ETAPA 5 + MÓDULO 5: REPORTES
# ----------------------------------------------------------------------------
def pagina_reportes() -> None:
    st.markdown("<h1 class='titulo-modulo'>📄 Reportes</h1>", unsafe_allow_html=True)
    nota_datos_sesion()
    registros = st.session_state[CLAVE_REGISTROS]
    costo_por_hora = float(st.session_state[CLAVE_COSTO_HORA])
    df = construir_dataframe(registros, costo_por_hora)

    if df.empty:
        st.info("No hay datos para reportar (lista vacía). Crea registros en el módulo Registros.")
        # Se permite exportar un CSV vacío con encabezados (caso de lista vacía)
        st.download_button(
            "Descargar CSV (vacío)", data=construir_csv(df),
            file_name="lola_deco_studio_reporte.csv", mime="text/csv", key="rep_csv_vacio",
        )
        return

    st.subheader("🔎 Tabla filtrable")
    c1, c2, c3 = st.columns(3)
    texto = c1.text_input("Buscar (código/cliente/evento)", value="", key="rep_buscar")
    lineas_sel = c2.multiselect("Línea de servicio", LINEAS_SERVICIO, default=LINEAS_SERVICIO, key="rep_linea")
    estados_sel = c3.multiselect("Estado", ESTADOS, default=ESTADOS, key="rep_estado")

    dff = df.copy()
    if texto.strip():
        q = texto.strip().lower()
        mascara = (
            dff["codigo"].str.lower().str.contains(q, na=False)
            | dff["nombre_cliente"].str.lower().str.contains(q, na=False)
            | dff["linea_servicio"].str.lower().str.contains(q, na=False)
        )
        dff = dff[mascara]
    dff = dff[dff["linea_servicio"].isin(lineas_sel)] if lineas_sel else dff.iloc[0:0]
    dff = dff[dff["estado"].isin(estados_sel)] if estados_sel else dff.iloc[0:0]

    st.caption(f"Mostrando {len(dff)} de {len(df)} registro(s).")
    if dff.empty:
        st.info("Ningún registro coincide con los filtros.")
    st.dataframe(dff, width="stretch", hide_index=True)

    st.divider()

    # ---------- Estadísticas ----------
    st.subheader("📊 Estadísticas")
    if dff.empty:
        st.info("Sin datos para calcular estadísticas con los filtros actuales.")
    else:
        s1, s2, s3, s4 = st.columns(4)
        tarjeta_kpi(s1, "Registros", str(len(dff)), "Conteo de la selección.")
        tarjeta_kpi(s2, "Costo total (suma)", formato_moneda(dff["costo_total"].sum()), "Suma de costo total.")
        tarjeta_kpi(s3, "Utilidad neta (suma)", formato_moneda(dff["utilidad_neta"].sum()), "Suma de utilidad neta.")
        tarjeta_kpi(s4, "Margen promedio", f"{dff['margen_rentabilidad'].mean():.2f}%", "Media del margen %.")

        numericas = [
            "metros_cuadrados", "horas_estimadas_montaje", "costo_materiales", "presupuesto_cobrado",
            "costo_mano_obra", "costo_total", "utilidad_neta", "margen_rentabilidad",
        ]
        stats = dff[numericas].agg(["count", "mean", "median", "min", "max", "sum", "std"]).round(2)
        stats = stats.fillna(0.0)  # 'std' de una sola fila -> NaN; se muestra 0
        st.markdown("**Resumen estadístico (pandas `agg`):**")
        st.dataframe(stats, width="stretch")

        st.markdown("**Distribución por estado:**")
        st.dataframe(dff["estado"].value_counts().rename_axis("estado").reset_index(name="cantidad"), width="stretch", hide_index=True)
        st.markdown("**Distribución por línea de servicio:**")
        st.dataframe(dff["linea_servicio"].value_counts().rename_axis("linea_servicio").reset_index(name="cantidad"), width="stretch", hide_index=True)

    st.divider()

    # ---------- Exportación CSV ----------
    st.subheader("⬇️ Exportación CSV")
    csv_bytes = construir_csv(dff)
    st.download_button(
        "Descargar CSV (datos filtrados + calculados)",
        data=csv_bytes, file_name="lola_deco_studio_reporte.csv", mime="text/csv",
        key="rep_descargar_csv", disabled=dff.empty,
    )
    st.caption("CSV generado en memoria (UTF-8 con BOM para Excel); no se escriben archivos en el proyecto.")

# ----------------------------------------------------------------------------
# MÓDULO 6: ACERCA DE
# ----------------------------------------------------------------------------
def pagina_acerca_de() -> None:
    st.markdown("<h1 class='titulo-modulo'>ℹ️ Acerca de</h1>", unsafe_allow_html=True)

    st.subheader("🏢 Empresa")
    st.write(f"**{NOMBRE_PORTAL}** — {TIPO_EMPRESA}.")
    st.write(f"**Problemática:** {PROBLEMATICA}")
    st.write(f"**Objetivo:** {OBJETIVO}")

    st.subheader("👤 Autor / alias")
    st.write(AUTOR_ALIAS)

    st.subheader("🧰 Tecnologías")
    st.markdown(
        "- **Python** (lenguaje; variables `str`, `int`, `float`, `bool`, listas, diccionarios, funciones).\n"
        "- **Streamlit** (interfaz web; `st.session_state`, `st.form`, `st.metric`, `st.dataframe`, `st.download_button`, menú lateral).\n"
        "- **Pandas** (DataFrame, limpieza, filtrado, estadísticas, CSV).\n"
        "- **Plotly** (`plotly.express`, gráficos interactivos: barras y donut).\n"
        "- CSS puro (tema visual; **sin JavaScript**)."
    )
    st.write(
        "Sin base de datos externa, sin modelos locales, sin Docker, sin claves API, "
        "sin servicios de pago, sin acceso a archivos ajenos, sin datos sensibles."
    )

    st.subheader("🤖 Asistencia de IA")
    st.write(
        "Este proyecto se desarrolló con **apoyo de un modelo de inteligencia artificial** que ayudó a "
        "estructurar los módulos, escribir y comentar el código (en español), diseñar validaciones, "
        "pruebas y documentación. Todo el código es **local, transparente y revisable**; las decisiones "
        "de diseño y verificación son responsabilidad de quien aprende/usa el portal."
    )

    st.subheader("🧮 Cálculos")
    st.code(
        "costo_mano_obra = horas_estimadas_montaje * costo_por_hora_montaje\n"
        "costo_total = costo_materiales + costo_mano_obra\n"
        "utilidad_neta = presupuesto_cobrado - costo_total\n"
        "margen_rentabilidad = 0.0 if presupuesto_cobrado == 0 else utilidad_neta / presupuesto_cobrado * 100",
        language="python",
    )
    st.caption(f"Costo por hora de montaje (ficticio, ajustable): {formato_moneda(st.session_state[CLAVE_COSTO_HORA])}. "
               f"Moneda ficticia: {MONEDA} {MONEDA_CODIGO}.")

    st.subheader("⚠️ Limitaciones")
    st.markdown(
        "- **Datos no permanentes:** solo `st.session_state`; se pierden al recargar/reiniciar; "
        "**no se comparten entre usuarios**; no hay sincronización.\n"
        "- **Datos ficticios:** no uses información real, sensible, ni contraseñas.\n"
        "- Cálculos **ilustrativos académicos**; no reemplazan contabilidad, impuestos ni asesoría profesional.\n"
        "- Sin autenticación ni roles; sin integraciones externas; sin internet necesario en runtime.\n"
        "- Validación de formato/rangos/duplicados/coherencia básica; no verifica contra fuentes externas.\n"
        "- No hay control de inventario físico real: la 'disponibilidad de inventario' se apoya en el "
        "registro de consumo y alertas, no en una base de inventario externa."
    )
    nota_datos_sesion()

# ----------------------------------------------------------------------------
# ETAPA 1: NAVEGACIÓN + ARMADO DE LA APP
# ----------------------------------------------------------------------------
def main() -> None:
    """Punto de entrada de la app Streamlit."""
    st.set_page_config(
        page_title=NOMBRE_PORTAL, page_icon="🎀", layout="wide",
        initial_sidebar_state="expanded",
    )
    inyectar_estilos()
    inicializar_estado()

    # ----- Menú lateral -----
    with st.sidebar:
        # Logo en menú lateral; conserva fondo propio y paleta cálida.
        if RUTA_LOGO_USUARIO.exists():
            st.image(str(RUTA_LOGO_USUARIO), width=180)
        st.markdown(f"## {NOMBRE_PORTAL}")
        st.caption(ESLOGAN)
        pagina = st.radio("Menú", PAGINAS, index=0, key=CLAVE_MENU)
        st.divider()

        # Parámetro de costo por hora de montaje (ficticio; recalcula todo en vivo)
        st.session_state[CLAVE_COSTO_HORA] = st.number_input(
            f"Costo por hora de montaje ({MONEDA_CODIGO})",
            min_value=0.0, max_value=MONTO_MAX,
            value=float(st.session_state[CLAVE_COSTO_HORA]), step=1.0,
            key="sidebar_costo_hora_montaje",
            help="Parámetro ficticio usado en costo_total = materiales + costo_por_hora × horas.",
        )
        st.divider()

        st.caption(
            "📌 Datos **ficticios** en `st.session_state`. **No permanentes** ni "
            "**compartidos entre usuarios**."
        )
        if st.button("Restablecer datos de ejemplo", key="sidebar_restablecer"):
            restablecer_datos()
            st.success("Datos de ejemplo restablecidos en esta sesión.")
            st.rerun()

    # ----- Enrutado de módulos -----
    if pagina == "Inicio":
        pagina_inicio()
    elif pagina == "Dashboard":
        pagina_dashboard()
    elif pagina == "Registros":
        pagina_registros()
    elif pagina == "Operaciones":
        pagina_operaciones()
    elif pagina == "Reportes":
        pagina_reportes()
    elif pagina == "Acerca de":
        pagina_acerca_de()


if __name__ == "__main__":
    main()
