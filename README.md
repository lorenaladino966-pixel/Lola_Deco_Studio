# LOLA DECO STUDIO

**Portal web empresarial profesional** (Python + Streamlit + Pandas + Plotly) para un
**estudio de diseño, ambientación y decoración de eventos e interiores**, pensado para
un estudiante principiante de Ingeniería Industrial: código claro, comentado en español,
cálculos reales y validaciones.

> **Ruta del proyecto:** `C:\Users\Lorena\Documents\Proyecto predeterminado`
> **Punto de entrada:** `app.py` en la raíz. **Comando:** `streamlit run app.py`.

**Datos 100 % ficticios.** Todo se guarda únicamente en `st.session_state` durante la sesión:
**no es permanente, no se comparte entre usuarios**. No hay base de datos externa, ni modelos
locales, ni Docker, ni JavaScript, ni claves API, ni servicios de pago, ni acceso a archivos
ajenos, ni datos sensibles. No se publica ni se crean cuentas.

---

## 1. Problemática y objetivo

**Problemática (de la empresa):**
> No se controla adecuadamente el **presupuesto de materiales**, el **tiempo de montaje en
> sitio** ni la **disponibilidad del inventario decorativo** por cada proyecto asignado.

**Tipo de empresa:** estudio de diseño, ambientación y decoración de eventos e interiores.

**Objetivo del portal:** centralizar, por proyecto, el control del presupuesto de materiales,
el tiempo de montaje y la disponibilidad de inventario, calculando automáticamente el
**costo total**, la **utilidad neta** y el **margen de rentabilidad**, con **alertas** y
**reportes**, para decidir con datos claros de la sesión.

**Líneas de servicio:** `Eventos Sociales`, `Eventos Corporativos`, `Diseño de Interiores`.

**Estados:** `En diseño`, `En montaje`, `Finalizado`.

---

## 2. Datos y variables por proyecto

Cada registro es un diccionario con **identificador único** y tipos explícitos:

| Variable | Tipo Python | Descripción |
|---|---|---|
| `codigo` | `str` | Código de proyecto (identificador único; no se repite, no vacío) |
| `nombre_cliente` | `str` | Nombre del cliente o evento |
| `linea_servicio` | `str` | `Eventos Sociales` / `Eventos Corporativos` / `Diseño de Interiores` |
| `fecha_montaje` | `str` | Fecha del montaje `AAAA-MM-DD` |
| `metros_cuadrados` | `float` | Metros cuadrados a intervenir (> 0) |
| `horas_estimadas_montaje` | `int` | Horas estimadas de montaje en sitio (≥ 0) |
| `costo_materiales` | `float` | Costo de materiales e insumos (≥ 0) |
| `presupuesto_cobrado` | `float` | Presupuesto cobrado al cliente (> 0) |
| `estado` | `str` | `En diseño` / `En montaje` / `Finalizado` |
| `avance_pct` | `int` | % de avance (extra de sesión; 0..100; `Finalizado` ⇒ 100) |

Se incluyen **mínimo 8 registros ficticios** adecuados al tema (la app incluye 9).

**Parámetro global (ficticio, ajustable):** `costo_por_hora_montaje` (`float`, ≥ 0).
**Moneda ficticia:** `$ COP`. No hay pagos ni conversión.

---

## 3. Cálculos (operaciones aritméticas + comparaciones + condicionales)

```python
costo_mano_obra     = horas_estimadas_montaje * costo_por_hora_montaje     # float
costo_total         = costo_materiales + costo_mano_obra                   # float
utilidad_neta       = presupuesto_cobrado - costo_total                    # float
# Comparación + condicional: evita división por cero
margen_rentabilidad = 0.0 if presupuesto_cobrado == 0 else utilidad_neta / presupuesto_cobrado * 100.0
```

**4 indicadores calculados del Dashboard** (nada inventado; se recalculan en vivo):
1. **Total de proyectos** (`len`, `int` → `float` en el dict).
2. **Costo total acumulado** (suma de `costo_total`).
3. **Utilidad neta total** (suma de `utilidad_neta`).
4. **Margen de rentabilidad promedio** (%; lista vacía → `0`; división por cero protegida).

