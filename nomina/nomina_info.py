import streamlit as st
from streamlit_gsheets import GSheetsConnection
import traceback
import time
import calendar
from datetime import datetime
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# ── Conexión ──────────────────────────────────────────────────────────────────
conn = st.connection("gsheets", type=GSheetsConnection)

try:
    df_raw = conn.read(worksheet="Nomina", ttl=0)
    cargos  = conn.read(worksheet="Cargos",  ttl=0)
    placeholder = st.empty()
    placeholder.success("Conexión exitosa!")
    time.sleep(2)
    placeholder.empty()
except Exception as e:
    placeholder = st.empty()
    placeholder.error(f"Error al conectar con Google Sheets: {str(e)}")
    placeholder.error(f"Traceback: {traceback.format_exc()}")
    placeholder.empty()

# ── Tabla de corrección de centros de costo ───────────────────────────────────
datos = {
    "C. DE COSTOS": [
        '101       ALMACEN','102       AUDITORIA INTER','103       CARTERA','104       CONSTRUCCIÓN',
        '105       CONTABILIDAD','106       CONTRATACION','107       COMPRAS','108       COSTOS',
        '109       ESTADISTICA','110       FACTURACION','111       GERENCIA GENERA','112       GERENCIAMIENTO',
        '113       GESTION AMBIENT','114       GESTION DOCUMEN','115       HISTORIAS CLINI','116       JURIDICA',
        '117       PAGADURIA','118       INVESTIG DESAR','119       RECURSOS HUMANO','120       SSST (INTERNO)',
        '121       TECNOLOGIA DE I','122       SUBGERENCIA ADT','123       MANTENIMIENTO','124       ORIENTACIÓN Y V',
        '125       SERVICIOS GENER','129       ADMISIONES','201       ATENCION AL USU','202       COORDINACION MU',
        '207       AUDITORIA MEDIC','301       MEDICINA GENERA','302       PROMOCION Y PRE','303       CRONICOS',
        '307       ODONTOLOGIA','308       SALUD OCUPACION','311       CITAS MEDICAS','312       EPIDEMIOLOGIA',
        '313       PROGRAMA IAMI -','314       SALUD MENTAL','315       SEGURIDAD DEL P','316       SERVICIO FARMAC',
        '321       TERAPIA ONCOLOG','323       ECIS PyM','324       HUMANIZACION','401       HOSPITALIZACION',
        '402       QUIROFANO','403       UCIA','404       UCIN','407       LAVANDERIA','408       URGENCIAS',
        'AMBULANCIA','CAMILLERO','501       LABORATORIO','502       IMAGENOLOGIA','305       MEDICINA ESPECI',
        '101 ALMACEN','102 AUDITORIA INTER','103 CARTERA','104 CONSTRUCCIÓN','105 CONTABILIDAD',
        '106 CONTRATACION','107 COMPRAS','108 COSTOS','109 ESTADISTICA','110 FACTURACION',
        '111 GERENCIA GENERA','112 GERENCIAMIENTO','113 GESTION AMBIENT','114 GESTION DOCUMEN',
        '115 HISTORIAS CLINI','116 JURIDICA','117 PAGADURIA','118 INVESTIG DESAR','119 RECURSOS HUMANO',
        '120 SSST (INTERNO)','121 TECNOLOGIA DE I','122 SUBGERENCIA ADT','123 MANTENIMIENTO',
        '124 ORIENTACIÓN Y V','125 SERVICIOS GENER','126 SUBGERENCIA DE','129 ADMISIONES',
        '201 ATENCION AL USU','202 COORDINACION MU','207 AUDITORIA MEDIC','301 MEDICINA GENERA',
        '302 PROMOCION Y PRE','303 CRONICOS','307 ODONTOLOGIA','308 SALUD OCUPACION','311 CITAS MEDICAS',
        '312 EPIDEMIOLOGIA','314 SALUD MENTAL','315 SEGURIDAD DEL P','316 SERVICIO FARMAC',
        '321 TERAPIA ONCOLOG','323 ECIS PyM','401 HOSPITALIZACION','402 QUIROFANO','403 UCIA',
        '404 UCIN','407 LAVANDERIA','408 URGENCIAS','501 LABORATORIO','502 IMAGENOLOGIA',
        '305 MEDICINA ESPECI',
    ],
    "CLASIFICACION": [
        'Administrativo','Administrativo','Administrativo','Administrativo','Administrativo',
        'Administrativo','Administrativo','Administrativo','Administrativo','Administrativo',
        'Administrativo','Administrativo','Administrativo','Administrativo','Administrativo',
        'Administrativo','Administrativo','Administrativo','Administrativo','Administrativo',
        'Administrativo','Administrativo','Apoyo Asistencial','Apoyo Asistencial','Apoyo Asistencial',
        'Apoyo Asistencial','Apoyo Asistencial','Apoyo Asistencial','Apoyo Asistencial',
        'Consulta Externa','Consulta Externa','Consulta Externa','Consulta Externa','Consulta Externa',
        'Apoyo Asistencial','Apoyo Asistencial','Apoyo Asistencial','Consulta Externa',
        'Apoyo Asistencial','Apoyo Asistencial','Apoyo Terapeutico','Consulta Externa',
        'Apoyo Asistencial','Hospitalizacion','Quirofano','Hospitalizacion','Hospitalizacion',
        'Apoyo Asistencial','Urgencias','Apoyo Asistencial','Apoyo Asistencial',
        'Apoyo Diagnostico','Apoyo Diagnostico','Consulta Externa',
        'Administrativo','Administrativo','Administrativo','Administrativo','Administrativo',
        'Administrativo','Administrativo','Administrativo','Administrativo','Administrativo',
        'Administrativo','Administrativo','Administrativo','Administrativo','Administrativo',
        'Administrativo','Administrativo','Administrativo','Administrativo','Administrativo',
        'Administrativo','Administrativo','Apoyo Asistencial','Apoyo Asistencial','Apoyo Asistencial',
        'Apoyo Asistencial','Apoyo Asistencial','Apoyo Asistencial','Apoyo Asistencial',
        'Apoyo Asistencial','Consulta Externa','Consulta Externa','Consulta Externa','Consulta Externa',
        'Consulta Externa','Apoyo Asistencial','Apoyo Asistencial','Consulta Externa',
        'Apoyo Asistencial','Apoyo Asistencial','Apoyo Terapeutico','Consulta Externa',
        'Hospitalizacion','Quirofano','Hospitalizacion','Hospitalizacion','Apoyo Asistencial',
        'Urgencias','Apoyo Diagnostico','Apoyo Diagnostico','Consulta Externa',
    ],
    "C_correccion": [
        'Almacen','Auditoria Interna','Cartera','Construccion','Contabilidad','Contratacion','Compras',
        'Costos','Estadistica','Facturacion','Gerencia General','Gerenciamiento del SGC',
        'Gestion Ambiental','Gestion Documental','Historias Clinicas','Juridica','Pagaduria',
        'Investigacion, desarrollo e Innovacion','Recursos Humanos','SSST Interno',
        'Tecnologia de la Informacion','Subgerencia Administrativa','Mantenimiento',
        'Orientacion y Vigilancia','Servicios Generales','Admisiones','Atencion al Usuario',
        'Coordinacion de Municipios','Auditoria Medica','Medicina General','Promocion y Mantenimiento',
        'Cronicos','Odontologia','Salud Ocupacional','Citas Medicas','Epidemiologia','Programa IAMI',
        'Salud Mental','Seguridad del Paciente','Servicio Farmaceutico','Terapias Oncologicas',
        'ECIS','Humanizacion','Hospitalizacion','Quirofano','Uci Adultos','Uci Neonatal',
        'Lavanderia','Urgencias','Ambulancia','Camilleros','Laboratorio Clinico','Imagenologia',
        'Medicina Especializada',
        'Almacen','Auditoria Interna','Cartera','Construccion','Contabilidad','Contratacion','Compras',
        'Costos','Estadistica','Facturacion','Gerencia General','Gerenciamiento del SGC',
        'Gestion Ambiental','Gestion Documental','Historias Clinicas','Juridica','Pagaduria',
        'Investigacion, desarrollo e Innovacion','Recursos Humanos','SSST Interno',
        'Tecnologia de la Informacion','Subgerencia Administrativa','Mantenimiento',
        'Orientacion y Vigilancia','Servicios Generales','Subgencia de Salud','Admisiones',
        'Atencion al Usuario','Coordinacion de Municipios','Auditoria Medica','Medicina General',
        'Promocion y Mantenimiento','Cronicos','Odontologia','Salud Ocupacional','Citas Medicas',
        'Epidemiologia','Salud Mental','Seguridad del Paciente','Servicio Farmaceutico',
        'Terapias Oncologicas','ECIS','Hospitalizacion','Quirofano','Uci Adultos','Uci Neonatal',
        'Lavanderia','Urgencias','Laboratorio Clinico','Imagenologia','Medicina Especializada',
    ],
}
nuevos_cc = pd.DataFrame(datos)

