# -*- coding: utf-8 -*-
"""
LOLA DECO STUDIO
================
Portal web empresarial profesional para un estudiante de Ingeniería Industrial.

Marca: LOLA DECO STUDIO
Rubro: inventario y alquiler de decoración para eventos
       (mobiliario, arcos, luces y arreglos).

Problemática:
    falta de control en bodegas y cruces de pedidos. El portal centraliza
    inventario por proyecto/pedido, disponibilidad por fechas, alquileres,
    devoluciones, alertas de sobreasignación y reportes.

Arquitectura pedagógica:
    Python + Streamlit + Pandas + Plotly. Funciones puras y testeables.
    st.session_state. Datos FICTICIOS no permanentes ni compartidos.
    Sin base de datos externa, sin modelos locales, sin Docker, sin JavaScript,
    sin claves API, sin servicios de pago, sin acceso a archivos ajenos.

Ejecutar: streamlit run app.py
"""
from __future__ import annotations

import math
from copy import deepcopy
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any

import pandas as pd
import plotly.express as px
import streamlit as st

# ----------------------------------------------------------------------------
# CONSTANTES
# ----------------------------------------------------------------------------
NOMBRE_PORTAL = "LOLA DECO STUDIO"
ESLOGAN = "Inventario y alquiler de decoración para eventos e interiores"
TIPO_EMPRESA = "Inventario y alquiler de decoración para eventos (mobiliario, arcos, luces y arreglos)"
PROBLEMATICA = (
    "Falta de control en bodegas y cruces de pedidos: se pierde disponibilidad, "
    "se sobreasigna inventario y se dificulta saber qué hay, qué está prestado, "
    "qué vuelve y qué se necesita por evento."
)
OBJETIVO = (
    "Controlar inventario por bodega, validar disponibilidad por fechas, evitar "
    "cruces de pedidos, registrar prestamos/devoluciones y generar alertas y reportes."
)

PAGINAS = [
    "Inicio",
    "Panel de control",
    "Inventario",
    "Pedidos / Alquileres",
    "Operaciones",
    "Reportes",
    "Acerca de",
]

CATEGORIAS_INVENTARIO = ["Mobiliario", "Arcos", "Luces", "Arreglos"]
ESTADOS_ALQUILER = ["Solicitado", "Confirmado", "En montaje", "En curso", "Finalizado", "Cancelado"]
ESTADOS_ACTIVOS = {"Solicitado", "Confirmado", "En montaje", "En curso"}
ESTADOS_CERRADOS = {"Finalizado", "Cancelado"}

MONEDA = "$"
MONEDA_CODIGO = "COP"
MONTO_MAX = 1_000_000_000.0
CANTIDAD_MAX = 1_000_000
TEXTO_MAX_LEN = 200
ID_MAX_LEN = 40

CLAVE_INVENTARIO = "inventario"
CLAVE_ALQUILERES = "alquileres"
CLAVE_MENU = "menu_navegacion"

COLOR_PRIMARIO = "#C2553F"
COLOR_SECUNDARIO = "#C97B5A"          # terracota más clara; no café oscuro
COLOR_ACENTO = "#E0A458"
COLOR_FONDO = "#FBF4EC"
COLOR_TARJETA = "#FFFFFF"
COLOR_TEXTO = "#3A2E28"               # marrón oscuro para contraste (no negro puro)
COLOR_SUAVE = "#7C6A60"
COLOR_ERROR = "#B3261E"
COLOR_EXITO = "#1E7F4F"
COLOR_CAJA = "#FFF8EF"                # recuadro crema claro
COLOR_CAJA_SUAVE = "#F3E3D3"          # recuadro terracota-crema muy claro
COLOR_SIDEBAR = "#F7E7D8"             # menú lateral claro, no café/negro

RUTA_LOGO_USUARIO = Path(__file__).with_name("logo_usuario.png")

COLUMNAS_INVENTARIO = [
    "id", "nombre", "categoria", "cantidad_total", "stock_minimo",
    "ubicacion_bodega", "precio_alquiler_dia", "costo_reposicion", "estado",
]
COLUMNAS_ALQUILER = [
    "alquiler_id", "pedido_id", "item_id", "cliente", "evento",
    "fecha_salida", "fecha_retorno", "cantidad", "estado", "notas",
]
COLUMNAS_CALCULADAS_INVENTARIO = [
    "unidades_comprometidas_hoy", "unidades_disponibles_hoy", "stock_bajo",
]

# ----------------------------------------------------------------------------
# DATOS DE EJEMPLO (ficticios; no sensibles; no permanentes; no compartidos)
# ----------------------------------------------------------------------------
INVENTARIO_EJEMPLO: list[dict[str, Any]] = [
    {"id": "INV-001", "nombre": "Silla Tiffany dorada", "categoria": "Mobiliario", "cantidad_total": 120, "stock_minimo": 20, "ubicacion_bodega": "Bodega A / estante S1", "precio_alquiler_dia": 8_000.0, "costo_reposicion": 95_000.0, "estado": "Disponible"},
    {"id": "INV-002", "nombre": "Mesa alta rectangular", "categoria": "Mobiliario", "cantidad_total": 18, "stock_minimo": 4, "ubicacion_bodega": "Bodega A / pasillo M", "precio_alquiler_dia": 28_000.0, "costo_reposicion": 420_000.0, "estado": "Disponible"},
    {"id": "INV-003", "nombre": "Sofá modular lounge", "categoria": "Mobiliario", "cantidad_total": 12, "stock_minimo": 3, "ubicacion_bodega": "Bodega B / lounge", "precio_alquiler_dia": 65_000.0, "costo_reposicion": 850_000.0, "estado": "Disponible"},
    {"id": "INV-004", "nombre": "Arco floral clásico", "categoria": "Arcos", "cantidad_total": 6, "stock_minimo": 1, "ubicacion_bodega": "Bodega C / arcos", "precio_alquiler_dia": 180_000.0, "costo_reposicion": 750_000.0, "estado": "Disponible"},
    {"id": "INV-005", "nombre": "Arco metálico moderno", "categoria": "Arcos", "cantidad_total": 4, "stock_minimo": 1, "ubicacion_bodega": "Bodega C / arcos", "precio_alquiler_dia": 220_000.0, "costo_reposicion": 980_000.0, "estado": "Disponible"},
    {"id": "INV-006", "nombre": "Kit luces cálidas LED", "categoria": "Luces", "cantidad_total": 30, "stock_minimo": 8, "ubicacion_bodega": "Bodega B / electricidad", "precio_alquiler_dia": 35_000.0, "costo_reposicion": 180_000.0, "estado": "Disponible"},
    {"id": "INV-007", "nombre": "Panel de luz ambiental", "categoria": "Luces", "cantidad_total": 8, "stock_minimo": 2, "ubicacion_bodega": "Bodega B / electricidad", "precio_alquiler_dia": 75_000.0, "costo_reposicion": 450_000.0, "estado": "Disponible"},
    {"id": "INV-008", "nombre": "Centro de mesa floral", "categoria": "Arreglos", "cantidad_total": 80, "stock_minimo": 15, "ubicacion_bodega": "Bodega D / arreglos", "precio_alquiler_dia": 22_000.0, "costo_reposicion": 45_000.0, "estado": "Disponible"},
    {"id": "INV-009", "nombre": "Arreglo de entrada grande", "categoria": "Arreglos", "cantidad_total": 10, "stock_minimo": 2, "ubicacion_bodega": "Bodega D / arreglos", "precio_alquiler_dia": 120_000.0, "costo_reposicion": 250_000.0, "estado": "Disponible"},
    {"id": "INV-010", "nombre": "Carpeta de entrada plegadiza", "categoria": "Mobiliario", "cantidad_total": 5, "stock_minimo": 1, "ubicacion_bodega": "Bodega A / accesorios", "precio_alquiler_dia": 45_000.0, "costo_reposicion": 300_000.0, "estado": "Disponible"},
]