**Operaciones conectadas (módulo Operaciones):**
- *Registrar avance y consumo*: `avance_pct` (0..100; no retrocede), `consumo` de materiales
  **se suma** a `costo_materiales`, recalcula costo total/utilidad/margen e **indicadores generales**.
  No permite operar sobre `Finalizado`, código inexistente, lista vacía, valores fuera de rango.
- *Actualizar estado*: a `En montaje` o `Finalizado`; valida no-op, no volver a `En montaje`
  desde `Finalizado`, `Finalizado` ⇒ avance 100; recalcula indicadores. Código inexistente/lista vacía → error.

---

## 4. Los seis módulos conectados

Todos leen y actualizan los **mismos datos de la sesión**:

1. **Inicio** — empresa, tipo, líneas de servicio, problema, objetivo, datos/variables y módulos.
2. **Dashboard** — **4 indicadores calculados**, **2 gráficos interactivos** (Plotly: presupuesto vs
   costo total por proyecto; proyectos por línea de servicio; filtro conectado) y **alertas**
   (utilidad negativa, margen bajo, materiales sobre presupuesto, montaje atrasado, montaje próximo,
   lista vacía). Paleta coherente, tarjetas, tablas.
3. **Registros** — **CRUD**: **crear**, **consultar**, **buscar**, **filtrar** (línea/estado),
   **editar**, **eliminar con confirmación** (checkbox explícito), **identificador único**.
   Rechaza campos vacíos, duplicados, rangos, fechas inválidas, inconsistencias **sin modificar datos**;
   caso de **lista vacía**. **Formularios** con **claves de widgets únicas**.