# ── Procesamiento del dataframe ───────────────────────────────────────────────
df = df_raw.merge(nuevos_cc, on="C. DE COSTOS", how="left")
df["FECHA"]  = pd.to_datetime(df["FECHA"], format="%d/%m/%Y")
df["mes"]    = df["FECHA"].dt.month_name()
df["Mes"]    = df["FECHA"].dt.month
df["Año"]    = df["FECHA"].dt.year

años_disponibles  = sorted(df["Año"].unique())
meses_disponibles = sorted(df["Mes"].unique())

MESES_ES = {
    1:"Enero", 2:"Febrero", 3:"Marzo", 4:"Abril", 5:"Mayo", 6:"Junio",
    7:"Julio", 8:"Agosto", 9:"Septiembre", 10:"Octubre", 11:"Noviembre", 12:"Diciembre",
}
df["MesNombre"] = df["Mes"].map(MESES_ES)

# ── Título y filtros globales ─────────────────────────────────────────────────
st.title("📋 Nómina")

with st.container(border=True):
    st.subheader("🔎 Filtros globales")
    fc1, fc2 = st.columns(2)
    with fc1:
        sel_años = st.multiselect(
            "Filtrar por Año", años_disponibles,
            default=años_disponibles, key="nom_años"
        )
    with fc2:
        sel_meses = st.multiselect(
            "Filtrar por Mes", meses_disponibles,
            format_func=lambda x: MESES_ES[x], key="nom_meses"
        )

