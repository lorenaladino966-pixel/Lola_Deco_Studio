# LOLA DECO STUDIO

Portal web empresarial profesional para un estudiante de **Ingeniería Industrial**.

**Marca:** LOLA DECO STUDIO  
**Rubro:** inventario y alquiler de decoración para eventos: **mobiliario, arcos, luces y arreglos**.  
**Problemática:** falta de control en bodegas y cruces de pedidos.  
**Objetivo:** controlar inventario, disponibilidad por fechas, prestamos, devoluciones, alertas y reportes.

**Ruta:** `C:\Users\Lorena\Documents\Proyecto predeterminado` · **Entrada:** `app.py` · `streamlit run app.py`.

## Tecnologías
Python, Streamlit, Pandas, Plotly, CSS puro. Sin JavaScript, DB externa, Docker, claves API, modelos locales, servicios pago.

## Datos
Ficticios. `st.session_state`. **No permanentes. No compartidos.** Sin datos sensibles. Mínimo 8 inventario + 8 alquileres.

## Módulos
Inicio · Panel de control (4 KPI, 2 gráficos, alertas) · Inventario (CRUD) · Pedidos/Alquileres (CRUD) · Operaciones (reservar/devolver/actualizar) · Reportes (filtros/stats/CSV) · Acerca de.

## Lógica clave
- `cantidad_total`, `stock_minimo`, `cantidad`, `cantidad_total`, `unidades_disponibles`, `precio_alquiler_dia`...
- `disponible = cantidad_total - unidades_comprometidas`
- `rangos_se_traslapan(inicio_a, fin_a, inicio_b, fin_b)` inclusivo.
- Anti-cruce: `if cantidad > disponible: raise ValueError(...)`.
- `fecha_retorno >= fecha_salida`.
- `Finalizado`/`Cancelado` no consumen stock.
- CSV UTF-8-BOM; lista vacía; división no aplica; operación inválida no muta.

## Instalar / ejecutar / probar
```powershell
cd "C:\Users\Lorena\Documents\Proyecto predeterminado"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
streamlit run app.py
python -m unittest discover -s tests -v
```
`requirements.txt`: `streamlit`, `pandas`, `plotly`. `.gitignore`: `.venv`, `__pycache__`, `.env`, secretos.

## Publicar
Repo con `app.py`, `requirements.txt`, `README.md`, `.gitignore`, `logo_usuario.png`. No subir `.venv`. Streamlit Community Cloud raíz + `app.py`; no secrets.