ALQUILERES_EJEMPLO: list[dict[str, Any]] = [
    {"alquiler_id": "ALQ-001", "pedido_id": "PED-001", "item_id": "INV-001", "cliente": "Cliente ficticio: Martínez", "evento": "Boda Jardín", "fecha_salida": "2026-12-12", "fecha_retorno": "2026-12-14", "cantidad": 60, "estado": "Confirmado", "notas": "Entrega 8:00 am"},
    {"alquiler_id": "ALQ-002", "pedido_id": "PED-001", "item_id": "INV-006", "cliente": "Cliente ficticio: Martínez", "evento": "Boda Jardín", "fecha_salida": "2026-12-12", "fecha_retorno": "2026-12-14", "cantidad": 12, "estado": "Confirmado", "notas": "Prueba de luces"},
    {"alquiler_id": "ALQ-003", "pedido_id": "PED-002", "item_id": "INV-001", "cliente": "Cliente ficticio: Café Aurora", "evento": "Congreso", "fecha_salida": "2026-12-13", "fecha_retorno": "2026-12-15", "cantidad": 40, "estado": "Solicitado", "notas": "Revisar cruce de sillas"},
    {"alquiler_id": "ALQ-004", "pedido_id": "PED-002", "item_id": "INV-005", "cliente": "Cliente ficticio: Café Aurora", "evento": "Congreso", "fecha_salida": "2026-12-13", "fecha_retorno": "2026-12-15", "cantidad": 2, "estado": "Solicitado", "notas": ""},
    {"alquiler_id": "ALQ-005", "pedido_id": "PED-003", "item_id": "INV-008", "cliente": "Cliente ficticio: Boutique Luna", "evento": "Lanzamiento", "fecha_salida": "2026-12-05", "fecha_retorno": "2026-12-05", "cantidad": 40, "estado": "En curso", "notas": "Centros blancos"},
    {"alquiler_id": "ALQ-006", "pedido_id": "PED-004", "item_id": "INV-004", "cliente": "Cliente ficticio: Ana y Carlos", "evento": "Baby shower", "fecha_salida": "2027-01-09", "fecha_retorno": "2027-01-09", "cantidad": 1, "estado": "Solicitado", "notas": ""},
    {"alquiler_id": "ALQ-007", "pedido_id": "PED-005", "item_id": "INV-007", "cliente": "Cliente ficticio: Innova Tech", "evento": "Activación marca", "fecha_salida": "2026-12-20", "fecha_retorno": "2026-12-20", "cantidad": 4, "estado": "Confirmado", "notas": ""},
    {"alquiler_id": "ALQ-008", "pedido_id": "PED-006", "item_id": "INV-002", "cliente": "Cliente ficticio: Café Aurora", "evento": "Cóctel", "fecha_salida": "2026-11-28", "fecha_retorno": "2026-11-29", "cantidad": 6, "estado": "Finalizado", "notas": "Devuelto completo"},
]

# ----------------------------------------------------------------------------
# ESTILOS CSS PURO (sin JavaScript)
# ----------------------------------------------------------------------------
def inyectar_estilos() -> None:
    st.markdown(
        f"""
        <style>
        /* =========================================================
           CONTRASTE GLOBAL: cajas/recuadros CLAROS + texto OSCURO.
           Nada negro/café oscuro; paleta terracota + crema.
           ========================================================= */
        .stApp {{ background-color:{COLOR_FONDO}; color:{COLOR_TEXTO}; }}
        h1, h2, h3, h4, h5, h6 {{ color:{COLOR_PRIMARIO}; font-weight:700; }}
        p, li, label, span {{ color:{COLOR_TEXTO}; }}

        /* Tipografía lettering SOLO para títulos y subtítulos.
           El resto (párrafos, menú, labels, inputs, botones) conserva fuente normal. */
        .stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp h5, .stApp h6,
        section[data-testid="stSidebar"] h1, section[data-testid="stSidebar"] h2,
        section[data-testid="stSidebar"] h3, section[data-testid="stSidebar"] h4 {{
            font-family:"leterin", "Lettering", "Segoe Script", "Brush Script MT",
                        "Snell Roundhand", "Apple Chancery", "Lucida Handwriting",
                        "Comic Sans MS", cursive !important;
        }}

        /* Menú lateral: color terracota original + texto blanco contrastado */
        section[data-testid="stSidebar"] {{
            background-color:{COLOR_PRIMARIO}; color:#FFFFFF;
            border-right:1px solid rgba(255,255,255,0.18);
        }}
        section[data-testid="stSidebar"] * {{ color:#FFFFFF; opacity:1 !important; }}
        section[data-testid="stSidebar"] h1, section[data-testid="stSidebar"] h2,
        section[data-testid="stSidebar"] h3 {{ color:#FFFFFF !important; }}
        section[data-testid="stSidebar"] hr {{ border-color:rgba(255,255,255,0.25); }}
        section[data-testid="stSidebar"] input,
        section[data-testid="stSidebar"] textarea,
        section[data-testid="stSidebar"] select {{
            background-color:#FFFFFF !important; color:{COLOR_TEXTO} !important;
            -webkit-text-fill-color:{COLOR_TEXTO} !important; border:1px solid rgba(194,85,63,0.30) !important;
        }}

        /* Recuadros generales */
        .hero {{ background:{COLOR_TARJETA}; color:{COLOR_TEXTO}; border-radius:14px; padding:18px 20px; margin-bottom:14px; }}
        .hero h1 {{ margin:0; font-size:2.1rem; color:{COLOR_PRIMARIO}; }}
        .hero p {{ color:{COLOR_SUAVE}; margin:6px 0 0 0; }}
        .nota {{ background:{COLOR_CAJA}; color:{COLOR_TEXTO}; border-left:3px solid {COLOR_ACENTO}; border-radius:10px; padding:10px 12px; }}
        .nota * {{ color:{COLOR_TEXTO}; }}

        /* Tarjetas de métricas */
        div[data-testid="stMetric"] {{
            background:{COLOR_TARJETA}; color:{COLOR_TEXTO};
            border:1px solid rgba(194,85,63,0.16); border-left:4px solid {COLOR_PRIMARIO};
            border-radius:12px; padding:12px;
        }}
        div[data-testid="stMetric"] * {{ color:{COLOR_TEXTO} !important; opacity:1 !important; }}
        div[data-testid="stMetricLabel"] *, div[data-testid="stMetricLabel"] {{ color:{COLOR_PRIMARIO} !important; }}
        div[data-testid="stMetricValue"] *, div[data-testid="stMetricValue"] {{ color:{COLOR_TEXTO} !important; }}

        /* Formularios / recuadros */
        .stForm {{ background:{COLOR_TARJETA}; color:{COLOR_TEXTO}; border:1px solid rgba(194,85,63,0.14); border-radius:12px; padding:14px; }}
        .stForm * {{ color:{COLOR_TEXTO}; }}
        .stForm h1, .stForm h2, .stForm h3, .stForm h4 {{ color:{COLOR_PRIMARIO} !important; }}
        .stForm input, .stForm textarea, .stForm select {{
            background-color:#FFFFFF !important; color:{COLOR_TEXTO} !important; -webkit-text-fill-color:{COLOR_TEXTO} !important;
        }}

        /* Botones oscuros -> ahora claros + texto oscuro */
        .stApp .stButton > button,
        .stApp .stFormSubmitButton > button {{
            background-color:{COLOR_CAJA_SUAVE} !important;
            color:{COLOR_TEXTO} !important;
            border:1px solid rgba(194,85,63,0.22) !important;
            border-radius:8px; font-weight:650;
        }}
        .stApp .stButton > button:hover,
        .stApp .stFormSubmitButton > button:hover {{
            background-color:{COLOR_ACENTO} !important;
            color:{COLOR_TEXTO} !important;
            border-color:{COLOR_ACENTO} !important;
        }}
        .stApp .stButton > button *, .stApp .stFormSubmitButton > button * {{ color:{COLOR_TEXTO} !important; }}
        .stApp .stFormSubmitButton > button {{
            background-color:{COLOR_SECUNDARIO} !important; color:{COLOR_TEXTO} !important; border:none !important; border-radius:8px; font-weight:650;
        }}
        .stApp .stFormSubmitButton > button:hover {{ background-color:{COLOR_CAJA_SUAVE} !important; color:{COLOR_TEXTO} !important; }}
        .stApp .stDownloadButton > button {{
            background:{COLOR_ACENTO} !important; color:{COLOR_TEXTO} !important; border:none; border-radius:8px; font-weight:650;
        }}
        .stApp .stDownloadButton > button * {{ color:{COLOR_TEXTO} !important; }}
        .stApp button:disabled {{ opacity:0.65; }}

        /* Alertas / mensajes: fondos claros + texto oscuro */
        .stApp [data-testid="stAlert"],
        .stApp [data-testid="stAlert"] *,
        .stApp .stAlert, .stApp .stAlert *,
        .stApp [data-testid="stSuccess"], .stApp [data-testid="stSuccess"] *,
        .stApp [data-testid="stWarning"], .stApp [data-testid="stWarning"] *,
        .stApp [data-testid="stError"], .stApp [data-testid="stError"] *,
        .stApp [data-testid="stInfo"], .stApp [data-testid="stInfo"] * {{
            color:{COLOR_TEXTO} !important; opacity:1 !important;
        }}
        .stApp [data-testid="stAlert"] {{ border-color:rgba(194,85,63,0.20); }}
        /* Alertas REALES Streamlit: estilo vive en stAlertContainer / stAlertContent* */
        .stApp .stAlert, .stApp .stAlertContainer,
        .stApp [data-testid="stAlert"], .stApp [data-testid="stAlertContainer"] {{
            background-color:#FFF4D6 !important; color:{COLOR_TEXTO} !important; border-color:#E0A458 !important;
        }}
        .stApp [data-testid="stAlertContentWarning"],
        .stApp [data-testid="stAlertContentSuccess"],
        .stApp [data-testid="stAlertContentError"],
        .stApp [data-testid="stAlertContentInfo"],
        .stApp [data-testid="stAlertContentWarning"] *,
        .stApp [data-testid="stAlertContentSuccess"] *,
        .stApp [data-testid="stAlertContentError"] *,
        .stApp [data-testid="stAlertContentInfo"] * {{
            color:{COLOR_TEXTO} !important;
        }}
        .stApp .stAlertContainer[data-testid="stAlertContainer"] {{ background-color:#FFF4D6 !important; }}
        /* Success/error específicos conservando contraste */
        .stApp [data-testid="stAlertContentSuccess"],
        .stApp [data-testid="stAlertContentSuccess"] * {{
            /* no sobreescribir texto; el contenedor externo se pinta abajo */
        }}
        /* Cruces de pedidos: contenedor key + clase + borde claro */
        .stApp .st-key-cruces_pedidos,
        .stApp .cruces-pedidos,
        .stApp .cruces-pedidos-caja {{
            background-color:#FFF4D6 !important; border:1px solid #E0A458 !important; border-radius:10px;
            padding:10px; color:{COLOR_TEXTO} !important;
        }}
        .stApp .st-key-cruces_pedidos *,
        .stApp .cruces-pedidos * {{ color:{COLOR_TEXTO} !important; }}

        /* Bloques de código / recuadros técnicos no negros */
        .stApp [data-testid="stCodeBlock"],
        .stApp pre {{
            background-color:{COLOR_CAJA} !important; color:{COLOR_TEXTO} !important;
            border:1px solid rgba(194,85,63,0.16); border-radius:10px;
        }}
        .stApp [data-testid="stCodeBlock"] code,
        .stApp [data-testid="stCodeBlock"] code *,
        .stApp pre code, .stApp pre code * {{
            background-color:transparent !important; color:{COLOR_TEXTO} !important;
        }}
        .stApp code {{ background-color:rgba(194,85,63,0.08); color:{COLOR_PRIMARIO}; }}

        /* Inputs y placeholders */
        .stApp input, .stApp textarea, .stApp select {{
            background-color:#FFFFFF !important; color:{COLOR_TEXTO} !important;
            -webkit-text-fill-color:{COLOR_TEXTO} !important; caret-color:{COLOR_TEXTO} !important;
        }}
        .stApp input::placeholder, .stApp textarea::placeholder {{ color:#6B5A52 !important; opacity:1 !important; }}

        /* Tablas con texto oscuro sobre claro */
        .stApp table, .stApp .stTable, .stApp [data-testid="stTable"], .stApp [data-testid="stDataFrame"] {{
            background-color:#FFFFFF; color:{COLOR_TEXTO};
        }}
        .stApp table th, .stApp table td {{ color:{COLOR_TEXTO} !important; border-color:rgba(194,85,63,0.18); }}
        .stApp table th {{ background-color:{COLOR_CAJA_SUAVE}; color:{COLOR_PRIMARIO} !important; }}
        </style>
        """,
        unsafe_allow_html=True,
    )