df_f = df.copy()
if sel_años:
    df_f = df_f[df_f["Año"].isin(sel_años)]
if sel_meses:
    df_f = df_f[df_f["Mes"].isin(sel_meses)]

if df_f.empty:
    st.warning("No hay datos con los filtros seleccionados.")
    st.stop()

# ── Función auxiliar para métricas comparativas ───────────────────────────────
def metrica_comparativa(label_base, valor_actual, valor_anterior, formato="$"):
    if valor_anterior and valor_anterior != 0:
        delta = ((valor_actual - valor_anterior) / abs(valor_anterior)) * 100
        delta_str = f"{delta:+.1f}%"
    else:
        delta_str = "N/A"
    if formato == "$":
        return f"${valor_actual:,.0f}", delta_str
    return f"{valor_actual:,.0f}", delta_str

# ── Métricas generales ────────────────────────────────────────────────────────
st.subheader("📊 Indicadores Generales")

# Construir métricas por año
metricas_por_año = {}
for año in sorted(df_f["Año"].unique()):
    d = df_f[df_f["Año"] == año]
    meses_u = len(d["Mes"].unique())
    metricas_por_año[año] = {
        "total":      d["GRAN TOTAL"].sum(),
        "promedio_m": d["GRAN TOTAL"].sum() / meses_u if meses_u else 0,
        "promedio_t": d["GRAN TOTAL"].mean(),
        "trabajadores": d["GRAN TOTAL"].count() / meses_u if meses_u else 0,
        "meses":      meses_u,
    }

