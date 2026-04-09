import streamlit as st
import pandas as pd
import numpy as np
from streamlit_gsheets import GSheetsConnection
import traceback
import time
import plotly.express as px
import plotly.graph_objects as go

st.title("🎖️ Informe de Honorarios")

conn = st.connection("gsheets", type=GSheetsConnection)

try:
    df = conn.read(worksheet="Honorarios", ttl=0)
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
df["FECHA"] = pd.to_datetime(df["FECHA"], format="%Y/%m/%d")
df["Mes"]   = df["FECHA"].dt.month
df["Anio"]  = df["FECHA"].dt.year
df["SALDO"] = pd.to_numeric(df["SALDO"], errors="coerce").fillna(0)

MESES_ES = {
    1:"Enero", 2:"Febrero", 3:"Marzo", 4:"Abril", 5:"Mayo", 6:"Junio",
    7:"Julio", 8:"Agosto", 9:"Septiembre", 10:"Octubre", 11:"Noviembre", 12:"Diciembre",
}
df["MesNombre"] = df["Mes"].map(MESES_ES)

años_disponibles = sorted(df["Anio"].unique())
COLORES_AÑOS = px.colors.qualitative.Bold

# ── Métricas dinámicas por año ────────────────────────────────────────────────
st.subheader("📊 Indicadores por Año")

metricas_años = {}
for año in años_disponibles:
    d  = df[df["Anio"] == año]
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
    c1.metric(f"Total Honorarios {año}", f"${m['total']:,.0f}",
              f"{dif_total:+.1f}%" if dif_total is not None else None, border=True)
    c2.metric(f"Promedio Mensual {año}", f"${m['promedio']:,.0f}",
              f"{dif_prom:+.1f}%" if dif_prom is not None else None, border=True)
    c3.metric(f"Meses medidos {año}", str(m["meses"]), border=True)

# ── Evolución mensual comparativa ─────────────────────────────────────────────
st.subheader("📈 Comportamiento Mensual de Honorarios")

td_mensual = df.pivot_table(index=["Anio", "Mes"], values="SALDO", aggfunc="sum").reset_index()

fig_linea = px.line(
    td_mensual, x="Mes", y="SALDO",
    color=td_mensual["Anio"].astype(str),
    markers=True, line_shape="spline",
    title="Evolución mensual de Honorarios por Año",
    labels={"SALDO": "Total ($)", "Mes": "Mes", "color": "Año"},
    color_discrete_sequence=COLORES_AÑOS,
)
fig_linea.update_xaxes(tickvals=list(MESES_ES.keys()), ticktext=list(MESES_ES.values()))
st.plotly_chart(fig_linea, use_container_width=True)

with st.expander("📋 Tabla comparativa mensual"):
    pivot_comp = df.pivot_table(
        index="MesNombre", columns="Anio", values="SALDO", aggfunc="sum", fill_value=0
    )
    año_cols = sorted(pivot_comp.columns)
    for j in range(1, len(año_cols)):
        a_prev_c = año_cols[j-1]
        a_curr_c = año_cols[j]
        pivot_comp[f"Var% {a_prev_c}→{a_curr_c}"] = (
            (pivot_comp[a_curr_c] - pivot_comp[a_prev_c]) / pivot_comp[a_prev_c].replace(0, np.nan) * 100
        ).round(1)
    st.dataframe(pivot_comp.style.format("{:,.0f}"), use_container_width=True)

# ── Honorarios por Especialidad (comparativo) ─────────────────────────────────
st.subheader("🩺 Honorarios por Especialidad")

esp_data = df.groupby(["CORRECCION 1", "Anio"])["SALDO"].sum().reset_index()
fig_esp = px.bar(
    esp_data, x="CORRECCION 1", y="SALDO",
    color=esp_data["Anio"].astype(str), barmode="group", height=500,
    title="Honorarios por Especialidad y Año",
    labels={"SALDO": "Total ($)", "CORRECCION 1": "Especialidad", "color": "Año"},
    color_discrete_sequence=COLORES_AÑOS,
)
fig_esp.update_layout(xaxis_tickangle=-45)
st.plotly_chart(fig_esp, use_container_width=True)

# ── Filtros ───────────────────────────────────────────────────────────────────
st.subheader("🔎 Filtros del Dashboard")

col1, col2, col3 = st.columns(3)
with col1:
    st.multiselect("Selecciona la especialidad", sorted(df["CORRECCION 1"].dropna().unique()), key="especialidad")
with col2:
    st.multiselect("Selecciona un año", años_disponibles, key="anio")
with col3:
    st.multiselect("Selecciona un mes", sorted(df["Mes"].unique()),
                   format_func=lambda x: MESES_ES[x], key="mes")

df_f = df.copy()
if st.session_state.especialidad:
    df_f = df_f[df_f["CORRECCION 1"].isin(st.session_state.especialidad)]
if st.session_state.anio:
    df_f = df_f[df_f["Anio"].isin(st.session_state.anio)]
if st.session_state.mes:
    df_f = df_f[df_f["Mes"].isin(st.session_state.mes)]

if not df_f.empty:
    fc1, fc2 = st.columns(2)
    with fc1:
        st.markdown("##### 📅 Comportamiento mensual por Especialidad")
        esp_mes = df_f.groupby(["MesNombre", "Mes", "Anio"])["SALDO"].sum().reset_index()
        fig_em = px.bar(
            esp_mes, x="MesNombre", y="SALDO",
            color=esp_mes["Anio"].astype(str), barmode="group",
            labels={"SALDO": "Total ($)", "MesNombre": "Mes", "color": "Año"},
            category_orders={"MesNombre": list(MESES_ES.values())},
            color_discrete_sequence=COLORES_AÑOS,
        )
        st.plotly_chart(fig_em, use_container_width=True)
        with st.expander("📋 Tabla por Especialidad"):
            td_esp = df_f.pivot_table(index="MesNombre", columns="Anio", values="SALDO",
                                      aggfunc="sum", fill_value=0).reset_index()
            st.dataframe(td_esp.style.format({c: "{:,.0f}" for c in td_esp.columns if c != "MesNombre"}), use_container_width=True)

    with fc2:
        st.markdown("##### 🏢 Comportamiento por Proveedor")
        prov_data = df_f.groupby(["PROVEEDOR", "Anio"])["SALDO"].sum().reset_index()
        fig_pv = px.bar(
            prov_data, y="PROVEEDOR", x="SALDO",
            color=prov_data["Anio"].astype(str), barmode="group", height=600,
            labels={"SALDO": "Total ($)", "color": "Año"},
            color_discrete_sequence=COLORES_AÑOS,
        )
        st.plotly_chart(fig_pv, use_container_width=True)
        with st.expander("📋 Tabla por Proveedor"):
            td_pv = df_f.pivot_table(index="PROVEEDOR", columns="Anio", values="SALDO",
                                     aggfunc="sum", fill_value=0).reset_index()
            st.dataframe(td_pv.style.format({c: "{:,.0f}" for c in td_pv.columns if c != "PROVEEDOR"}), use_container_width=True)

    st.markdown("##### 📋 Resumen por Proveedor y Período")
    td_full = df_f.pivot_table(
        index="PROVEEDOR", columns=["Anio", "Mes"], values="SALDO", aggfunc="sum", fill_value=0
    )
    td_full["Total"] = td_full.sum(axis=1)
    td_full = td_full.sort_values("Total", ascending=False).reset_index()
    st.dataframe(
            td_full.style.format({
            c: "{:,.0f}" for c in td_full.columns
            if pd.api.types.is_numeric_dtype(td_full[c])
        }),
        use_container_width=True
    )  