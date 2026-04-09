import streamlit as st
from streamlit_gsheets import GSheetsConnection
import traceback
import time
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# ── Conexión ──────────────────────────────────────────────────────────────────
conn = st.connection("gsheets", type=GSheetsConnection)

try:
    df = conn.read(worksheet="Cuentas_medicas", ttl=0)
    placeholder = st.empty()
    placeholder.success("Conexión exitosa!")
    time.sleep(2)
    placeholder.empty()
except Exception as e:
    placeholder = st.empty()
    placeholder.error(f"Error al conectar con Google Sheets: {str(e)}")
    placeholder.error(f"Traceback: {traceback.format_exc()}")
    placeholder.empty()

st.title("🏥 Cuentas Médicas")
st.subheader("Servicios prestados a Proinsalud por parte de otros prestadores")

df.columns = df.columns.str.strip()
df["FECHA"]   = pd.to_datetime(df["FECHA"], format="%Y/%m/%d")
df["DEBITOS"] = pd.to_numeric(df["DEBITOS"], errors="coerce").fillna(0).astype(int)
df["CREDITOS"]= pd.to_numeric(df["CREDITOS"], errors="coerce").fillna(0).astype(int)
df["SALDO"]   = pd.to_numeric(df["SALDO"],   errors="coerce").fillna(0).astype(int)
df["Mes"]     = df["FECHA"].dt.month
df["Ano"]     = df["FECHA"].dt.year

MESES_ES = {
    1:"Enero", 2:"Febrero", 3:"Marzo", 4:"Abril", 5:"Mayo", 6:"Junio",
    7:"Julio", 8:"Agosto", 9:"Septiembre", 10:"Octubre", 11:"Noviembre", 12:"Diciembre",
}
df["MesNombre"] = df["Mes"].map(MESES_ES)

años_disponibles = sorted(df["Ano"].unique())
COLORES_AÑOS = px.colors.qualitative.Bold

# ── Métricas dinámicas por año ────────────────────────────────────────────────
st.subheader("📊 Indicadores por Año")

metricas_años = {}
for año in años_disponibles:
    d = df[df["Ano"] == año]
    td = d.pivot_table(index="Mes", values="SALDO", aggfunc="sum").reset_index()
    metricas_años[año] = {
        "total":    td["SALDO"].sum(),
        "promedio": td["SALDO"].mean(),
        "meses":    len(td["Mes"].unique()),
    }

for i, año in enumerate(años_disponibles):
    m    = metricas_años[año]
    prev = años_disponibles[i-1] if i > 0 else None
    mp   = metricas_años.get(prev, {})

    dif_total = ((m["total"] - mp.get("total", 0)) / mp.get("total", 1)) * 100 if prev else None
    dif_prom  = ((m["promedio"] - mp.get("promedio", 0)) / mp.get("promedio", 1)) * 100 if prev else None

    c1, c2, c3 = st.columns(3)
    c1.metric(
        f"Total CM {año}", f"${m['total']:,.0f}",
        f"{dif_total:+.1f}%" if dif_total is not None else None,
        border=True
    )
    c2.metric(
        f"Promedio CM {año}", f"${m['promedio']:,.0f}",
        f"{dif_prom:+.1f}%" if dif_prom is not None else None,
        border=True
    )
    c3.metric(f"Meses medidos {año}", str(m["meses"]), border=True)

if 2026 not in años_disponibles:
    st.info("ℹ️ Aún no hay datos de **2026**. Las métricas aparecerán automáticamente cuando se agreguen.")

# ── Comportamiento mensual comparativo ───────────────────────────────────────
st.subheader("📈 Comportamiento Mensual de Cuentas Médicas")

td_mensual = df.pivot_table(index=["Ano", "Mes"], values="SALDO", aggfunc="sum").reset_index()
td_mensual["MesNombre"] = td_mensual["Mes"].map(MESES_ES)