años_m = sorted(metricas_por_año.keys())

for i, año in enumerate(años_m):
    m      = metricas_por_año[año]
    a_prev = años_m[i - 1] if i > 0 else None
    mp     = metricas_por_año.get(a_prev, {})

    total_val,   total_d   = metrica_comparativa("Total",           m["total"],       mp.get("total", 0))
    prom_t_val,  prom_t_d  = metrica_comparativa("Prom/trabajador", m["promedio_t"],  mp.get("promedio_t", 0))
    prom_m_val,  prom_m_d  = metrica_comparativa("Prom/mes",        m["promedio_m"],  mp.get("promedio_m", 0))
    trab_val,    trab_d    = metrica_comparativa("Trabajadores",    m["trabajadores"], mp.get("trabajadores", 0))

    st.markdown(f"##### 📅 Año **{año}**")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric(f"Total Nómina {año}",      total_val,  total_d  if a_prev else None, border=True)
    c2.metric(f"Prom/Trabajador {año}",   prom_t_val, prom_t_d if a_prev else None, border=True)
    c3.metric(f"Prom Mensual {año}",      prom_m_val, prom_m_d if a_prev else None, border=True)
    c4.metric(f"Trabajadores/Mes {año}",  f"{m['trabajadores']:,.0f}", trab_d if a_prev else None, border=True)

# ── Evolución mensual comparativa ─────────────────────────────────────────────
st.subheader("📈 Comportamiento de Nómina mensual por Año")

evol = df_f.groupby(["Año", "Mes", "MesNombre"]).agg(
    Empleados=("GRAN TOTAL", "count"),
    Total=("GRAN TOTAL", "sum"),
).reset_index().sort_values(["Año", "Mes"])

c1, c2 = st.columns(2)
with c1:
    fig = px.line(
        evol, x="Mes", y="Total", color="Año",
        markers=True, line_shape="spline",
        labels={"Total": "Total Nómina ($)", "Mes": "Mes"},
        title="Total Nómina por Mes y Año",
        color_discrete_sequence=px.colors.qualitative.Bold,
    )
    fig.update_xaxes(tickvals=list(MESES_ES.keys()), ticktext=list(MESES_ES.values()))
    st.plotly_chart(fig, use_container_width=True)

with c2:
    fig2 = px.bar(
        evol, x="Mes", y="Empleados", color="Año",
        barmode="group",
        labels={"Empleados": "N° Empleados", "Mes": "Mes"},
        title="Empleados por Mes y Año",
        color_discrete_sequence=px.colors.qualitative.Bold,
    )
    fig2.update_xaxes(tickvals=list(MESES_ES.keys()), ticktext=list(MESES_ES.values()))
    st.plotly_chart(fig2, use_container_width=True)

# Tabla resumen mensual
with st.expander("📋 Tabla resumen mensual"):
    td_resumen = df_f.pivot_table(
        index="MesNombre", columns="Año", values="GRAN TOTAL", aggfunc=["sum", "count"]
    )
    td_resumen.columns = [f"{aggfunc.capitalize()} {año}" for aggfunc, año in td_resumen.columns]
    st.dataframe(td_resumen.style.format("{:,.0f}"), use_container_width=True)

# ── Análisis Administrativos vs Asistenciales ──────────────────────────────────
st.subheader("🏥 Administrativos vs Asistenciales")

pie_data = df_f.groupby(["Año", "CLASIFICACION"])["GRAN TOTAL"].sum().reset_index()