# ----------------------------------------------------------------------------
# VALIDACIÓN
# ----------------------------------------------------------------------------
def texto_limpio(valor: Any) -> str:
    return "" if valor is None else str(valor).strip()


def es_vacio(valor: Any) -> bool:
    return texto_limpio(valor) == ""


def normalizar_id(valor: Any) -> str:
    return texto_limpio(valor).upper()


def a_entero(valor: Any, nombre: str = "valor", minimo: int | None = None, maximo: int | None = None) -> int:
    if valor is None or (isinstance(valor, str) and valor.strip() == ""):
        raise ValueError(f"El campo '{nombre}' es obligatorio.")
    if isinstance(valor, bool):
        raise ValueError(f"El campo '{nombre}' debe ser entero, no booleano.")
    try:
        numero_float = float(valor)
    except (TypeError, ValueError):
        raise ValueError(f"El campo '{nombre}' debe ser número entero.") from None
    if not math.isfinite(numero_float) or not numero_float.is_integer():
        raise ValueError(f"El campo '{nombre}' debe ser entero finito.")
    numero = int(numero_float)
    if minimo is not None and numero < minimo:
        raise ValueError(f"El campo '{nombre}' debe ser >= {minimo}.")
    if maximo is not None and numero > maximo:
        raise ValueError(f"El campo '{nombre}' debe ser <= {maximo}.")
    return numero


def a_flotante(valor: Any, nombre: str = "valor", minimo: float | None = None, maximo: float | None = None) -> float:
    if valor is None or (isinstance(valor, str) and valor.strip() == ""):
        raise ValueError(f"El campo '{nombre}' es obligatorio.")
    if isinstance(valor, bool):
        raise ValueError(f"El campo '{nombre}' debe ser decimal, no booleano.")
    try:
        numero = float(valor)
    except (TypeError, ValueError):
        raise ValueError(f"El campo '{nombre}' debe ser número decimal.") from None
    if not math.isfinite(numero):
        raise ValueError(f"El campo '{nombre}' debe ser finito.")
    if minimo is not None and numero < minimo:
        raise ValueError(f"El campo '{nombre}' debe ser >= {minimo}.")
    if maximo is not None and numero > maximo:
        raise ValueError(f"El campo '{nombre}' debe ser <= {maximo}.")
    return numero


def validar_fecha_iso(valor: Any, nombre: str = "Fecha") -> str:
    if isinstance(valor, datetime):
        return valor.date().isoformat()
    if isinstance(valor, date):
        return valor.isoformat()
    texto = texto_limpio(valor)
    if not texto:
        raise ValueError(f"El campo '{nombre}' es obligatorio.")
    try:
        d = datetime.strptime(texto, "%Y-%m-%d").date()
    except ValueError:
        raise ValueError(f"El campo '{nombre}' debe tener formato AAAA-MM-DD válido.") from None
    return d.isoformat()


def id_existe(registros: list[dict], id_valor: Any, campo: str = "id", ignorar_id: str | None = None) -> bool:
    buscado = normalizar_id(id_valor)
    ignorar = normalizar_id(ignorar_id) if ignorar_id is not None else None
    for registro in registros:
        actual = normalizar_id(registro.get(campo))
        if actual == buscado and actual != ignorar:
            return True
    return False

# ----------------------------------------------------------------------------
# INVENTARIO: validación + CRUD puro (no muta datos si hay error)
# ----------------------------------------------------------------------------
def validar_item_inventario(datos: dict[str, Any], inventario: list[dict], id_original: str | None = None) -> dict[str, Any]:
    if es_vacio(datos.get("id")):
        raise ValueError("El id de inventario es obligatorio.")
    if es_vacio(datos.get("nombre")):
        raise ValueError("El nombre del item es obligatorio.")
    id_limpio = normalizar_id(datos.get("id"))
    if len(id_limpio) > ID_MAX_LEN:
        raise ValueError(f"El id no puede superar {ID_MAX_LEN} caracteres.")
    if id_existe(inventario, id_limpio, campo="id", ignorar_id=id_original):
        raise ValueError(f"Identificador duplicado: '{id_limpio}'.")

    categoria = texto_limpio(datos.get("categoria"))
    if categoria not in CATEGORIAS_INVENTARIO:
        raise ValueError(f"Categoría inválida. Opciones: {', '.join(CATEGORIAS_INVENTARIO)}.")

    cantidad_total = a_entero(datos.get("cantidad_total"), "Cantidad total", minimo=0, maximo=CANTIDAD_MAX)
    stock_minimo = a_entero(datos.get("stock_minimo"), "Stock mínimo", minimo=0, maximo=CANTIDAD_MAX)
    if stock_minimo > cantidad_total:
        raise ValueError("Operación inconsistente: stock mínimo no puede superar cantidad total.")

    precio_alquiler_dia = a_flotante(datos.get("precio_alquiler_dia"), "Precio alquiler/día", minimo=0.0, maximo=MONTO_MAX)
    costo_reposicion = a_flotante(datos.get("costo_reposicion"), "Costo reposición", minimo=0.0, maximo=MONTO_MAX)
    ubicacion = texto_limpio(datos.get("ubicacion_bodega"))
    if es_vacio(ubicacion):
        raise ValueError("Ubicación en bodega es obligatoria.")
    if len(ubicacion) > TEXTO_MAX_LEN:
        raise ValueError("Ubicación demasiado larga.")

    return {
        "id": id_limpio,
        "nombre": texto_limpio(datos.get("nombre"))[:TEXTO_MAX_LEN],
        "categoria": categoria,
        "cantidad_total": cantidad_total,
        "stock_minimo": stock_minimo,
        "ubicacion_bodega": ubicacion,
        "precio_alquiler_dia": round(precio_alquiler_dia, 2),
        "costo_reposicion": round(costo_reposicion, 2),
        "estado": texto_limpio(datos.get("estado")) or "Disponible",
    }


