import streamlit as st
import pandas as pd
import numpy as np
from streamlit_gsheets import GSheetsConnection
import traceback
import time
import plotly.express as px
import plotly.graph_objects as go

# ── Conexión ──────────────────────────────────────────────────────────────────
conn = st.connection("gsheets", type=GSheetsConnection)

try:
    gastos = conn.read(worksheet="Gastos", ttl=0)
    placeholder = st.empty()
    placeholder.success("Conexión exitosa!")
    time.sleep(2)
    placeholder.empty()
except Exception as e:
    placeholder = st.empty()
    placeholder.error(f"Error al conectar con Google Sheets: {str(e)}")
    placeholder.error(f"Traceback: {traceback.format_exc()}")
    placeholder.empty()

st.title("💰 Gastos Generales")

# ── Centros de costo ──────────────────────────────────────────────────────────
centros = pd.read_excel("centros_costo.xlsx")
centros = centros.rename(columns={"Etiquetas de fila": "NOMB SUBC"})

gastos.columns = gastos.columns.str.strip()
gastos = gastos.rename(columns={"SALDO MOV.": "SALDO"})

gastos["FECHA"] = pd.to_datetime(gastos["FECHA"], format="%Y/%m/%d")
gastos["SALDO"] = pd.to_numeric(gastos["SALDO"], errors="coerce").fillna(0)
gastos["MES"]   = gastos["FECHA"].dt.month
gastos["ANOS"]  = gastos["FECHA"].dt.year
gastos["DIAS"]  = gastos["FECHA"].dt.day

MESES_ES = {
    1:"Enero", 2:"Febrero", 3:"Marzo", 4:"Abril", 5:"Mayo", 6:"Junio",
    7:"Julio", 8:"Agosto", 9:"Septiembre", 10:"Octubre", 11:"Noviembre", 12:"Diciembre",
}

combinado = pd.merge(gastos, centros, on="NOMB SUBC", how="left")
años_disponibles = sorted(combinado["ANOS"].unique())

# ── Métricas dinámicas por año ────────────────────────────────────────────────
st.subheader("📊 Indicadores por Año")

COLORES_AÑOS = px.colors.qualitative.Bold

# Calcular métricas para cada año disponible
metricas_años = {}
for año in años_disponibles:
    d = combinado[combinado["ANOS"] == año]
    td = d.pivot_table(index="MES", values="SALDO", aggfunc="sum").reset_index()
    metricas_años[año] = {
        "total":    td["SALDO"].sum(),
        "promedio": td["SALDO"].mean(),
        "meses":    len(td["MES"].unique()),
        "td":       td,
    }

# Renderizar métricas en grupos de 3 columnas por año
for i, año in enumerate(años_disponibles):
    m    = metricas_años[año]
    prev = años_disponibles[i-1] if i > 0 else None
    mp   = metricas_años.get(prev, {})

    dif_total = ((m["total"] - mp.get("total", 0)) / mp.get("total", 1)) * 100 if prev else None
    dif_prom  = ((m["promedio"] - mp.get("promedio", 0)) / mp.get("promedio", 1)) * 100 if prev else None

    c1, c2, c3 = st.columns(3)
    c1.metric(
        f"Total Gastos {año}", f"${m['total']:,.0f}",
        f"{dif_total:+.1f}%" if dif_total is not None else None,
        border=True
    )
    c2.metric(
        f"Promedio Mensual {año}", f"${m['promedio']:,.0f}",
        f"{dif_prom:+.1f}%" if dif_prom is not None else None,
        border=True
    )
    c3.metric(f"Meses medidos {año}", str(m["meses"]), border=True)

# Aviso si no hay datos 2026
if 2026 not in años_disponibles:
    st.info("ℹ️ Aún no hay datos de **2026** en la hoja de Gastos. Las métricas aparecerán automáticamente cuando se agreguen.")

# ── Comportamiento mensual comparativo ───────────────────────────────────────
st.subheader("📈 Comportamiento Mensual de Gastos")

td_mensual = combinado.pivot_table(index=["ANOS", "MES"], values="SALDO", aggfunc="sum").reset_index()
td_mensual["MesNombre"] = td_mensual["MES"].map(MESES_ES)

fig_linea = px.line(
    td_mensual, x="MES", y="SALDO",
    color=td_mensual["ANOS"].astype(str),
    markers=True, line_shape="spline",
    labels={"SALDO": "Total Gastos ($)", "MES": "Mes", "color": "Año"},
    title="Evolución mensual de Gastos por Año",
    color_discrete_sequence=COLORES_AÑOS,
)
fig_linea.update_xaxes(tickvals=list(MESES_ES.keys()), ticktext=list(MESES_ES.values()))
st.plotly_chart(fig_linea, use_container_width=True)

# Tabla resumen
with st.expander("📋 Tabla comparativa mensual por año"):
    pivot_comp = combinado.pivot_table(
        index="MES", columns="ANOS", values="SALDO", aggfunc="sum", fill_value=0
    )
    pivot_comp.index = pivot_comp.index.map(MESES_ES)
    # Agregar variación %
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

centros_costo = combinado["UNIDAD FUNCIONAL"].dropna().unique()

col1, col2, col3 = st.columns(3)
with col1:
    st.multiselect("Selecciona la unidad funcional", sorted(centros_costo), key="centro_costo")
with col2:
    st.multiselect("Selecciona un año", sorted(gastos["ANOS"].unique()), key="anio")
with col3:
    st.multiselect(
        "Selecciona un mes", sorted(gastos["MES"].unique()),
        format_func=lambda x: MESES_ES[x], key="mes"
    )

