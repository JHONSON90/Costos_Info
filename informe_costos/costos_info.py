import streamlit as st
import pandas as pd
import numpy as np
from streamlit_gsheets import GSheetsConnection
import traceback
import time
import plotly.express as px
import plotly.graph_objects as go

st.title("📊 Informe de Costos")

conn = st.connection("gsheets", type=GSheetsConnection)

try:
    df = conn.read(worksheet="Informe_costos", ttl=0)
    placeholder = st.empty()
    placeholder.success("Conexión exitosa!")
    time.sleep(2)
    placeholder.empty()
except Exception as e:
    placeholder = st.empty()
    placeholder.error(f"Error al conectar con Google Sheets: {str(e)}")
    placeholder.error(f"Traceback: {traceback.format_exc()}")
    placeholder.empty()

df.columns = df.columns.str.strip()
df["FECHA"] = pd.to_datetime(df["FECHA"], format="%d/%m/%Y")
df["VALOR"] = pd.to_numeric(df["VALOR"], errors="coerce").fillna(0).astype(int)
df["Mes"]   = df["FECHA"].dt.month
df["Ano"]   = df["FECHA"].dt.year

MESES_ES = {
    1:"Enero", 2:"Febrero", 3:"Marzo", 4:"Abril", 5:"Mayo", 6:"Junio",
    7:"Julio", 8:"Agosto", 9:"Septiembre", 10:"Octubre", 11:"Noviembre", 12:"Diciembre",
}
df["MesNombre"] = df["Mes"].map(MESES_ES)

años_disponibles = sorted(df["Ano"].unique())
COLORES_AÑOS = px.colors.qualitative.Bold

# ── Métricas por año ──────────────────────────────────────────────────────────
st.subheader("📊 Indicadores por Año")

metricas_años = {}
for año in años_disponibles:
    d  = df[df["Ano"] == año]
    td = d.pivot_table(index="Mes", values="VALOR", aggfunc="sum").reset_index()
    metricas_años[año] = {
        "total":    td["VALOR"].sum(),
        "promedio": td["VALOR"].mean(),
        "meses":    len(td["Mes"].unique()),
    }

for i, año in enumerate(años_disponibles):
    m    = metricas_años[año]
    prev = años_disponibles[i-1] if i > 0 else None
    mp   = metricas_años.get(prev, {})

    dif_total = ((m["total"] - mp.get("total", 0)) / mp.get("total", 1)) * 100 if prev else None
    dif_prom  = ((m["promedio"] - mp.get("promedio", 0)) / mp.get("promedio", 1)) * 100 if prev else None

    c1, c2, c3 = st.columns(3)
    c1.metric(f"Total Costos {año}", f"${m['total']:,.0f}",
              f"{dif_total:+.1f}%" if dif_total is not None else None, border=True)
    c2.metric(f"Promedio Mensual {año}", f"${m['promedio']:,.0f}",
              f"{dif_prom:+.1f}%" if dif_prom is not None else None, border=True)
    c3.metric(f"Meses medidos {año}", str(m["meses"]), border=True)

# ── Comportamiento mensual ─────────────────────────────────────────────────────
st.subheader("📈 Comportamiento Mensual de Costos")

td_mensual = df.pivot_table(index=["Mes", "Ano"], values="VALOR", aggfunc="sum").reset_index()

fig_linea = px.line(
    td_mensual, x="Mes", y="VALOR",
    color=td_mensual["Ano"].astype(str),
    markers=True, line_shape="spline",
    title="Evolución mensual de Costos por Año",
    labels={"VALOR": "Total ($)", "Mes": "Mes", "color": "Año"},
    color_discrete_sequence=COLORES_AÑOS,
)
fig_linea.update_xaxes(tickvals=list(MESES_ES.keys()), ticktext=list(MESES_ES.values()))
st.plotly_chart(fig_linea, use_container_width=True)

# ── Análisis por componente ────────────────────────────────────────────────────
st.subheader("🧩 Análisis por Componente")