fig_linea = px.line(
    td_mensual, x="Mes", y="SALDO",
    color=td_mensual["Ano"].astype(str),
    markers=True, line_shape="spline",
    title="Evolución mensual de Cuentas Médicas por Año",
    labels={"SALDO": "Total ($)", "Mes": "Mes", "color": "Año"},
    color_discrete_sequence=COLORES_AÑOS,
)
fig_linea.update_xaxes(tickvals=list(MESES_ES.keys()), ticktext=list(MESES_ES.values()))
st.plotly_chart(fig_linea, use_container_width=True)

# Gráfica de barras comparativa
fig_barra = px.bar(
    td_mensual, x="MesNombre", y="SALDO",
    color=td_mensual["Ano"].astype(str), barmode="group",
    title="Comparativo mensual por Año",
    labels={"SALDO": "Total ($)", "MesNombre": "Mes", "color": "Año"},
    category_orders={"MesNombre": list(MESES_ES.values())},
    color_discrete_sequence=COLORES_AÑOS,
)
st.plotly_chart(fig_barra, use_container_width=True)

with st.expander("📋 Tabla comparativa mensual por año"):
    pivot_comp = df.pivot_table(
        index="MesNombre", columns="Ano", values="SALDO", aggfunc="sum", fill_value=0
    )
    año_cols = sorted(pivot_comp.columns)
    for j in range(1, len(año_cols)):
        a_prev_c = año_cols[j-1]
        a_curr_c = año_cols[j]
        pivot_comp[f"Var% {a_prev_c}→{a_curr_c}"] = (
            (pivot_comp[a_curr_c] - pivot_comp[a_prev_c]) / pivot_comp[a_prev_c].replace(0, np.nan) * 100
        ).round(1)
    st.dataframe(pivot_comp.style.format("{:,.0f}"), use_container_width=True)

# ── Filtros ───────────────────────────────────────────────────────────────────
st.subheader("🔎 Filtros del Dashboard")

unidad_funcional = sorted(df["Correccion 2"].dropna().unique())

col1, col2, col3 = st.columns(3)
with col1:
    st.multiselect("Selecciona la unidad funcional", unidad_funcional, key="u_funcional")
with col2:
    st.multiselect("Selecciona un año", años_disponibles, key="anio")
with col3:
    st.multiselect(
        "Selecciona un mes", sorted(df["Mes"].unique()),
        format_func=lambda x: MESES_ES[x], key="mes"
    )

cuentas_filtrado = df.copy()
if st.session_state.u_funcional:
    cuentas_filtrado = cuentas_filtrado[cuentas_filtrado["Correccion 2"].isin(st.session_state.u_funcional)]
if st.session_state.anio:
    cuentas_filtrado = cuentas_filtrado[cuentas_filtrado["Ano"].isin(st.session_state.anio)]
if st.session_state.mes:
    cuentas_filtrado = cuentas_filtrado[cuentas_filtrado["Mes"].isin(st.session_state.mes)]