cp1, cp2 = st.columns(2)
with cp1:
    fig_pie = px.sunburst(
        pie_data, path=["Año", "CLASIFICACION"], values="GRAN TOTAL",
        title="Distribución Nómina por Año y Clasificación",
        color_discrete_sequence=px.colors.qualitative.Pastel,
    )
    st.plotly_chart(fig_pie, use_container_width=True)

with cp2:
    fig_cl = px.bar(
        pie_data, x="Año", y="GRAN TOTAL", color="CLASIFICACION",
        barmode="stack",
        title="Nómina por Clasificación y Año",
        labels={"GRAN TOTAL": "Total ($)"},
    )
    st.plotly_chart(fig_cl, use_container_width=True)

# Detalle Administrativos / Asistenciales
for clasificacion_label, mask_val in [
    ("Administrativos", "Administrativo"),
    ("Asistenciales (no Administrativos)", None),
]:
    with st.expander(f"📂 Detalle {clasificacion_label}"):
        if mask_val:
            sub = df_f[df_f["CLASIFICACION"] == mask_val]
        else:
            sub = df_f[df_f["CLASIFICACION"] != "Administrativo"]

        fig_det = px.bar(
            sub.groupby(["C_correccion", "Año"])["GRAN TOTAL"].sum().reset_index(),
            y="C_correccion", x="GRAN TOTAL", color="Año",
            barmode="group", height=600,
            title=f"Nómina {clasificacion_label} por CC y Año",
            labels={"GRAN TOTAL": "Total ($)", "C_correccion": "Centro de Costo"},
            color_discrete_sequence=px.colors.qualitative.Bold,
        )
        st.plotly_chart(fig_det, use_container_width=True)

        td_det = sub.pivot_table(index="C_correccion", columns=["Año", "MesNombre"], values="GRAN TOTAL", aggfunc="sum")
        td_det["Total"] = td_det.sum(axis=1)
        st.dataframe(td_det.style.format("{:,.0f}"), use_container_width=True)

# ── Análisis por Centro de Costo ───────────────────────────────────────────────
st.subheader("🏢 Análisis por Centro de Costo")

grafica_x_cc = df_f.groupby(["C_correccion", "Año", "Mes"]).agg(
    Empleados=("GRAN TOTAL", "count"),
    Total=("GRAN TOTAL", "sum"),
).reset_index()

fig_cc = px.scatter(
    grafica_x_cc,
    x="Empleados", y="Total", size="Total",
    color="Año", hover_name="C_correccion",
    size_max=60,
    title="Dispersión: Empleados vs Total Nómina por CC y Año",
    labels={"Total": "Total Nómina ($)"},
    color_discrete_sequence=px.colors.qualitative.Bold,
)
st.plotly_chart(fig_cc, use_container_width=True)

with st.expander("📋 Tabla por Centro de Costo (Total por Año y Mes)"):
    tabla_cc = df_f.pivot_table(
        index="C_correccion", columns=["Año", "Mes"], values="GRAN TOTAL", aggfunc="sum"
    )
    tabla_cc["Total"] = tabla_cc.sum(axis=1)
    st.dataframe(tabla_cc.style.format("{:,.0f}"), use_container_width=True)

with st.expander("📋 Tabla Nº Trabajadores por Centro de Costo"):
    tabla_cc_und = df_f.pivot_table(
        index="C_correccion", columns=["Año", "Mes"], values="GRAN TOTAL", aggfunc="count"
    )
    st.dataframe(tabla_cc_und.style.format("{:,.0f}"), use_container_width=True)

# ── Análisis por Cargos ────────────────────────────────────────────────────────
st.subheader("🎯 Análisis por Cargos")

df_cargos = df_f.merge(cargos, on="CARGO", how="left")
cargos_nulos = df_cargos["CORRECCION"].isnull().sum()
if cargos_nulos > 0:
    st.warning(f"Se encontraron {cargos_nulos} filas con valores nulos en la columna 'Cargos'.")