comp_data = df.groupby(["DETALLE", "Ano"])["VALOR"].sum().reset_index()
fig_comp = px.bar(
    comp_data, x="DETALLE", y="VALOR",
    color=comp_data["Ano"].astype(str), barmode="group",
    title="Costos por Componente y Año",
    labels={"VALOR": "Total ($)", "DETALLE": "Componente", "color": "Año"},
    color_discrete_sequence=COLORES_AÑOS,
)
fig_comp.update_layout(xaxis_tickangle=-45)
st.plotly_chart(fig_comp, use_container_width=True)

td_componentes = df.pivot_table(index="DETALLE", columns="Ano", values="VALOR", aggfunc="sum", fill_value=0).reset_index()
with st.expander("📋 Tabla detallada por Componente y Año"):
    st.dataframe(td_componentes.style.format({c: "{:,.0f}" for c in td_componentes.columns if c != "DETALLE"}), use_container_width=True)

# ── Filtros ───────────────────────────────────────────────────────────────────
st.subheader("🔎 Filtros del Dashboard")

col1, col2, col3 = st.columns(3)
with col1:
    st.multiselect("Selecciona un componente", sorted(df["DETALLE"].unique()), key="componente")
with col2:
    st.multiselect("Selecciona un año", años_disponibles, key="anio")
with col3:
    st.multiselect("Selecciona un mes", sorted(df["Mes"].unique()),
                   format_func=lambda x: MESES_ES[x], key="mes")

df_f = df.copy()
if st.session_state.componente:
    df_f = df_f[df_f["DETALLE"].isin(st.session_state.componente)]
if st.session_state.anio:
    df_f = df_f[df_f["Ano"].isin(st.session_state.anio)]
if st.session_state.mes:
    df_f = df_f[df_f["Mes"].isin(st.session_state.mes)]

if not df_f.empty:
    fc1, fc2 = st.columns(2)
    with fc1:
        st.markdown("##### 📅 Costos por Mes y Componente")
        fig_mes = px.bar(
            df_f.groupby(["MesNombre", "Mes", "Ano"])["VALOR"].sum().reset_index(),
            x="MesNombre", y="VALOR",
            color=df_f.groupby(["MesNombre", "Mes", "Ano"])["VALOR"].sum().reset_index()["Ano"].astype(str),
            barmode="group",
            labels={"VALOR": "Total ($)", "MesNombre": "Mes", "color": "Año"},
            category_orders={"MesNombre": list(MESES_ES.values())},
            color_discrete_sequence=COLORES_AÑOS,
            height=500,
        )
        st.plotly_chart(fig_mes, use_container_width=True)

        with st.expander("📋 Tabla por Mes"):
            pivot_mes = df_f.pivot_table(
                index="MesNombre", columns="Ano", values="VALOR",
                aggfunc="sum", fill_value=0
            )
            año_cols = sorted(pivot_mes.columns)
            for j in range(1, len(año_cols)):
                a_prev_c = año_cols[j-1]
                a_curr_c = año_cols[j]
                pivot_mes[f"Var% {a_prev_c}→{a_curr_c}"] = (
                    (pivot_mes[a_curr_c] - pivot_mes[a_prev_c]) / pivot_mes[a_prev_c].replace(0, np.nan) * 100
                ).round(1)
            st.dataframe(pivot_mes.style.format("{:,.0f}"), use_container_width=True)

    with fc2:
        st.markdown("##### 🏢 Costos por Centro de Costo")
        cc_data = df_f.groupby(["correccion cc", "Ano"])["VALOR"].sum().reset_index()
        fig_cc = px.bar(
            cc_data, y="correccion cc", x="VALOR",
            color=cc_data["Ano"].astype(str), barmode="group", height=600,
            labels={"VALOR": "Total ($)", "correccion cc": "Centro de Costo", "color": "Año"},
            color_discrete_sequence=COLORES_AÑOS,
        )
        st.plotly_chart(fig_cc, use_container_width=True)

        with st.expander("📋 Tabla por Centro de Costo"):
            pivot_cc = df_f.pivot_table(
                index="correccion cc", columns="Ano", values="VALOR",
                aggfunc="sum", fill_value=0
            )
            st.dataframe(pivot_cc.style.format("{:,.0f}"), use_container_width=True)