if not cuentas_filtrado.empty:
    # ── Gráfica por Centro de Costo ───────────────────────────────────────────
    st.subheader("🏢 Análisis por Centro de Costo")

    cf_cc = cuentas_filtrado.groupby(["Correccion 1", "Ano"])["SALDO"].sum().reset_index()
    fig_cc = px.bar(
        cf_cc, x="Correccion 1", y="SALDO",
        color=cf_cc["Ano"].astype(str), barmode="group",
        labels={"SALDO": "Total ($)", "Correccion 1": "Centro de Costo", "color": "Año"},
        title="Cuentas Médicas por Centro de Costo y Año",
        color_discrete_sequence=COLORES_AÑOS,
    )
    fig_cc.update_layout(xaxis_tickangle=-45)
    st.plotly_chart(fig_cc, use_container_width=True)

    with st.expander("📋 Tabla detalle por Centro de Costo y Año"):
        td_centros = cuentas_filtrado.pivot_table(
            index="Correccion 1", columns=["Ano", "Mes"],
            values="SALDO", aggfunc="sum", fill_value=0
        ).reset_index()
        st.dataframe(td_centros, use_container_width=True)

    # ── Sunburst: distribución año > CC ──────────────────────────────────────
    st.subheader("🌐 Distribución por Año y Centro de Costo")
    sun_data = cuentas_filtrado.groupby(["Ano", "Correccion 1"])["SALDO"].sum().reset_index()
    sun_data["Ano"] = sun_data["Ano"].astype(str)
    # Eliminar filas con NaN en columnas del path o con SALDO <= 0
    sun_data = sun_data.dropna(subset=["Ano", "Correccion 1"])
    sun_data = sun_data[sun_data["SALDO"] > 0]

    with st.expander("🔍 Debug: ver datos del sunburst"):
        st.write(f"Filas en sun_data: {len(sun_data)}")
        st.dataframe(sun_data)

    if sun_data.empty:
        st.warning("No hay datos válidos para mostrar el gráfico de distribución.")
    else:
        fig_sun = px.sunburst(
            sun_data, path=["Ano", "Correccion 1"], values="SALDO",
            title="Distribución de Cuentas Médicas (Año → CC)",
            color_discrete_sequence=px.colors.qualitative.Pastel,
        )
        fig_sun.update_layout(height=500)
        st.plotly_chart(fig_sun, use_container_width=True)

    # ── Análisis detallado por CC ─────────────────────────────────────────────
    st.subheader("🔍 Análisis Detallado por Centro de Costo")
    st.multiselect(
        "Selecciona el centro de costo para análisis detallado",
        sorted(cuentas_filtrado["Correccion 1"].dropna().unique()),
        key="list_cc"
    )

    if st.session_state.list_cc:
        cuentas_filtrado = cuentas_filtrado[cuentas_filtrado["Correccion 1"].isin(st.session_state.list_cc)]

    if not cuentas_filtrado.empty:
        # Evolución mensual por año
        cf_mensual = cuentas_filtrado.pivot_table(
            index=["Ano", "Mes"], values="SALDO", aggfunc="sum"
        ).reset_index()
        cf_mensual["MesNombre"] = cf_mensual["Mes"].map(MESES_ES)

        fig_ev = px.line(
            cf_mensual, x="Mes", y="SALDO",
            color=cf_mensual["Ano"].astype(str),
            markers=True, line_shape="spline",
            title="Evolución mensual por CC seleccionado",
            labels={"SALDO": "Total ($)", "Mes": "Mes", "color": "Año"},
            color_discrete_sequence=COLORES_AÑOS,
        )
        fig_ev.update_xaxes(tickvals=list(MESES_ES.keys()), ticktext=list(MESES_ES.values()))
        st.plotly_chart(fig_ev, use_container_width=True)

        det1, det2 = st.columns(2)
        with det1:
            st.markdown("##### 🏪 Por Proveedor")
            prov_data = cuentas_filtrado.groupby(["Nombre Proveedor", "Ano"])["SALDO"].sum().reset_index()
            fig_prov = px.bar(
                prov_data, x="SALDO", y="Nombre Proveedor",
                color=prov_data["Ano"].astype(str), barmode="group",
                height=700, labels={"SALDO": "Total ($)", "color": "Año"},
                color_discrete_sequence=COLORES_AÑOS,
            )
            st.plotly_chart(fig_prov, use_container_width=True)

        with det2:
            st.markdown("##### 📑 Por Cuenta Contable")
            cta_data = cuentas_filtrado.groupby(["DESCRIPCION", "Ano"])["SALDO"].sum().reset_index()
            fig_cta = px.bar(
                cta_data, x="SALDO", y="DESCRIPCION",
                color=cta_data["Ano"].astype(str), barmode="group",
                height=700, labels={"SALDO": "Total ($)", "color": "Año"},
                color_discrete_sequence=COLORES_AÑOS,
            )
            st.plotly_chart(fig_cta, use_container_width=True)

        # Tabla top proveedores
        with st.expander("📋 Top Proveedores por Año"):
            td_prov = cuentas_filtrado.pivot_table(
                index="Nombre Proveedor", columns="Ano",
                values="SALDO", aggfunc="sum", fill_value=0
            )
            td_prov["Total"] = td_prov.sum(axis=1)
            td_prov = td_prov.sort_values("Total", ascending=False)
            st.dataframe(td_prov.style.format("{:,.0f}"), use_container_width=True)

else:
    st.info("No hay datos con los filtros seleccionados.")