cg1, cg2 = st.columns(2)
with cg1:
    fig_carg = px.bar(
        df_cargos.groupby(["CORRECCION", "Año"])["GRAN TOTAL"].sum().reset_index(),
        x="GRAN TOTAL", y="CORRECCION", color="Año",
        barmode="group", height=600,
        title="Nómina por Cargo y Año",
        labels={"GRAN TOTAL": "Total ($)", "CORRECCION": "Cargo"},
        color_discrete_sequence=px.colors.qualitative.Bold,
    )
    st.plotly_chart(fig_carg, use_container_width=True)

with cg2:
    td_cargos = df_cargos.pivot_table(
        index="CORRECCION", columns=["Año", "MesNombre"], values="GRAN TOTAL", aggfunc="sum"
    )
    td_cargos["Total"] = td_cargos.sum(axis=1)
    with st.expander("📋 Tabla de Nómina por Cargos"):
        st.dataframe(td_cargos.style.format("{:,.0f}"), use_container_width=True)

# ── Análisis de Movimientos de Empleados ──────────────────────────────────────
st.subheader("🔄 Análisis de Movimientos de Empleados por Mes")

def obtener_mes_anterior(mes_num):
    return mes_num - 1 if mes_num > 1 else 12

def obtener_año_anterior(año, mes_num):
    """Si el mes es enero, el 'mes anterior' pertenece al año previo."""
    return año - 1 if mes_num == 1 else año

ma_col1, ma_col2 = st.columns(2)
with ma_col1:
    años_mov = sorted(df_f["Año"].unique())
    sel_año_mov = st.selectbox("Selecciona el Año", años_mov, index=len(años_mov)-1, key="mov_año")

with ma_col2:
    meses_año_sel = sorted(df_f[df_f["Año"] == sel_año_mov]["Mes"].unique())
    sel_mes_mov = st.selectbox(
        "Selecciona el Mes", meses_año_sel,
        format_func=lambda x: MESES_ES[x],
        index=len(meses_año_sel)-1, key="mov_mes"
    )

mes_ant_num = obtener_mes_anterior(sel_mes_mov)
año_ant     = obtener_año_anterior(sel_año_mov, sel_mes_mov)

df_actual   = df[( df["Año"] == sel_año_mov) & (df["Mes"] == sel_mes_mov)]
df_anterior = df[(df["Año"] == año_ant)      & (df["Mes"] == mes_ant_num)]

st.info(
    f"Comparando **{MESES_ES[sel_mes_mov]} {sel_año_mov}** "
    f"vs **{MESES_ES[mes_ant_num]} {año_ant}**  —  "
    f"Actual: **{len(df_actual)}** empls. | Anterior: **{len(df_anterior)}** empls."
)

cedulas_actual   = set(df_actual["CEDULA"])
cedulas_anterior = set(df_anterior["CEDULA"])
nuevos_ced       = cedulas_actual - cedulas_anterior
salientes_ced    = cedulas_anterior - cedulas_actual

mv1, mv2, mv3 = st.columns(3)
mv1.metric("Empleados periodo actual",  f"{len(cedulas_actual):,}", border=True)
mv2.metric("Nuevos ingresos",           f"{len(nuevos_ced):,}", f"+{len(nuevos_ced)}", border=True)
mv3.metric("Salientes / retiros",       f"{len(salientes_ced):,}", f"-{len(salientes_ced)}", border=True)

mc1, mc2 = st.columns(2)

# Nuevos empleados
nuevos_df = df_actual[df_actual["CEDULA"].isin(nuevos_ced)]
if not nuevos_df.empty:
    res_nuevos = nuevos_df.groupby("C. DE COSTOS").agg(
        Empleados=("C. DE COSTOS", "count"),
        Total=("GRAN TOTAL", "sum"),
    ).sort_values("Total", ascending=False).reset_index()
    with mc1:
        st.markdown(f"##### ➕ Nuevos en {MESES_ES[sel_mes_mov]} {sel_año_mov}")
        fig_nv = px.bar(res_nuevos, x="Total", y="C. DE COSTOS", color_discrete_sequence=["#2ecc71"], height=400)
        st.plotly_chart(fig_nv, use_container_width=True)
        with st.expander("Ver detalle nuevos"):
            st.dataframe(nuevos_df[["CEDULA","NOMBRE EMPLEADO","CARGO","GRAN TOTAL"]], use_container_width=True)