def crear_item_inventario(inventario: list[dict], datos: dict[str, Any]) -> list[dict]:
    nuevo = validar_item_inventario(datos, inventario, id_original=None)
    return deepcopy(inventario) + [nuevo]


def editar_item_inventario(inventario: list[dict], id_original: str, datos: dict[str, Any]) -> list[dict]:
    objetivo = normalizar_id(id_original)
    nueva = deepcopy(inventario)
    for i, item in enumerate(nueva):
        if normalizar_id(item.get("id")) == objetivo:
            nueva[i] = validar_item_inventario(datos, inventario, id_original=objetivo)
            return nueva
    raise ValueError(f"No existe inventario con id '{objetivo}'.")


def eliminar_item_inventario(inventario: list[dict], item_id: Any, alquileres: list[dict], confirmado: bool) -> list[dict]:
    if not confirmado:
        raise ValueError("Debes confirmar la eliminación; no se modifica nada.")
    objetivo = normalizar_id(item_id)
    if not objetivo:
        raise ValueError("Id de inventario obligatorio.")
    # No permitir borrar item con alquileres activos referenciando su bodega/pedido
    activos = [a for a in alquileres if normalizar_id(a.get("item_id")) == objetivo and a.get("estado") in ESTADOS_ACTIVOS]
    if activos:
        raise ValueError("No se puede eliminar un item con alquileres activos; cancela o finaliza pedidos primero.")
    nueva = [i for i in deepcopy(inventario) if normalizar_id(i.get("id")) != objetivo]
    if len(nueva) == len(inventario):
        raise ValueError(f"No existe inventario con id '{objetivo}'.")
    return nueva

# ----------------------------------------------------------------------------
# DISPONIBILIDAD + CRUCES DE PEDIDOS
# ----------------------------------------------------------------------------
def _fecha_orden(fecha_iso: str) -> date:
    return date.fromisoformat(validar_fecha_iso(fecha_iso))


def rangos_se_traslapan(inicio_a: str, fin_a: str, inicio_b: str, fin_b: str) -> bool:
    """Solapamiento inclusivo de fechas; operador relacional + condicional."""
    a1, a2 = _fecha_orden(inicio_a), _fecha_orden(fin_a)
    b1, b2 = _fecha_orden(inicio_b), _fecha_orden(fin_b)
    return a1 <= b2 and b1 <= a2


def unidades_comprometidas(
    item_id: Any,
    alquileres: list[dict],
    fecha_salida: str | None = None,
    fecha_retorno: str | None = None,
    ignorar_alquiler_id: str | None = None,
) -> int:
    """Suma unidades activas que se traslapan con el rango. Cancelado/Finalizado no consume."""
    objetivo = normalizar_id(item_id)
    ignorar = normalizar_id(ignorar_alquiler_id) if ignorar_alquiler_id is not None else None
    total = 0
    for a in alquileres:
        if normalizar_id(a.get("item_id")) != objetivo:
            continue
        if normalizar_id(a.get("alquiler_id")) == ignorar:
            continue
        if a.get("estado") not in ESTADOS_ACTIVOS:
            continue
        if fecha_salida is not None and fecha_retorno is not None:
            try:
                if not rangos_se_traslapan(str(a.get("fecha_salida")), str(a.get("fecha_retorno")), fecha_salida, fecha_retorno):
                    continue
            except ValueError:
                continue
        total += a_entero(a.get("cantidad", 0), "Cantidad", minimo=0, maximo=CANTIDAD_MAX)
    return total


def calcular_disponibilidad(
    item: dict,
    alquileres: list[dict],
    fecha_salida: str | None = None,
    fecha_retorno: str | None = None,
    ignorar_alquiler_id: str | None = None,
) -> int:
    total = a_entero(item.get("cantidad_total", 0), "Cantidad total", minimo=0, maximo=CANTIDAD_MAX)
    comprometidas = unidades_comprometidas(item.get("id"), alquileres, fecha_salida, fecha_retorno, ignorar_alquiler_id)
    return max(0, total - comprometidas)


def detectar_cruces_pedidos(inventario: list[dict], alquileres: list[dict]) -> list[dict[str, Any]]:
    """Detecta sobreasignación: unidades activas solapadas > cantidad_total."""
    cruces = []
    items = {normalizar_id(i.get("id")): i for i in inventario}
    for a in alquileres:
        if a.get("estado") not in ESTADOS_ACTIVOS:
            continue
        item = items.get(normalizar_id(a.get("item_id")))
        if item is None:
            cruces.append({"alquiler_id": a.get("alquiler_id"), "item_id": a.get("item_id"), "problema": "item inexistente"})
            continue
        comprometidas = unidades_comprometidas(item.get("id"), alquileres, str(a.get("fecha_salida")), str(a.get("fecha_retorno")))
        total = a_entero(item.get("cantidad_total", 0), "Cantidad total", minimo=0, maximo=CANTIDAD_MAX)
        if comprometidas > total:
            cruces.append({
                "alquiler_id": a.get("alquiler_id"),
                "pedido_id": a.get("pedido_id"),
                "item_id": item.get("id"),
                "comprometidas": comprometidas,
                "total": total,
                "exceso": comprometidas - total,
                "fecha_salida": a.get("fecha_salida"),
                "fecha_retorno": a.get("fecha_retorno"),
            })
    return cruces

# ----------------------------------------------------------------------------
# ALQUILERES: validación + CRUD + operaciones puras
# ----------------------------------------------------------------------------
def validar_alquiler(
    datos: dict[str, Any],
    inventario: list[dict],
    alquileres: list[dict],
    alquiler_id_original: str | None = None,
) -> dict[str, Any]:
    if not inventario:
        raise ValueError("No hay inventario (lista vacía); no se puede crear alquiler.")
    if es_vacio(datos.get("alquiler_id")):
        raise ValueError("alquiler_id es obligatorio.")
    if es_vacio(datos.get("pedido_id")):
        raise ValueError("pedido_id es obligatorio.")
    if es_vacio(datos.get("item_id")):
        raise ValueError("item_id es obligatorio.")
    if es_vacio(datos.get("cliente")):
        raise ValueError("cliente es obligatorio.")
    if es_vacio(datos.get("evento")):
        raise ValueError("evento es obligatorio.")

    alquiler_id = normalizar_id(datos.get("alquiler_id"))
    pedido_id = normalizar_id(datos.get("pedido_id"))
    item_id = normalizar_id(datos.get("item_id"))
    if id_existe(alquileres, alquiler_id, campo="alquiler_id", ignorar_id=alquiler_id_original):
        raise ValueError(f"Identificador de alquiler duplicado: '{alquiler_id}'.")

    item = next((i for i in inventario if normalizar_id(i.get("id")) == item_id), None)
    if item is None:
        raise ValueError(f"No existe item de inventario '{item_id}'.")

    fecha_salida = validar_fecha_iso(datos.get("fecha_salida"), "Fecha salida")
    fecha_retorno = validar_fecha_iso(datos.get("fecha_retorno"), "Fecha retorno")
    if _fecha_orden(fecha_retorno) < _fecha_orden(fecha_salida):
        raise ValueError("Operación inconsistente: fecha_retorno no puede ser anterior a fecha_salida.")

    cantidad = a_entero(datos.get("cantidad"), "Cantidad", minimo=1, maximo=CANTIDAD_MAX)
    estado = texto_limpio(datos.get("estado")) or "Solicitado"
    if estado not in ESTADOS_ALQUILER:
        raise ValueError(f"Estado inválido. Opciones: {', '.join(ESTADOS_ALQUILER)}.")

    # Control anti-cruce de pedidos / bodegas: si está activo, verificar disponibilidad en el rango.
    if estado in ESTADOS_ACTIVOS:
        disponibles = calcular_disponibilidad(
            item, alquileres, fecha_salida, fecha_retorno, ignorar_alquiler_id=alquiler_id_original
        )
        if cantidad > disponibles:
            raise ValueError(
                f"Cruce de pedido / stock insuficiente para '{item_id}' en {fecha_salida}..{fecha_retorno}: "
                f"solicitas {cantidad}, disponibles {disponibles}."
            )

    return {
        "alquiler_id": alquiler_id,
        "pedido_id": pedido_id,
        "item_id": item_id,
        "cliente": texto_limpio(datos.get("cliente"))[:TEXTO_MAX_LEN],
        "evento": texto_limpio(datos.get("evento"))[:TEXTO_MAX_LEN],
        "fecha_salida": fecha_salida,
        "fecha_retorno": fecha_retorno,
        "cantidad": cantidad,
        "estado": estado,
        "notas": texto_limpio(datos.get("notas"))[:TEXTO_MAX_LEN],
    }