combinado_filtrado = combinado.copy()
if st.session_state.centro_costo:
    combinado_filtrado = combinado_filtrado[combinado_filtrado["UNIDAD FUNCIONAL"].isin(st.session_state.centro_costo)]
if st.session_state.anio:
    combinado_filtrado = combinado_filtrado[combinado_filtrado["ANOS"].isin(st.session_state.anio)]
if st.session_state.mes:
    combinado_filtrado = combinado_filtrado[combinado_filtrado["MES"].isin(st.session_state.mes)]

if not combinado_filtrado.empty:
    # ── Gastos por Unidad Funcional ───────────────────────────────────────────
    st.subheader("🏢 Gastos por Unidad Funcional")

    uf_total = combinado_filtrado.groupby(["UNIDAD FUNCIONAL", "ANOS"])["SALDO"].sum().reset_index()
    fig_uf = px.bar(
        uf_total, x="UNIDAD FUNCIONAL", y="SALDO",
        color=uf_total["ANOS"].astype(str), barmode="group",
        labels={"SALDO": "Total ($)", "ANOS": "Año"},
        color_discrete_sequence=COLORES_AÑOS,
        height=500,
    )
    fig_uf.update_layout(xaxis_tickangle=-45)
    st.plotly_chart(fig_uf, use_container_width=True)

    # ── Gastos por Centro de Costo ────────────────────────────────────────────
    st.subheader("📊 Gastos por Centro de Costo")

    fig_cc = px.bar(
        combinado_filtrado, x="TITULO", y="SALDO",
        color=combinado_filtrado["ANOS"].astype(str), barmode="group",
        labels={"SALDO": "Total ($)", "TITULO": "Centro de Costo", "color": "Año"},
        color_discrete_sequence=COLORES_AÑOS,
    )
    fig_cc.update_layout(xaxis_tickangle=-45)
    st.plotly_chart(fig_cc, use_container_width=True)

    with st.expander("📋 Tabla de gastos por Centro de Costo"):
        td_centros = combinado_filtrado.pivot_table(
            index="TITULO", columns="ANOS", values="SALDO", aggfunc="sum", fill_value=0
        ).reset_index()
        st.dataframe(td_centros.style.format({c: "{:,.0f}" for c in td_centros.columns if c != "TITULO"}), use_container_width=True)

    # ── Análisis detallado por CC ─────────────────────────────────────────────
    st.subheader("🔍 Análisis Detallado por Centro de Costo")
    listado_cc = sorted(combinado_filtrado["TITULO"].dropna().unique())
    st.multiselect("Selecciona un centro de costo", listado_cc, key="list_cc")

    combinado_filtrado2 = combinado_filtrado.copy()
    if st.session_state.list_cc:
        combinado_filtrado2 = combinado_filtrado[combinado_filtrado["TITULO"].isin(st.session_state.list_cc)]

    if not combinado_filtrado2.empty:
        cc_mensual = combinado_filtrado2.pivot_table(
            index=["ANOS", "MES"], values="SALDO", aggfunc="sum"
        ).reset_index()
        cc_mensual["MesNombre"] = cc_mensual["MES"].map(MESES_ES)

        fig_cc2 = px.line(
            cc_mensual, x="MES", y="SALDO",
            color=cc_mensual["ANOS"].astype(str),
            markers=True, line_shape="spline",
            title="Comportamiento mensual por Centros de Costo seleccionados",
            labels={"SALDO": "Total ($)", "MES": "Mes", "color": "Año"},
            color_discrete_sequence=COLORES_AÑOS,
        )
        fig_cc2.update_xaxes(tickvals=list(MESES_ES.keys()), ticktext=list(MESES_ES.values()))
        st.plotly_chart(fig_cc2, use_container_width=True)

        # Gráfica de área apilada
        fig_area = px.area(
            cc_mensual, x="MES", y="SALDO",
            color=cc_mensual["ANOS"].astype(str),
            line_shape="spline",
            title="Área comparativa por Año",
            labels={"SALDO": "Total ($)", "MES": "Mes", "color": "Año"},
            color_discrete_sequence=COLORES_AÑOS,
        )
        fig_area.update_xaxes(tickvals=list(MESES_ES.keys()), ticktext=list(MESES_ES.values()))
        st.plotly_chart(fig_area, use_container_width=True)

        with st.expander("📋 Movimiento mensual por Tercero"):
            td_xcc = combinado_filtrado2.pivot_table(
                index=["NIT", "NOMBRE"], columns=["ANOS", "MES"], values="SALDO",
                aggfunc="sum", fill_value=0
            )
            td_xcc["Total"] = td_xcc.sum(axis=1)
            st.dataframe(td_xcc.style.format("{:,.0f}"), use_container_width=True)

        st.subheader("📑 Análisis por Cuenta Contable")
        cc_cuenta = combinado_filtrado2.groupby(["CUENTA DESCRIPCION", "ANOS"])["SALDO"].sum().reset_index()
        fig_cta = px.bar(
            cc_cuenta, y="CUENTA DESCRIPCION", x="SALDO",
            color=cc_cuenta["ANOS"].astype(str), barmode="group",
            height=800, labels={"SALDO": "Total ($)", "color": "Año"},
            title="Gastos por Cuenta Contable y Año",
            color_discrete_sequence=COLORES_AÑOS,
        )
        st.plotly_chart(fig_cta, use_container_width=True)

else:
    st.info("No hay datos para mostrar con los filtros seleccionados.")