else:
    with mc1:
        st.info(f"No hubo nuevos ingresos en {MESES_ES[sel_mes_mov]} {sel_año_mov}.")

# Empleados salientes
salientes_df = df_anterior[df_anterior["CEDULA"].isin(salientes_ced)]
if not salientes_df.empty:
    res_sal = salientes_df.groupby("C. DE COSTOS").agg(
        Empleados=("C. DE COSTOS", "count"),
        Total=("GRAN TOTAL", "sum"),
    ).sort_values("Total", ascending=False).reset_index()
    with mc2:
        st.markdown(f"##### ➖ Salientes en {MESES_ES[sel_mes_mov]} {sel_año_mov}")
        fig_sal = px.bar(res_sal, x="Total", y="C. DE COSTOS", color_discrete_sequence=["#e74c3c"], height=400)
        st.plotly_chart(fig_sal, use_container_width=True)
        with st.expander("Ver detalle salientes"):
            st.dataframe(salientes_df[["CEDULA","NOMBRE EMPLEADO","CARGO","GRAN TOTAL"]], use_container_width=True)
else:
    with mc2:
        st.info(f"No hubo retiros en {MESES_ES[sel_mes_mov]} {sel_año_mov}.")

# ── Análisis de Ingresos del Trabajador ───────────────────────────────────────
st.subheader("💵 Análisis de Ingresos del Trabajador")

df_ing = df_f.copy()
df_ing["FECHA"] = pd.to_datetime(df_ing["FECHA"])
ing_cols = ["BASICO", "VACACIONES DISFRU", "HORAS ADICIONALES",
            "APOYO DE SOSTENIMIENTO", "OTROS DEVENGOS", "REINTEGROS", "INCAP. ENFERMEDAD"]

df_ing_grouped = df_ing.groupby(["Año", "Mes"])[ing_cols].sum().reset_index()
df_ing_grouped["MesNombre"] = df_ing_grouped["Mes"].map(MESES_ES)

fig_ing = make_subplots(
    rows=2, cols=4,
    subplot_titles=ing_cols,
    shared_xaxes=False,
)
colores_años = px.colors.qualitative.Bold
año_color_map = {año: colores_años[i % len(colores_años)] for i, año in enumerate(sorted(df_ing_grouped["Año"].unique()))}

for i, col_ing in enumerate(ing_cols):
    row = i // 4 + 1
    c   = i % 4 + 1
    for año in sorted(df_ing_grouped["Año"].unique()):
        d_año = df_ing_grouped[df_ing_grouped["Año"] == año].sort_values("Mes")
        fig_ing.add_trace(
            go.Scatter(
                x=d_año["MesNombre"], y=d_año[col_ing],
                mode="lines+markers", name=str(año),
                line=dict(color=año_color_map[año]),
                showlegend=(i == 0),
            ),
            row=row, col=c,
        )

fig_ing.update_layout(height=500, title_text="Ingresos por Componente y Año")
st.plotly_chart(fig_ing, use_container_width=True)

# ── Aportes y Parafiscales ─────────────────────────────────────────────────────
st.subheader("🏦 Aportes y Parafiscales")

aporte_cols = ["SENA", "ICBF", "CAJA", "SALUD", "PENSION", "ARL"]
df_ap = df_f.copy()
for c in aporte_cols:
    df_ap[c] = pd.to_numeric(df_ap[c], errors="coerce")