def crear_alquiler(inventario: list[dict], alquileres: list[dict], datos: dict[str, Any]) -> list[dict]:
    nuevo = validar_alquiler(datos, inventario, alquileres, alquiler_id_original=None)
    return deepcopy(alquileres) + [nuevo]


def editar_alquiler(inventario: list[dict], alquileres: list[dict], alquiler_id_original: str, datos: dict[str, Any]) -> list[dict]:
    objetivo = normalizar_id(alquiler_id_original)
    nueva = deepcopy(alquileres)
    for i, a in enumerate(nueva):
        if normalizar_id(a.get("alquiler_id")) == objetivo:
            nueva[i] = validar_alquiler(datos, inventario, alquileres, alquiler_id_original=objetivo)
            return nueva
    raise ValueError(f"No existe alquiler '{objetivo}'.")


def eliminar_alquiler(alquileres: list[dict], alquiler_id: Any, confirmado: bool) -> list[dict]:
    if not confirmado:
        raise ValueError("Debes confirmar la eliminación; no se modifica nada.")
    objetivo = normalizar_id(alquiler_id)
    nueva = [a for a in deepcopy(alquileres) if normalizar_id(a.get("alquiler_id")) != objetivo]
    if len(nueva) == len(alquileres):
        raise ValueError(f"No existe alquiler '{objetivo}'.")
    return nueva


def actualizar_estado_alquiler(alquileres: list[dict], alquiler_id: Any, nuevo_estado: str) -> list[dict]:
    """Cambia estado sin alterar si la operación es inválida. Finalizado/Cancelado cierran consumo."""
    objetivo = normalizar_id(alquiler_id)
    estado = texto_limpio(nuevo_estado)
    if estado not in ESTADOS_ALQUILER:
        raise ValueError(f"Estado inválido. Opciones: {', '.join(ESTADOS_ALQUILER)}.")
    nueva = deepcopy(alquileres)
    for a in nueva:
        if normalizar_id(a.get("alquiler_id")) == objetivo:
            if a.get("estado") == estado:
                raise ValueError("No-op inconsistente: el alquiler ya está en ese estado.")
            a["estado"] = estado
            return nueva
    raise ValueError(f"No existe alquiler '{objetivo}'.")


def registrar_devolucion(alquileres: list[dict], alquiler_id: Any) -> list[dict]:
    """Operación 2: registrar devolución -> estado Finalizado; libera inventario."""
    objetivo = normalizar_id(alquiler_id)
    nueva = deepcopy(alquileres)
    for a in nueva:
        if normalizar_id(a.get("alquiler_id")) == objetivo:
            if a.get("estado") in ESTADOS_CERRADOS:
                raise ValueError("El alquiler ya está cerrado/cancelado; no se puede devolver otra vez.")
            a["estado"] = "Finalizado"
            return nueva
    raise ValueError(f"No existe alquiler '{objetivo}'.")

# ----------------------------------------------------------------------------
# DATAFRAMES + KPI + ALERTAS + CSV
# ----------------------------------------------------------------------------
def construir_dataframe_inventario(inventario: list[dict], alquileres: list[dict], hoy: date | None = None) -> pd.DataFrame:
    if not inventario:
        return pd.DataFrame(columns=COLUMNAS_INVENTARIO + COLUMNAS_CALCULADAS_INVENTARIO)
    hoy = hoy or date.today()
    dia = hoy.isoformat()
    filas = []
    for item in inventario:
        comprometidas = unidades_comprometidas(item.get("id"), alquileres, dia, dia)
        total = int(item.get("cantidad_total", 0) or 0)
        disponibles = max(0, total - comprometidas)
        stock_min = int(item.get("stock_minimo", 0) or 0)
        fila = {k: item.get(k) for k in COLUMNAS_INVENTARIO}
        fila.update({
            "unidades_comprometidas_hoy": comprometidas,
            "unidades_disponibles_hoy": disponibles,
            "stock_bajo": bool(disponibles <= stock_min),
        })
        filas.append(fila)
    return pd.DataFrame(filas, columns=COLUMNAS_INVENTARIO + COLUMNAS_CALCULADAS_INVENTARIO)


def construir_dataframe_alquileres(alquileres: list[dict]) -> pd.DataFrame:
    if not alquileres:
        return pd.DataFrame(columns=COLUMNAS_ALQUILER)
    return pd.DataFrame(alquileres, columns=COLUMNAS_ALQUILER)


def calcular_indicadores(inventario: list[dict], alquileres: list[dict], hoy: date | None = None) -> dict[str, float]:
    hoy = hoy or date.today()
    df_inv = construir_dataframe_inventario(inventario, alquileres, hoy)
    total_items = len(inventario)
    total_unidades = int(df_inv["cantidad_total"].sum()) if not df_inv.empty else 0
    disponibles = int(df_inv["unidades_disponibles_hoy"].sum()) if not df_inv.empty else 0
    comprometidas = int(df_inv["unidades_comprometidas_hoy"].sum()) if not df_inv.empty else 0
    activos = len([a for a in alquileres if a.get("estado") in ESTADOS_ACTIVOS])
    cruces = len(detectar_cruces_pedidos(inventario, alquileres))
    stock_bajo = int(df_inv["stock_bajo"].sum()) if not df_inv.empty else 0
    return {
        "total_items": float(total_items),
        "total_unidades": float(total_unidades),
        "unidades_disponibles": float(disponibles),
        "unidades_comprometidas": float(comprometidas),
        "alquileres_activos": float(activos),
        "cruces_pedidos": float(cruces),
        "stock_bajo": float(stock_bajo),
    }


def generar_alertas(inventario: list[dict], alquileres: list[dict], hoy: date | None = None) -> list[str]:
    alertas = []
    if not inventario:
        alertas.append("Inventario vacío (lista vacía). Carga items en bodega.")
    if not alquileres:
        alertas.append("No hay alquileres registrados.")
    df = construir_dataframe_inventario(inventario, alquileres, hoy)
    for _, fila in df[df["stock_bajo"]].iterrows():
        alertas.append(f"Stock bajo: {fila['id']} {fila['nombre']} disponible {fila['unidades_disponibles_hoy']} <= mínimo {fila['stock_minimo']}.")
    for cruce in detectar_cruces_pedidos(inventario, alquileres):
        alertas.append(f"Cruce de pedido: {cruce.get('alquiler_id')} item {cruce.get('item_id')} exceso {cruce.get('exceso', 'n/a')}.")
    return alertas


def construir_csv(df: pd.DataFrame) -> bytes:
    if df is None:
        df = pd.DataFrame()
    return df.to_csv(index=False).encode("utf-8-sig")

# ----------------------------------------------------------------------------
# SESIÓN
# ----------------------------------------------------------------------------
def inicializar_estado() -> None:
    if CLAVE_INVENTARIO not in st.session_state:
        st.session_state[CLAVE_INVENTARIO] = deepcopy(INVENTARIO_EJEMPLO)
    if CLAVE_ALQUILERES not in st.session_state:
        st.session_state[CLAVE_ALQUILERES] = deepcopy(ALQUILERES_EJEMPLO)


def nota_sesion() -> None:
    st.caption("Datos ficticios. st.session_state. No permanentes. No compartidos entre usuarios. Sin base de datos externa.")