4. **Operaciones** — **al menos dos procesos** con **cálculos** y **validaciones**
   (ver sección 3); mensajes de **éxito**/**error**; previsualización del cálculo automático.
5. **Reportes** — **tabla filtrable**, **estadísticas** (conteo, suma, media, mediana, min, max,
   desviación estándar, margen, distribuciones; **resultado vacío** contemplado) y **exportación CSV**
   (`st.download_button`, en memoria, UTF-8 con BOM; lista vacía → solo encabezados).
6. **Acerca de** — **autor/alias**, **tecnologías**, **asistencia de IA**, **limitaciones**, nota de
   datos no permanentes ni compartidos.

**Sin botones decorativos:** todo botón tiene función real. **Interfaz moderna, profesional y en
español**; menú lateral; títulos claros; tarjetas; formularios; mensajes `st.success`/`st.error`;
tema CSS coherente **sin JavaScript**.

**Lógica:** nombres descriptivos; `str`, `int`, `float`, `bool`; **operadores aritméticos y
relacionales**; **condicionales**; **listas**; **diccionarios**; **funciones sencillas y puras**
(no dependen de Streamlit) que devuelven nuevas listas; **comentarios en español**. **Validaciones:**
campos vacíos, identificadores duplicados, rangos, **divisiones por cero**, **operaciones
inconsistentes**; **operación inválida se rechaza sin modificar datos**; **lista vacía**.

**Datos de sesión:** `st.session_state["proyectos"]` (lista de diccionarios),
`st.session_state["costo_por_hora_montaje"]`, `st.session_state["menu_navegacion"]`.
**Restablecer datos de ejemplo** en la barra lateral. **No permanentes, no compartidos.**

---

## 5. Tecnologías

- **Python** 3.11+ (tipado básico; `str`, `int`, `float`, `bool`, `list`, `dict`).
- **Streamlit** — app web, `st.session_state`, `st.form`, `st.metric`, `st.dataframe`, `st.download_button`.
- **Pandas** — `DataFrame`, limpieza, filtrado, `agg`, CSV.
- **Plotly** — `plotly.express`, gráficos interactivos.

---

## 6. Instalación

> ⚠️ **Antes de instalar dependencias se pide autorización.** Si instalas, usa un entorno
> virtual `.venv` **dentro del proyecto**. No crees cuentas, no publiques, no pidas contraseñas.
> Trabaja únicamente en esta carpeta; no accedas a archivos ajenos.

### Windows (PowerShell)

```powershell
cd "C:\Users\Lorena\Documents\Proyecto predeterminado"

# 0) Confirmar versión de Python local (para elegir pines compatibles)
python --version

# 1) Crear entorno virtual dentro del proyecto
python -m venv .venv

# 2) Activarlo
.\.venv\Scripts\Activate.ps1

# 3) Instalar dependencias (solo las necesarias)
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### macOS / Linux

```bash
python3 --version
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### `requirements.txt`

Contiene **solo** `streamlit`, `pandas`, `plotly`, con versiones verificadas en **Python local
3.15.2** y compatibles con **Streamlit Community Cloud**. `.venv/`, `__pycache__/`, `.env` y secretos
están en `.gitignore`.
Si tu Python es más antiguo, baja los pines (p. ej. `streamlit>=1.38,<2`, `pandas>=2.1,<3`,
`plotly>=5.18,<6`).

---

## 7. Ejecución

```powershell
streamlit run app.py
```

Se abre en el navegador (por defecto `http://localhost:8501`). No requiere configuración,
ni base de datos, ni claves. **AppTest** para pruebas automáticas viene con Streamlit.

---

## 8. Pruebas

### Automáticas (biblioteca estándar `unittest`, sin dependencias extra)

```powershell
# con el entorno virtual activado
python -m unittest discover -s tests -v
```

Suite en `tests/test_app.py`. Cubre (automático):

- **Navegación**: los seis módulos se renderizan sin excepción (`streamlit.testing.v1.AppTest`).
- **Tipos y validación**: `int`, `float`, `bool`, `str`, rangos, campos vacíos, fecha, enums, `ValueError`.
- **Cálculos**: costo mano de obra, costo total, utilidad neta, margen (**división por cero**),
  promedio (**lista vacía**), **4 indicadores**, **lista vacía**.
- **Creación** de registro y **identificador duplicado rechazado**; **operación inválida no modifica datos**.
- **Edición** de registro; **eliminación con confirmación** (no elimina si no se confirma).
- **Operación válida**: registrar avance y consumo; **operación inválida** sin tocar datos.
- **Actualización de indicadores**: KPI antes/después de crear/editar/eliminar/operar.
- **Descarga CSV**: `construir_csv` produce CSV válido y re-parseable; tabla vacía → solo encabezados.

### Verificación manual (si no puedes ejecutar alguna prueba)

Con `streamlit run app.py`, si `unittest` no puede ejecutarse (p. ej. sin dependencias instaladas),
verifica a mano:

1. **Navegación**: recorre el menú lateral; los **6 módulos** abren sin errores en rojo.
2. **Crear**: Registros → Crear → rellena todo → "Crear registro" → éxito.
   - Campo vacío → error, sin cambios. **Código repetido** → error "identificador único".
   - m² ≤ 0, horas < 0, montos < 0, presupuesto ≤ 0, fecha inválida, estado no válido → error.
3. **Consultar/buscar/filtrar**: texto + línea + estado reducen la tabla; **lista vacía** → aviso.
4. **Editar**: cambia un campo → "Guardar cambios" → éxito; verifica en Consultar.
5. **Eliminar**: marca la **confirmación** → "Eliminar definitivamente"; sin marcar → error, sin cambios.
6. **Operación válida**: Operaciones → Registrar avance y consumo → recalcula costo total/utilidad/margen
   e **indicadores generales**; **Actualizar estado** → En montaje/Finalizado recalcula.
   - **Operación inválida**: avance retrocede, avance fuera de 0..100, consumo < 0, proyecto `Finalizado`,
     código inexistente, lista vacía, volver a En montaje desde Finalizado → **error sin modificar datos**.
   - **División por cero**: margen se muestra `0.00%` cuando presupuesto = 0 (la app exige presupuesto > 0
     al registrar, y la función `calcular_margen_rentabilidad` protege `presupuesto == 0`).
7. **Indicadores**: compara los 4 KPI del Dashboard antes/después; cambian en vivo.
8. **Descarga CSV**: Reportes → filtra → "Descargar CSV" → abre el `.csv`; encabezados + filas; vacío → solo encabezados.
9. **Restablecer**: "Restablecer datos de ejemplo" vuelve a los registros ficticios.
10. **Costo por hora**: cambia `Costo por hora de montaje` en la barra lateral; todo se recalcula.

---

## 9. Publicación en GitHub y Streamlit Community Cloud

No se publica ni se crean cuentas automáticamente; pasos **manuales**:

### GitHub

1. Verifica `.gitignore`: no subas `.venv`, `__pycache__`, `.env`, secretos.
2. Asegúrate de **no** incluir datos sensibles ni claves API. Todos los datos son ficticios.
3. `git init`, `git add .`, `git commit -m "LOLA DECO STUDIO"`, crea repo en GitHub,
   `git remote add origin ...`, `git push -u origin main`.

### Streamlit Community Cloud

1. Repo en GitHub (público o privado con acceso) con `app.py` y `requirements.txt` en la **raíz**.
2. En <https://share.streamlit.io>, inicia sesión con GitHub, elige repo, rama y `app.py`.
3. **No** se requieren "Secrets" (no hay claves API ni base de datos externa).
4. **Deploy.** La app es **stateless entre usuarios**; cada sesión tiene sus propios datos ficticios en
   `st.session_state`, **no permanentes ni compartidos**. Si tu Python en la nube difiere, ajusta los pines.

---

## 10. Estructura de archivos

```
app.py              # Punto de entrada. Seis módulos + lógica + validación + CSS. ETAPAS 1..5.
requirements.txt    # streamlit, pandas, plotly (solo lo necesario).
README.md           # Este documento.
.gitignore          # Excluye .venv, __pycache__, .env, secretos, cachés.
logo_usuario.png    # Logo proporcionado; se usa en Inicio y barra lateral (sin servicios externos).
tests/
  test_app.py       # Suite unittest + AppTest.
# (archivos preexistentes no tocados, p. ej. logo_lola.svg, tipos_python.html, .venv)
```

---

## 11. Variables, tipo, cálculo y condición (ejemplos concretos del código)

**Tres variables** (con sus tipos; ver `CAMPOS_PROYECTO` y un registro real de `PROYECTOS_EJEMPLO`):

```python
codigo: str = "LDS-001"            # str   -> identificador único
horas_estimadas_montaje: int = 10  # int   -> horas estimadas de montaje
presupuesto_cobrado: float = 3200000.0  # float -> presupuesto cobrado al cliente
# (además: nombre_cliente: str, metros_cuadrados: float, costo_materiales: float,
#         estado: str, linea_servicio: str, avance_pct: int, confirmado: bool)
```

**Un cálculo** (función pura `calcular_margen_rentabilidad`; aritmética + guarda contra división por cero):

```python
def calcular_margen_rentabilidad(utilidad_neta: float, presupuesto_cobrado: float) -> float:
    presupuesto = float(presupuesto_cobrado)
    if presupuesto == 0:                 # comparación + condicional: evita ZeroDivisionError
        return 0.0
    return round(float(utilidad_neta) / presupuesto * 100.0, 2)
```

**Una condición** (en `actualizar_estado`; relacional + condicional; operación inconsistente rechazada sin tocar datos):

```python
if estado_actual == "Finalizado" and estado_nuevo == "En montaje":
    raise ValueError("No se puede volver a 'En montaje' desde 'Finalizado'; operación inconsistente.")
# y, al finalizar, coherencia de avance:
if estado_nuevo == "Finalizado":
    avance = int(proyecto.get("avance_pct", 0))
    if avance < 100:                     # comparación
        proyecto["avance_pct"] = 100     # se marca avance 100%
```

---

## 12. Datos y privacidad

- Solo **datos ficticios**; ningún registro real, ni datos sensibles, ni contraseñas.
- `st.session_state` por sesión: **no permanente, no compartido entre usuarios, sin base de datos**.
- CSV generado **en memoria**; **no se escriben archivos** de salida.
- No se accede a archivos fuera del proyecto. No hay claves API ni servicios externos.

---

## 13. Autor / alias y asistencia de IA

- **Autor / alias:** *Lola Deco Studio* (alias ficticio de un proyecto académico).
- **Asistencia de IA:** desarrollo con apoyo de un **modelo de inteligencia artificial** que ayudó a
  estructurar módulos, escribir/comentar código, diseñar validaciones y pruebas y redactar documentación.
  Todo es **local, transparente y revisable**.

---

## 14. Limitaciones

- No persiste datos; se pierden al recargar/reiniciar; no hay sincronización entre usuarios.
- Cálculos ilustrativos; no reemplaza contabilidad/fiscalidad/asesoría profesional.
- Moneda ficticia `$ COP`; sin conversión ni pagos.
- Sin autenticación ni roles; sin integraciones externas; sin internet necesario en runtime.
- Validación de formato/rangos/duplicados/coherencia básica; no valida contra fuentes externas.
- Sin control de inventario físico real; la disponibilidad de inventario se apoya en consumo y alertas.