df_ap_g = df_ap.groupby(["Año", "Mes"])[aporte_cols].sum().reset_index()
df_ap_g["MesNombre"] = df_ap_g["Mes"].map(MESES_ES)

fig_ap = make_subplots(rows=2, cols=3, subplot_titles=aporte_cols)
for i, col_ap in enumerate(aporte_cols):
    row = i // 3 + 1
    c   = i % 3 + 1
    for año in sorted(df_ap_g["Año"].unique()):
        d_año = df_ap_g[df_ap_g["Año"] == año].sort_values("Mes")
        fig_ap.add_trace(
            go.Scatter(
                x=d_año["MesNombre"], y=d_año[col_ap],
                mode="lines+markers", name=str(año),
                line=dict(color=año_color_map.get(año, "#3498db")),
                showlegend=(i == 0),
            ),
            row=row, col=c,
        )

fig_ap.update_layout(height=500, title_text="Aportes y Parafiscales por Componente y Año")
st.plotly_chart(fig_ap, use_container_width=True)

# ── Provisiones ────────────────────────────────────────────────────────────────
st.subheader("📦 Provisiones")

prov_cols = ["CESANTIAS", "INT. CESANTIAS", "PRIMA DE SERVICIOS", "VACACIONES"]
df_pv = df_f.copy()
for c in prov_cols:
    df_pv[c] = pd.to_numeric(df_pv[c], errors="coerce")

df_pv_g = df_pv.groupby(["Año", "Mes"])[prov_cols].sum().reset_index()
df_pv_g["MesNombre"] = df_pv_g["Mes"].map(MESES_ES)

fig_pv = make_subplots(rows=1, cols=4, subplot_titles=prov_cols)
for i, col_pv in enumerate(prov_cols):
    for año in sorted(df_pv_g["Año"].unique()):
        d_año = df_pv_g[df_pv_g["Año"] == año].sort_values("Mes")
        fig_pv.add_trace(
            go.Scatter(
                x=d_año["MesNombre"], y=d_año[col_pv],
                mode="lines+markers", name=str(año),
                line=dict(color=año_color_map.get(año, "#9b59b6")),
                showlegend=(i == 0),
            ),
            row=1, col=i + 1,
        )

fig_pv.update_layout(height=350, title_text="Provisiones por Componente y Año")
st.plotly_chart(fig_pv, use_container_width=True)

# ── Comparativo interanual resumen ────────────────────────────────────────────
if len(años_m) >= 2:
    st.subheader("🆚 Comparativo Interanual")
    comp = df_f.groupby(["Año", "MesNombre", "Mes"])["GRAN TOTAL"].agg(
        Total="sum", Empleados="count"
    ).reset_index().sort_values(["Año", "Mes"])

    fig_comp = px.bar(
        comp, x="MesNombre", y="Total", color=comp["Año"].astype(str),
        barmode="group",
        title="Comparativo Total Nómina por Mes y Año",
        labels={"Total": "Total ($)", "MesNombre": "Mes", "color": "Año"},
        category_orders={"MesNombre": list(MESES_ES.values())},
        color_discrete_sequence=px.colors.qualitative.Bold,
    )
    st.plotly_chart(fig_comp, use_container_width=True)

    with st.expander("📋 Tabla comparativa interanual"):
        pivot_comp = df_f.pivot_table(
            index="MesNombre", columns="Año", values="GRAN TOTAL",
            aggfunc="sum", fill_value=0
        )
        año_cols = sorted(pivot_comp.columns)
        # Calcular variación entre años consecutivos
        for j in range(1, len(año_cols)):
            a_prev_c = año_cols[j-1]
            a_curr_c = año_cols[j]
            pivot_comp[f"Var% {a_prev_c}→{a_curr_c}"] = (
                (pivot_comp[a_curr_c] - pivot_comp[a_prev_c]) / pivot_comp[a_prev_c].replace(0, np.nan) * 100
            ).round(1)
        st.dataframe(pivot_comp.style.format("{:,.0f}"), use_container_width=True)