# ----------------------------------------------------------------------------
# MÓDULOS
# ----------------------------------------------------------------------------
def pagina_inicio() -> None:
    st.markdown(f"<div class='hero'><h1>{NOMBRE_PORTAL}</h1><p>{ESLOGAN}</p></div>", unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Empresa")
        st.write(f"**{NOMBRE_PORTAL}** es {TIPO_EMPRESA.lower()}.")
        st.subheader("Problemática")
        st.write(PROBLEMATICA)
    with c2:
        st.subheader("Objetivo")
        st.write(OBJETIVO)
        st.subheader("Categorías")
        for categoria in CATEGORIAS_INVENTARIO:
            st.markdown(f"- {categoria}")
    nota_sesion()


def pagina_dashboard() -> None:
    st.title("Panel de control")
    inventario = st.session_state[CLAVE_INVENTARIO]
    alquileres = st.session_state[CLAVE_ALQUILERES]
    ind = calcular_indicadores(inventario, alquileres)
    nota_sesion()

    # 4 indicadores calculados; lista vacía contemplada; no inventados.
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total items inventario", int(ind["total_items"]))
    c2.metric("Unidades totales", int(ind["total_unidades"]))
    c3.metric("Unidades disponibles hoy", int(ind["unidades_disponibles"]))
    c4.metric("Cruces de pedidos", int(ind["cruces_pedidos"]))
    st.caption(f"Alquileres activos: {int(ind['alquileres_activos'])} · Unidades comprometidas hoy: {int(ind['unidades_comprometidas'])} · Stock bajo: {int(ind['stock_bajo'])}")

    df_inv = construir_dataframe_inventario(inventario, alquileres)
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Inventario por categoría")
        if df_inv.empty:
            st.info("No hay inventario para graficar.")
        else:
            conteo = df_inv.groupby("categoria", as_index=False)["cantidad_total"].sum()
            fig = px.bar(conteo, x="categoria", y="cantidad_total", color="categoria", color_discrete_sequence=px.colors.qualitative.Set2, title="Unidades totales por categoría")
            st.plotly_chart(fig, width="stretch")
    with col2:
        st.subheader("Alquileres por estado")
        df_alq = construir_dataframe_alquileres(alquileres)
        if df_alq.empty:
            st.info("No hay alquileres para graficar.")
        else:
            estados = df_alq["estado"].value_counts().reset_index()
            estados.columns = ["estado", "cantidad"]
            fig = px.pie(estados, names="estado", values="cantidad", hole=0.45, title="Estados de pedidos", color_discrete_sequence=px.colors.qualitative.Pastel)
            st.plotly_chart(fig, width="stretch")

    st.subheader("Alertas")
    alertas = generar_alertas(inventario, alquileres)
    if not alertas:
        st.success("Sin alertas de stock ni cruces de pedidos.")
    for alerta in alertas:
        st.warning(alerta)


def _campos_inventario(prefijo: str, registro: dict | None) -> dict[str, Any]:
    registro = registro or {}
    id_default = registro.get("id", f"INV-{len(st.session_state[CLAVE_INVENTARIO]) + 1:03d}")
    id_val = st.text_input("ID inventario", value=str(id_default), max_chars=ID_MAX_LEN, key=f"{prefijo}_id", disabled=(prefijo == "editar_inv"))
    nombre = st.text_input("Nombre item", value=str(registro.get("nombre", "")), max_chars=TEXTO_MAX_LEN, key=f"{prefijo}_nombre")
    categoria = st.selectbox("Categoría", CATEGORIAS_INVENTARIO, index=CATEGORIAS_INVENTARIO.index(registro["categoria"]) if registro.get("categoria") in CATEGORIAS_INVENTARIO else 0, key=f"{prefijo}_categoria")
    c1, c2 = st.columns(2)
    cantidad_total = c1.number_input("Cantidad total", min_value=0, max_value=CANTIDAD_MAX, value=int(registro.get("cantidad_total", 0)), step=1, key=f"{prefijo}_total")
    stock_minimo = c2.number_input("Stock mínimo", min_value=0, max_value=CANTIDAD_MAX, value=int(registro.get("stock_minimo", 0)), step=1, key=f"{prefijo}_minimo")
    ubicacion = st.text_input("Ubicación bodega", value=str(registro.get("ubicacion_bodega", "Bodega A")), max_chars=TEXTO_MAX_LEN, key=f"{prefijo}_ubicacion")
    c3, c4 = st.columns(2)
    precio = c3.number_input("Precio alquiler/día", min_value=0.0, max_value=MONTO_MAX, value=float(registro.get("precio_alquiler_dia", 0.0)), step=1000.0, key=f"{prefijo}_precio")
    costo = c4.number_input("Costo reposición", min_value=0.0, max_value=MONTO_MAX, value=float(registro.get("costo_reposicion", 0.0)), step=1000.0, key=f"{prefijo}_costo")
    estado = st.selectbox("Estado item", ["Disponible", "Revisar", "Baja"], index=["Disponible", "Revisar", "Baja"].index(registro.get("estado", "Disponible")) if registro.get("estado", "Disponible") in ["Disponible", "Revisar", "Baja"] else 0, key=f"{prefijo}_estado")
    return {"id": id_val, "nombre": nombre, "categoria": categoria, "cantidad_total": int(cantidad_total), "stock_minimo": int(stock_minimo), "ubicacion_bodega": ubicacion, "precio_alquiler_dia": float(precio), "costo_reposicion": float(costo), "estado": estado}


def pagina_inventario() -> None:
    st.title("Inventario")
    nota_sesion()
    inventario: list[dict] = st.session_state[CLAVE_INVENTARIO]
    alquileres: list[dict] = st.session_state[CLAVE_ALQUILERES]

    st.subheader("Consultar / buscar / filtrar")
    df = construir_dataframe_inventario(inventario, alquileres)
    if df.empty:
        st.info("Inventario vacío.")
    else:
        c1, c2, c3 = st.columns(3)
        q = c1.text_input("Buscar id/nombre/bodega", value="", key="inv_buscar")
        cats = c2.multiselect("Categoría", CATEGORIAS_INVENTARIO, default=CATEGORIAS_INVENTARIO, key="inv_cat")
        solo_stock = c3.checkbox("Solo stock bajo", value=False, key="inv_solo_stock")
        dff = df.copy()
        if q.strip():
            qlow = q.strip().lower()
            dff = dff[dff["id"].str.lower().str.contains(qlow, na=False) | dff["nombre"].str.lower().str.contains(qlow, na=False) | dff["ubicacion_bodega"].str.lower().str.contains(qlow, na=False)]
        dff = dff[dff["categoria"].isin(cats)] if cats else dff.iloc[0:0]
        if solo_stock:
            dff = dff[dff["stock_bajo"]]
        st.dataframe(dff, width="stretch", hide_index=True)

    st.divider()
    st.subheader("Crear item")
    with st.form("form_crear_inventario", clear_on_submit=False):
        datos = _campos_inventario("crear_inv", None)
        enviar = st.form_submit_button("Crear item")
    if enviar:
        try:
            st.session_state[CLAVE_INVENTARIO] = crear_item_inventario(inventario, datos)
            st.success("Item creado; disponibilidad y KPI recalculados.")
        except ValueError as error:
            st.error(f"No se pudo crear: {error}. No se modificó nada.")

    st.divider()
    st.subheader("Editar item")
    if not inventario:
        st.info("No hay items que editar.")
    else:
        ids = [i["id"] for i in inventario]
        id_editar = st.selectbox("ID a editar", ids, key="inv_selector_editar")
        registro = next((i for i in inventario if i["id"] == id_editar), None)
        with st.form("form_editar_inventario", clear_on_submit=False):
            datos_edit = _campos_inventario("editar_inv", registro)
            enviar_edit = st.form_submit_button("Guardar cambios")
        if enviar_edit and registro is not None:
            try:
                st.session_state[CLAVE_INVENTARIO] = editar_item_inventario(inventario, id_editar, datos_edit)
                st.success("Item actualizado; disponibilidad y KPI recalculados.")
            except ValueError as error:
                st.error(f"No se pudo editar: {error}. No se modificó nada.")

    st.divider()
    st.subheader("Eliminar item con confirmación")
    if not inventario:
        st.info("No hay items que eliminar.")
    else:
        ids = [i["id"] for i in inventario]
        id_borrar = st.selectbox("ID a eliminar", ids, key="inv_selector_eliminar")
        confirmado = st.checkbox("Confirmo eliminar este item", value=False, key="inv_confirmar_eliminar")
        with st.form("form_eliminar_inventario", clear_on_submit=False):
            enviar_borrar = st.form_submit_button("Eliminar item")
        if enviar_borrar:
            try:
                st.session_state[CLAVE_INVENTARIO] = eliminar_item_inventario(inventario, id_borrar, alquileres, confirmado)
                st.success("Item eliminado; KPI recalculados.")
            except ValueError as error:
                st.error(f"No se pudo eliminar: {error}. No se modificó nada.")


def _campos_alquiler(prefijo: str, registro: dict | None, inventario: list[dict], alquileres: list[dict]) -> dict[str, Any]:
    registro = registro or {}
    ids = [i["id"] for i in inventario]
    n = len(alquileres) + 1
    alquiler_id = st.text_input("ID alquiler", value=str(registro.get("alquiler_id", f"ALQ-{n:03d}")), max_chars=ID_MAX_LEN, key=f"{prefijo}_alquiler_id", disabled=(prefijo == "editar_alq"))
    pedido_id = st.text_input("ID pedido (agrupa líneas; control anti-cruce)", value=str(registro.get("pedido_id", f"PED-{n:03d}")), max_chars=ID_MAX_LEN, key=f"{prefijo}_pedido_id")
    item_id = st.selectbox("Item inventario", ids, index=ids.index(registro["item_id"]) if registro.get("item_id") in ids else 0, key=f"{prefijo}_item_id")
    cliente = st.text_input("Cliente", value=str(registro.get("cliente", "")), max_chars=TEXTO_MAX_LEN, key=f"{prefijo}_cliente")
    evento = st.text_input("Evento / proyecto", value=str(registro.get("evento", "")), max_chars=TEXTO_MAX_LEN, key=f"{prefijo}_evento")
    hoy = date.today()
    try:
        inicio = datetime.strptime(str(registro.get("fecha_salida", hoy.isoformat())), "%Y-%m-%d").date()
        fin = datetime.strptime(str(registro.get("fecha_retorno", (hoy + timedelta(days=1)).isoformat())), "%Y-%m-%d").date()
    except ValueError:
        inicio, fin = hoy, hoy + timedelta(days=1)
    c1, c2 = st.columns(2)
    fecha_salida = c1.date_input("Fecha salida", value=inicio, key=f"{prefijo}_fecha_salida")
    fecha_retorno = c2.date_input("Fecha retorno", value=fin, key=f"{prefijo}_fecha_retorno")
    cantidad = st.number_input("Cantidad", min_value=1, max_value=CANTIDAD_MAX, value=int(registro.get("cantidad", 1)), step=1, key=f"{prefijo}_cantidad")
    estado = st.selectbox("Estado", ESTADOS_ALQUILER, index=ESTADOS_ALQUILER.index(registro["estado"]) if registro.get("estado") in ESTADOS_ALQUILER else 0, key=f"{prefijo}_estado")
    notas = st.text_area("Notas", value=str(registro.get("notas", "")), max_chars=TEXTO_MAX_LEN, key=f"{prefijo}_notas")
    return {
        "alquiler_id": alquiler_id, "pedido_id": pedido_id, "item_id": item_id, "cliente": cliente, "evento": evento,
        "fecha_salida": fecha_salida.isoformat(), "fecha_retorno": fecha_retorno.isoformat(), "cantidad": int(cantidad), "estado": estado, "notas": notas,
    }


def pagina_pedidos() -> None:
    st.title("Pedidos / Alquileres")
    nota_sesion()
    inventario: list[dict] = st.session_state[CLAVE_INVENTARIO]
    alquileres: list[dict] = st.session_state[CLAVE_ALQUILERES]

    if not inventario:
        st.warning("No hay inventario. Crea items antes de crear alquileres.")

    st.subheader("Consultar / buscar / filtrar")
    df = construir_dataframe_alquileres(alquileres)
    if df.empty:
        st.info("No hay alquileres registrados.")
    else:
        c1, c2, c3 = st.columns(3)
        q = c1.text_input("Buscar pedido/cliente/evento/item", value="", key="alq_buscar")
        estados = c2.multiselect("Estado", ESTADOS_ALQUILER, default=ESTADOS_ALQUILER, key="alq_estado")
        pedido = c3.text_input("Filtrar pedido_id", value="", key="alq_pedido")
        dff = df.copy()
        if q.strip():
            qlow = q.strip().lower()
            dff = dff[dff["alquiler_id"].str.lower().str.contains(qlow, na=False) | dff["pedido_id"].str.lower().str.contains(qlow, na=False) | dff["cliente"].str.lower().str.contains(qlow, na=False) | dff["evento"].str.lower().str.contains(qlow, na=False) | dff["item_id"].str.lower().str.contains(qlow, na=False)]
        if pedido.strip():
            dff = dff[dff["pedido_id"].str.lower().str.contains(pedido.strip().lower(), na=False)]
        dff = dff[dff["estado"].isin(estados)] if estados else dff.iloc[0:0]
        st.dataframe(dff, width="stretch", hide_index=True)

    st.divider()
    st.subheader("Crear alquiler (valida disponibilidad y anti-cruce)")
    with st.form("form_crear_alquiler", clear_on_submit=False):
        datos = _campos_alquiler("crear_alq", None, inventario, alquileres) if inventario else {}
        enviar = st.form_submit_button("Crear alquiler")
    if enviar:
        try:
            st.session_state[CLAVE_ALQUILERES] = crear_alquiler(inventario, alquileres, datos)
            st.success("Alquiler creado; disponibilidad, anti-cruce, KPI y alertas recalculados.")
        except ValueError as error:
            st.error(f"Operación inválida: {error}. No se modificó nada.")

    st.divider()
    st.subheader("Editar alquiler")
    if not alquileres:
        st.info("No hay alquileres que editar.")
    else:
        ids = [a["alquiler_id"] for a in alquileres]
        id_editar = st.selectbox("ID alquiler a editar", ids, key="alq_selector_editar")
        registro = next((a for a in alquileres if a["alquiler_id"] == id_editar), None)
        with st.form("form_editar_alquiler", clear_on_submit=False):
            datos_edit = _campos_alquiler("editar_alq", registro, inventario, alquileres) if inventario else {}
            enviar_edit = st.form_submit_button("Guardar cambios")
        if enviar_edit and registro is not None:
            try:
                st.session_state[CLAVE_ALQUILERES] = editar_alquiler(inventario, alquileres, id_editar, datos_edit)
                st.success("Alquiler actualizado; anti-cruce y KPI recalculados.")
            except ValueError as error:
                st.error(f"No se pudo editar: {error}. No se modificó nada.")

    st.divider()
    st.subheader("Eliminar alquiler con confirmación")
    if not alquileres:
        st.info("No hay alquileres que eliminar.")
    else:
        ids = [a["alquiler_id"] for a in alquileres]
        id_borrar = st.selectbox("ID alquiler a eliminar", ids, key="alq_selector_eliminar")
        confirmado = st.checkbox("Confirmo eliminar este alquiler", value=False, key="alq_confirmar_eliminar")
        with st.form("form_eliminar_alquiler", clear_on_submit=False):
            enviar_borrar = st.form_submit_button("Eliminar alquiler")
        if enviar_borrar:
            try:
                st.session_state[CLAVE_ALQUILERES] = eliminar_alquiler(alquileres, id_borrar, confirmado)
                st.success("Alquiler eliminado; KPI recalculados.")
            except ValueError as error:
                st.error(f"No se pudo eliminar: {error}. No se modificó nada.")


def pagina_operaciones() -> None:
    st.title("Operaciones")
    nota_sesion()
    inventario = st.session_state[CLAVE_INVENTARIO]
    alquileres = st.session_state[CLAVE_ALQUILERES]
    st.write("Dos procesos con cálculos, validaciones y recálculo. Operación inválida se rechaza sin modificar datos.")

    st.subheader("1. Reservar inventario / crear alquiler (anti-cruce)")
    if not inventario:
        st.info("No hay inventario para reservar.")
    else:
        ids = [i["id"] for i in inventario]
        item_id = st.selectbox("Item a reservar", ids, key="op_item")
        item = next(i for i in inventario if i["id"] == item_id)
        hoy = date.today()
        c1, c2 = st.columns(2)
        salida = c1.date_input("Fecha salida", value=hoy, key="op_salida")
        retorno = c2.date_input("Fecha retorno", value=hoy + timedelta(days=1), key="op_retorno")
        salida_iso, retorno_iso = salida.isoformat(), retorno.isoformat()
        try:
            disponibles = calcular_disponibilidad(item, alquileres, salida_iso, retorno_iso)
        except ValueError:
            disponibles = 0
        st.metric("Disponible en rango", disponibles)
        with st.form("form_op_reservar", clear_on_submit=False):
            n = len(alquileres) + 1
            alquiler_id = st.text_input("ID alquiler", value=f"ALQ-{n:03d}", key="op_alq_id")
            pedido_id = st.text_input("ID pedido", value=f"PED-{n:03d}", key="op_pedido_id")
            cliente = st.text_input("Cliente", value="", key="op_cliente")
            evento = st.text_input("Evento", value="", key="op_evento")
            cantidad = st.number_input("Cantidad", min_value=1, max_value=CANTIDAD_MAX, value=1, step=1, key="op_cantidad")
            estado = st.selectbox("Estado inicial", ["Solicitado", "Confirmado"], key="op_estado_inicial")
            enviar = st.form_submit_button("Reservar inventario")
        if enviar:
            datos = {
                "alquiler_id": alquiler_id, "pedido_id": pedido_id, "item_id": item_id, "cliente": cliente, "evento": evento,
                "fecha_salida": salida_iso, "fecha_retorno": retorno_iso, "cantidad": int(cantidad), "estado": estado, "notas": "",
            }
            try:
                st.session_state[CLAVE_ALQUILERES] = crear_alquiler(inventario, alquileres, datos)
                st.success("Reserva válida; stock disponible, anti-cruce, KPI y alertas recalculados.")
            except ValueError as error:
                st.error(f"Operación inválida: {error}. No se modificó nada.")

    st.divider()
    st.subheader("2. Registrar devolución / actualizar estado")
    if not alquileres:
        st.info("No hay alquileres activos.")
    else:
        ids = [a["alquiler_id"] for a in alquileres]
        with st.form("form_op_devolucion", clear_on_submit=False):
            alquiler_id = st.selectbox("Alquiler", ids, key="op_dev_alquiler")
            modo = st.radio("Acción", ["Registrar devolución (Finalizado)", "Actualizar estado"], key="op_dev_modo")
            nuevo_estado = st.selectbox("Nuevo estado", ESTADOS_ALQUILER, key="op_dev_estado")
            enviar = st.form_submit_button("Ejecutar operación")
        if enviar:
            try:
                if modo.startswith("Registrar devolución"):
                    st.session_state[CLAVE_ALQUILERES] = registrar_devolucion(alquileres, alquiler_id)
                    st.success("Devolución registrada; inventario liberado y KPI recalculados.")
                else:
                    st.session_state[CLAVE_ALQUILERES] = actualizar_estado_alquiler(alquileres, alquiler_id, nuevo_estado)
                    st.success("Estado actualizado; disponibilidad y KPI recalculados.")
            except ValueError as error:
                st.error(f"Operación inválida: {error}. No se modificó nada.")


def pagina_reportes() -> None:
    st.title("Reportes")
    nota_sesion()
    inventario = st.session_state[CLAVE_INVENTARIO]
    alquileres = st.session_state[CLAVE_ALQUILERES]
    df_inv = construir_dataframe_inventario(inventario, alquileres)
    df_alq = construir_dataframe_alquileres(alquileres)

    st.subheader("Reporte de inventario filtrable")
    if df_inv.empty:
        st.info("No hay inventario.")
        dff = df_inv
    else:
        c1, c2, c3 = st.columns(3)
        q = c1.text_input("Buscar", value="", key="rep_inv_q")
        cats = c2.multiselect("Categoría", CATEGORIAS_INVENTARIO, default=CATEGORIAS_INVENTARIO, key="rep_inv_cat")
        solo = c3.checkbox("Solo stock bajo", value=False, key="rep_inv_stock")
        dff = df_inv.copy()
        if q.strip():
            qlow = q.strip().lower()
            dff = dff[dff["id"].str.lower().str.contains(qlow, na=False) | dff["nombre"].str.lower().str.contains(qlow, na=False)]
        dff = dff[dff["categoria"].isin(cats)] if cats else dff.iloc[0:0]
        if solo:
            dff = dff[dff["stock_bajo"]]
        st.dataframe(dff, width="stretch", hide_index=True)
        if not dff.empty:
            st.subheader("Estadísticas inventario")
            st.dataframe(dff[["cantidad_total", "unidades_comprometidas_hoy", "unidades_disponibles_hoy"]].agg(["count", "sum", "mean", "min", "max"]).round(2), width="stretch")
        else:
            st.info("Sin resultados con filtros.")
    st.download_button("Descargar inventario CSV", data=construir_csv(dff), file_name="lola_deco_inventario.csv", mime="text/csv", key="rep_csv_inv", disabled=dff.empty)

    st.divider()
    st.subheader("Reporte de alquileres filtrable")
    if df_alq.empty:
        st.info("No hay alquileres.")
        dfa = df_alq
    else:
        c1, c2 = st.columns(2)
        q = c1.text_input("Buscar pedido/cliente/evento", value="", key="rep_alq_q")
        estados = c2.multiselect("Estado", ESTADOS_ALQUILER, default=ESTADOS_ALQUILER, key="rep_alq_estado")
        dfa = df_alq.copy()
        if q.strip():
            qlow = q.strip().lower()
            dfa = dfa[dfa["pedido_id"].str.lower().str.contains(qlow, na=False) | dfa["cliente"].str.lower().str.contains(qlow, na=False) | dfa["evento"].str.lower().str.contains(qlow, na=False) | dfa["item_id"].str.lower().str.contains(qlow, na=False)]
        dfa = dfa[dfa["estado"].isin(estados)] if estados else dfa.iloc[0:0]
        st.dataframe(dfa, width="stretch", hide_index=True)
        if not dfa.empty:
            st.subheader("Estadísticas alquileres")
            st.dataframe(dfa["cantidad"].agg(["count", "sum", "mean", "min", "max"]).round(2).rename("cantidad").to_frame(), width="stretch")
    st.download_button("Descargar alquileres CSV", data=construir_csv(dfa), file_name="lola_deco_alquileres.csv", mime="text/csv", key="rep_csv_alq", disabled=dfa.empty)

    st.divider()
    st.subheader("Cruces de pedidos")
    cruces = detectar_cruces_pedidos(inventario, alquileres)
    if not cruces:
        st.success("Sin cruces detectados.")
    else:
        with st.container(border=True, key="cruces_pedidos"):
            st.dataframe(pd.DataFrame(cruces), width="stretch", hide_index=True)


def pagina_acerca_de() -> None:
    st.title("Acerca de")
    st.write(f"**{NOMBRE_PORTAL}** — {TIPO_EMPRESA}.")
    st.write("Objetivo: controlar bodegas, disponibilidad, pedidos, prestamos, devoluciones, cruces y rentabilidad operativa con datos claros.")
    st.subheader("Tecnologías")
    st.write("Python, Streamlit, Pandas, Plotly. CSS puro. Sin JavaScript. Sin DB externa. Sin Docker. Sin claves. Sin servicios pago.")
    st.subheader("Enfoque docente para Ingeniería Industrial")
    st.write("Variables `str`, `int`, `float`, `bool`, listas, diccionarios, funciones, condicionales, validación, disponibilidad, solapamiento, KPI, CSV.")
    st.code(
        "# Ejemplos reales del código\n"
        "cantidad_total: int = 120\n"
        "precio_alquiler_dia: float = 8000.0\n"
        "confirmado: bool = True\n\n"
        "disponible = cantidad_total - unidades_comprometidas\n"
        "if cantidad > disponible:\n"
        "    raise ValueError('Cruce de pedido / stock insuficiente')\n",
        language="python",
    )
    st.subheader("Asistencia de IA")
    st.write("Desarrollo con apoyo de IA para estructurar, comentar, probar y documentar. Revisión humana requerida.")
    st.subheader("Limitaciones")
    st.write("Datos ficticios; no permanentes; no compartidos; no reemplaza contabilidad, inventario físico ni control de bodega real.")
    nota_sesion()


def main() -> None:
    st.set_page_config(page_title=NOMBRE_PORTAL, page_icon="🎀", layout="wide", initial_sidebar_state="expanded")
    inyectar_estilos()
    inicializar_estado()

    with st.sidebar:
        if RUTA_LOGO_USUARIO.exists():
            st.image(str(RUTA_LOGO_USUARIO), width=160)
        st.markdown(f"## {NOMBRE_PORTAL}")
        st.caption(ESLOGAN)
        pagina = st.radio("Menú", PAGINAS, index=0, key=CLAVE_MENU)
        st.divider()
        nota_sesion()

    if pagina == "Inicio":
        pagina_inicio()
    elif pagina == "Panel de control":
        pagina_dashboard()
    elif pagina == "Inventario":
        pagina_inventario()
    elif pagina == "Pedidos / Alquileres":
        pagina_pedidos()
    elif pagina == "Operaciones":
        pagina_operaciones()
    elif pagina == "Reportes":
        pagina_reportes()
    elif pagina == "Acerca de":
        pagina_acerca_de()


if __name__ == "__main__":
    main()
