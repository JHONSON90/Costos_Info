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
datos_cc = [
    ('101       ALMACEN', 'Administrativo', 'Almacen'),
    ('102       AUDITORIA INTER', 'Administrativo', 'Auditoria Interna'),
    ('103       CARTERA', 'Administrativo', 'Cartera'),
    ('104       CONSTRUCCIÓN', 'Administrativo', 'Construccion'),
    ('105       CONTABILIDAD', 'Administrativo', 'Contabilidad'),
    ('106       CONTRATACION', 'Administrativo', 'Contratacion'),
    ('107       COMPRAS', 'Administrativo', 'Compras'),
    ('108       COSTOS', 'Administrativo', 'Costos'),
    ('109       ESTADISTICA', 'Administrativo', 'Estadistica'),
    ('110       FACTURACION', 'Administrativo', 'Facturacion'),
    ('111       GERENCIA GENERA', 'Administrativo', 'Gerencia General'),
    ('112       GERENCIAMIENTO', 'Administrativo', 'Gerenciamiento del SGC'),
    ('113       GESTION AMBIENT', 'Administrativo', 'Gestion Ambiental'),
    ('114       GESTION DOCUMEN', 'Administrativo', 'Gestion Documental'),
    ('115       HISTORIAS CLINI', 'Administrativo', 'Historias Clinicas'),
    ('116       JURIDICA', 'Administrativo', 'Juridica'),
    ('117       PAGADURIA', 'Administrativo', 'Pagaduria'),
    ('118       INVESTIG DESAR', 'Administrativo', 'Investigacion, desarrollo e Innovacion'),
    ('119       RECURSOS HUMANO', 'Administrativo', 'Recursos Humanos'),
    ('120       SSST (INTERNO)', 'Administrativo', 'SSST Interno'),
    ('121       TECNOLOGIA DE I', 'Administrativo', 'Tecnologia de la Informacion'),
    ('122       SUBGERENCIA ADT', 'Administrativo', 'Subgerencia Administrativa'),
    ('123       MANTENIMIENTO', 'Apoyo Asistencial', 'Mantenimiento'),
    ('124       ORIENTACIÓN Y V', 'Apoyo Asistencial', 'Orientacion y Vigilancia'),
    ('125       SERVICIOS GENER', 'Apoyo Asistencial', 'Servicios Generales'),
    ('129       ADMISIONES', 'Apoyo Asistencial', 'Admisiones'),
    ('201       ATENCION AL USU', 'Apoyo Asistencial', 'Atencion al Usuario'),
    ('202       COORDINACION MU', 'Apoyo Asistencial', 'Coordinacion de Municipios'),
    ('207       AUDITORIA MEDIC', 'Apoyo Asistencial', 'Auditoria Medica'),
    ('301       MEDICINA GENERA', 'Consulta Externa', 'Medicina General'),
    ('302       PROMOCION Y PRE', 'Consulta Externa', 'Promocion y Mantenimiento'),
    ('303       CRONICOS', 'Consulta Externa', 'Cronicos'),
    ('307       ODONTOLOGIA', 'Consulta Externa', 'Odontologia'),
    ('308       SALUD OCUPACION', 'Consulta Externa', 'Salud Ocupacional'),
    ('311       CITAS MEDICAS', 'Apoyo Asistencial', 'Citas Medicas'),
    ('312       EPIDEMIOLOGIA', 'Apoyo Asistencial', 'Vigilancia Epidemiologica'),
    ('313       PROGRAMA IAMI -', 'Apoyo Asistencial', 'Programa IAMI'),
    ('314       SALUD MENTAL', 'Consulta Externa', 'Salud Mental'),
    ('315       SEGURIDAD DEL P', 'Apoyo Asistencial', 'Seguridad del Paciente'),
    ('316       SERVICIO FARMAC', 'Apoyo Asistencial', 'Servicio Farmaceutico'),
    ('321       TERAPIA ONCOLOG', 'Apoyo Terapeutico', 'Terapias Oncologicas'),
    ('323       ECIS PyM', 'Consulta Externa', 'ECIS'),
    ('324       HUMANIZACION', 'Apoyo Asistencial', 'Humanizacion'),
    ('401       HOSPITALIZACION', 'Hospitalizacion', 'Hospitalizacion'),
    ('402       QUIROFANO', 'Quirofano', 'Quirofano'),
    ('403       UCIA', 'Hospitalizacion', 'Uci Adultos'),
    ('404       UCIN', 'Hospitalizacion', 'Uci Neonatal'),
    ('407       LAVANDERIA', 'Apoyo Asistencial', 'Lavanderia'),
    ('408       URGENCIAS', 'Urgencias', 'Urgencias'),
    ('AMBULANCIA', 'Apoyo Asistencial', 'Ambulancia'),
    ('CAMILLERO', 'Apoyo Asistencial', 'Camilleros'),
    ('501       LABORATORIO', 'Apoyo Diagnostico', 'Laboratorio Clinico'),
    ('502       IMAGENOLOGIA', 'Apoyo Diagnostico', 'Imagenologia'),
    ('305       MEDICINA ESPECI', 'Consulta Externa', 'Medicina Especializada'),
    ('101 ALMACEN', 'Administrativo', 'Almacen'),
    ('102 AUDITORIA INTER', 'Administrativo', 'Auditoria Interna'),
    ('103 CARTERA', 'Administrativo', 'Cartera'),
    ('104 CONSTRUCCIÓN', 'Administrativo', 'Construccion'),
    ('105 CONTABILIDAD', 'Administrativo', 'Contabilidad'),
    ('106 CONTRATACION', 'Administrativo', 'Contratacion'),
    ('107 COMPRAS', 'Administrativo', 'Compras'),
    ('108 COSTOS', 'Administrativo', 'Costos'),
    ('109 ESTADISTICA', 'Administrativo', 'Estadistica'),
    ('110 FACTURACION', 'Administrativo', 'Facturacion'),
    ('111 GERENCIA GENERA', 'Administrativo', 'Gerencia General'),
    ('112 GERENCIAMIENTO', 'Administrativo', 'Gerenciamiento del SGC'),
    ('113 GESTION AMBIENT', 'Administrativo', 'Gestion Ambiental'),
    ('114 GESTION DOCUMEN', 'Administrativo', 'Gestion Documental'),
    ('115 HISTORIAS CLINI', 'Administrativo', 'Historias Clinicas'),
    ('116 JURIDICA', 'Administrativo', 'Juridica'),
    ('117 PAGADURIA', 'Administrativo', 'Pagaduria'),
    ('118 INVESTIG DESAR', 'Administrativo', 'Investigacion, desarrollo e Innovacion'),
    ('119 RECURSOS HUMANO', 'Administrativo', 'Recursos Humanos'),
    ('120 SSST (INTERNO)', 'Administrativo', 'SSST Interno'),
    ('121 TECNOLOGIA DE I', 'Administrativo', 'Tecnologia de la Informacion'),
    ('122 SUBGERENCIA ADT', 'Administrativo', 'Subgerencia Administrativa'),
    ('123 MANTENIMIENTO', 'Apoyo Asistencial', 'Mantenimiento'),
    ('124 ORIENTACIÓN Y V', 'Apoyo Asistencial', 'Orientacion y Vigilancia'),
    ('125 SERVICIOS GENER', 'Apoyo Asistencial', 'Servicios Generales'),
    ('126 SUBGERENCIA DE', 'Apoyo Asistencial', 'Subgencia de Salud'),
    ('129 ADMISIONES', 'Apoyo Asistencial', 'Admisiones'),
    ('201 ATENCION AL USU', 'Apoyo Asistencial', 'Atencion al Usuario'),
    ('202 COORDINACION MU', 'Apoyo Asistencial', 'Coordinacion de Municipios'),
    ('207 AUDITORIA MEDIC', 'Apoyo Asistencial', 'Auditoria Medica'),
    ('301 MEDICINA GENERA', 'Consulta Externa', 'Medicina General'),
    ('302 PROMOCION Y PRE', 'Consulta Externa', 'Promocion y Mantenimiento'),
    ('303 CRONICOS', 'Consulta Externa', 'Cronicos'),
    ('307 ODONTOLOGIA', 'Consulta Externa', 'Odontologia'),
    ('308 SALUD OCUPACION', 'Consulta Externa', 'Salud Ocupacional'),
    ('311 CITAS MEDICAS', 'Apoyo Asistencial', 'Citas Medicas'),
    ('312 EPIDEMIOLOGIA', 'Apoyo Asistencial', 'Vigilancia Epidemiologica'),
    ('314 SALUD MENTAL', 'Consulta Externa', 'Salud Mental'),
    ('315 SEGURIDAD DEL P', 'Apoyo Asistencial', 'Seguridad del Paciente'),
    ('316 SERVICIO FARMAC', 'Apoyo Asistencial', 'Servicio Farmaceutico'),
    ('321 TERAPIA ONCOLOG', 'Apoyo Terapeutico', 'Terapias Oncologicas'),
    ('323 ECIS PyM', 'Consulta Externa', 'ECIS'),
    ('401 HOSPITALIZACION', 'Hospitalizacion', 'Hospitalizacion'),
    ('402 QUIROFANO', 'Quirofano', 'Quirofano'),
    ('403 UCIA', 'Hospitalizacion', 'Uci Adultos'),
    ('404 UCIN', 'Hospitalizacion', 'Uci Neonatal'),
    ('407 LAVANDERIA', 'Apoyo Asistencial', 'Lavanderia'),
    ('408 URGENCIAS', 'Urgencias', 'Urgencias'),
    ('501 LABORATORIO', 'Apoyo Diagnostico', 'Laboratorio Clinico'),
    ('502 IMAGENOLOGIA', 'Apoyo Diagnostico', 'Imagenologia'),
    ('305 MEDICINA ESPECI', 'Consulta Externa', 'Medicina Especializada'),
    ('1201 MAGISTERIO PASTO', 'Sede', 'Pasto'),
    ('1202 MAGISTERIO TUMACO', 'Sede', 'Tumaco'),
    ('1203 MAGISTERIO IPIALES', 'Sede', 'Ipiales'),
    ('1204 MAGISTERIO TUQUERRES', 'Sede', 'Tuquerres'),
    ('1205 MAGISTERIO LA UNION', 'Sede', 'La Union'),
    ('1210 MAGISTERIO BARBACOAS', 'Sede', 'Barbacoas'),
    ('1219 MAGISTERIO CUMBAL', 'Sede', 'Cumbal'),
    ('1221 MAGISTERIO EL CHARCO', 'Sede', 'El Charco'),
    ('1225 MAGISTERIO EL TAMBO', 'Sede', 'El Tambo'),
    ('1233 MAGISTERIO LA CRUZ', 'Sede', 'La Cruz'),
    ('1244 MAGISTERIO OLAYA', 'Sede', 'Olaya Herrera'),
    ('1251 MAGISTERIO RICAURTE', 'Sede', 'Ricaurte'),
    ('1253 MAGISTERIO SAMANIEGO', 'Sede', 'Samaniego'),
    ('1256 MAGISTERIO SAN PABLO', 'Sede', 'San Pablo'),
    ('1258 MAGISTERIO SANDONA', 'Sede', 'Sandona'),
    ('1262 MAGISTERIO TAMINANGO', 'Sede', 'Taminango'),
    ('1263 MAGISTERIO TANGUA', 'Sede', 'Tangua'),
    ('1202 MAGISTERIO TUMACO        ', 'Sede', 'Tumaco'),
    ('1203 MAGISTERIO IPIALES       ', 'Sede', 'Ipiales'),
    ('1204 MAGISTERIO TUQUERRES     ', 'Sede', 'Tuquerres'),
    ('1205 MAGISTERIO LA UNION      ', 'Sede', 'La Union'),
    ('1206 MAGISTERIO ALBAN         ', 'Sede', 'San Jose de Alban'),
    ('1210 MAGISTERIO BARBACOAS     ', 'Sede', 'Barbacoas'),
    ('1211 MAGISTERIO BELEN         ', 'Sede', 'Belen'),
    ('1214 MAGISTERIO GENOVA        ', 'Sede', 'Colon Genova'),
    ('1219 MAGISTERIO CUMBAL        ', 'Sede', 'Cumbal'),
    ('1221 MAGISTERIO EL CHARCO     ', 'Sede', 'El Charco'),
    ('1224 MAGISTERIO EL TABLON     ', 'Sede', 'El Tablon'),
    ('1225 MAGISTERIO EL TAMBO      ', 'Sede', 'El Tambo'),
    ('1228 MAGISTERIO GUACHUCAL     ', 'Sede', 'Guachucal'),
    ('1229 MAGISTERIO GUAITARILLA   ', 'Sede', 'Guaitarilla'),
    ('1233 MAGISTERIO LA CRUZ       ', 'Sede', 'La Cruz'),
    ('1236 MAGISTERIO LA TOLA       ', 'Sede', 'La Tola'),
    ('1244 MAGISTERIO OLAYA         ', 'Sede', 'Olaya Herrera'),
    ('1251 MAGISTERIO RICAURTE      ', 'Sede', 'Ricaurte'),
    ('1253 MAGISTERIO SAMANIEGO     ', 'Sede', 'Samaniego'),
    ('1254 MAGISTERIO SAN BERNARDO  ', 'Sede', 'San Bernardo'),
    ('1256 MAGISTERIO SAN PABLO     ', 'Sede', 'San Pablo'),
    ('1258 MAGISTERIO SANDONA       ', 'Sede', 'Sandona'),
    ('1262 MAGISTERIO TAMINANGO     ', 'Sede', 'Taminango'),
    ('1265 MAGISTERIO CALI          ', 'Sede', 'Cali'),
    ('101 ALMACEN', 'Administrativo', 'Almacen'),
    ('106 CONTRATACION', 'Administrativo', 'Contratacion'),
    ('111 GERENCIA GENERA', 'Administrativo', 'Gerencia General'),
    ('115 HISTORIAS CLINI', 'Administrativo', 'Historias Clinicas'),
    ('120 SSST (INTERNO)', 'Administrativo', 'SSST Interno'),
    ('124 ORIENTACIÓN Y V', 'Administrativo', 'Orientacion y Vigilancia'),
    ('201 ATENCION AL USU', 'Administrativo', 'Atencion al Usuario'),
    ('203 CUENTAS MEDICAS', 'Administrativo', 'Cuentas Medicas'),
    ('205       REFERENCIA Y CO', 'Administrativo', 'Referencia y Contrarreferencia'),
    ('206       REGISTRO Y CONT', 'Administrativo', 'Registro y Control'),
    ('302 PROMOCION Y PRE', 'Consulta Externa', 'Promocion y Mantenimiento'),
    ('312 EPIDEMIOLOGIA', 'Consulta Externa', 'Vigilancia Epidemiologica'),
    ('313 PROGRAMA IAMI -', 'Consulta Externa', 'Programa IAMI'),
    ('321 TERAPIA ONCOLOG', 'Apoyo Terapeutico', 'Terapias Oncologicas'),
    ('322       TERAPIA RESPIRA', 'Apoyo Terapeutico', 'Terapia Fisica'),
    ('404 UCIN', 'Hospitalizacion', 'Uci Neonatal'),
    ('409       ATENCION DOMICI', 'Hospitalizacion', 'Hospitalizacion Domiciliaria'),
    ('305 MEDICINA ESPECI', 'Consulta Externa', 'Medicina Especializada'),
    ('302 PROMOCION Y PRE', 'Consulta Externa', 'Promocion y Mantenimiento'),
    ('409       ATENCION DOMICI', 'Hospitalizacion', 'Hospitalizacion Domiciliaria'),
    ('310       AUDIOLOGIA     ', 'Apoyo Terapeutico', 'Audiologia'),
    ('AMBULANCIA', 'Ambulancia', 'Ambulancia'),
    ('201 ATENCION AL USU', 'Administrativo', 'Atencion al Usuario'),
]
nuevos_cc = (
    pd.DataFrame(datos_cc, columns=["C. DE COSTOS", "CLASIFICACION", "C_correccion"])
    .drop_duplicates(subset=["C. DE COSTOS"], keep="last")
)

# ── Procesamiento del dataframe ───────────────────────────────────────────────
df = df_raw.merge(nuevos_cc, on="C. DE COSTOS", how="left", validate="many_to_one")
df["FECHA"]  = pd.to_datetime(df["FECHA"], format="%d/%m/%Y")
df["mes"]    = df["FECHA"].dt.month_name()
df["Mes"]    = df["FECHA"].dt.month
df["Año"]    = df["FECHA"].dt.year

años_disponibles  = sorted(df["Año"].unique())
meses_disponibles = sorted(df["Mes"].unique())
cc_disponibles    = sorted(df["C_correccion"].dropna().unique())

MESES_ES = {
    1:"Enero", 2:"Febrero", 3:"Marzo", 4:"Abril", 5:"Mayo", 6:"Junio",
    7:"Julio", 8:"Agosto", 9:"Septiembre", 10:"Octubre", 11:"Noviembre", 12:"Diciembre",
}
df["MesNombre"] = pd.Categorical(
    df["Mes"].map(MESES_ES),
    categories=list(MESES_ES.values()),
    ordered=True,
)

# ── Título y filtros globales ─────────────────────────────────────────────────
st.title("📋 Nómina")

with st.container(border=True):
    st.subheader("🔎 Filtros globales")
    fc1, fc2, fc3 = st.columns(3)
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
    with fc3:
        sel_cc = st.multiselect(
            "Filtrar por Centro de Costo", cc_disponibles,
            key="nom_cc"
        )

df_f = df.copy()
if sel_años:
    df_f = df_f[df_f["Año"].isin(sel_años)]
if sel_meses:
    df_f = df_f[df_f["Mes"].isin(sel_meses)]
if sel_cc:
    df_f = df_f[df_f["C_correccion"].isin(sel_cc)]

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

INCREMENTO_SMLMV = {
    2022: 10.07,
    2023: 16.00,
    2024: 12.07,
    2025: 9.50,
    2026: 23.00,
}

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

    inc_sm      = INCREMENTO_SMLMV.get(int(año))
    valor_smlmv = f"{inc_sm:.2f}%" if inc_sm is not None else "N/D"
    delta_smlmv = None
    prom_prev   = mp.get("promedio_t", 0)
    if (
        inc_sm is not None
        and a_prev is not None
        and int(a_prev) == int(año) - 1
        and prom_prev
        and pd.notna(prom_prev)
        and pd.notna(m["promedio_t"])
    ):
        var_prom_t  = ((m["promedio_t"] - prom_prev) / abs(prom_prev)) * 100
        brecha_pp   = var_prom_t - inc_sm
        if abs(brecha_pp) < 0.005:
            brecha_pp = 0.0
        delta_smlmv = f"{brecha_pp:+.2f} pp vs SMLMV"

    st.markdown(f"##### 📅 Año **{año}**")
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric(f"Total Nómina {año}",      total_val,  total_d  if a_prev else None, border=True)
    c2.metric(f"Prom/Trabajador {año}",   prom_t_val, prom_t_d if a_prev else None, border=True)
    c3.metric(f"Prom Mensual {año}",      prom_m_val, prom_m_d if a_prev else None, border=True)
    c4.metric(f"Trabajadores/Mes {año}",  f"{m['trabajadores']:,.0f}", trab_d if a_prev else None, border=True)
    c5.metric(f"Inc. Salario Mín. {año}", valor_smlmv, delta=delta_smlmv, delta_color="normal", border=True)

# ── Evolución mensual comparativa ─────────────────────────────────────────────
st.subheader("📈 Comportamiento de Nómina mensual por Año")

evol = df_f.groupby(["Año", "Mes", "MesNombre"], observed=True).agg(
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
        evol, x="Mes", y="Empleados", color=evol["Año"].astype(str),
        barmode="group",
        labels={"Empleados": "N° Empleados", "Mes": "Mes", "color": "Año"},
        title="Empleados por Mes y Año",
        color_discrete_sequence=px.colors.qualitative.Bold,
    )
    fig2.update_xaxes(tickvals=list(MESES_ES.keys()), ticktext=list(MESES_ES.values()))
    st.plotly_chart(fig2, use_container_width=True)

# Tabla resumen mensual
with st.expander("📋 Tabla resumen mensual"):
    td_resumen = df_f.pivot_table(
        index="MesNombre", columns="Año", values="GRAN TOTAL", aggfunc=["sum", "count"], observed=True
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

        td_det = sub.pivot_table(index="C_correccion", columns=["Año", "MesNombre"], values="GRAN TOTAL", aggfunc="sum", observed=True)
        td_det["Total"] = td_det.sum(axis=1)
        st.dataframe(td_det.style.format("{:,.0f}"), use_container_width=True)

# ── Análisis por Centro de Costo ───────────────────────────────────────────────
st.subheader("🏢 Análisis por Centro de Costo")

grafica_x_cc = df_f.groupby(["C_correccion", "Año", "Mes"]).agg(
    Empleados=("GRAN TOTAL", "count"),
    Total=("GRAN TOTAL", "sum"),
).reset_index()
grafica_x_cc["Tamano"] = grafica_x_cc["Total"].abs()

fig_cc = px.scatter(
    grafica_x_cc,
    x="Empleados", y="Total", size="Tamano",
    color="Año", hover_name="C_correccion",
    hover_data={"Tamano": False},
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
        index="CORRECCION", columns=["Año", "MesNombre"], values="GRAN TOTAL", aggfunc="sum", observed=True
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

df_mov      = df[df["C_correccion"].isin(sel_cc)] if sel_cc else df
df_actual   = df_mov[(df_mov["Año"] == sel_año_mov) & (df_mov["Mes"] == sel_mes_mov)]
df_anterior = df_mov[(df_mov["Año"] == año_ant)      & (df_mov["Mes"] == mes_ant_num)]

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
    comp = df_f.groupby(["Año", "MesNombre", "Mes"], observed=True)["GRAN TOTAL"].agg(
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
            aggfunc="sum", fill_value=0, observed=True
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

    # ── Comparativo interanual por Centro de Costo ────────────────────────────
    st.subheader("🏢 Comparativo Interanual por Centro de Costo")

    total_cc_unicos = df_f["C_correccion"].dropna().nunique()
    opciones_top = [f"Top {k}" for k in range(15, total_cc_unicos, 15)]
    opciones_top.append("Todos (100%)")

    meses_cc_disp = sorted(df_f["Mes"].unique())

    ctrl_c1, ctrl_c2 = st.columns(2)
    with ctrl_c1:
        sel_meses_cc = st.multiselect(
            "Mes(es) a comparar (vacío = todos los meses)",
            meses_cc_disp,
            default=[meses_cc_disp[-1]] if meses_cc_disp else [],
            format_func=lambda x: MESES_ES[x],
            key="cc_comp_meses",
        )
    with ctrl_c2:
        sel_top_cc = st.selectbox(
            "Cantidad de Centros de Costo en gráficos",
            opciones_top,
            index=0,
            key="cc_comp_top",
        )

    df_cc_comp = (df_f[df_f["Mes"].isin(sel_meses_cc)] if sel_meses_cc else df_f).copy()

    # Normalizar CEDULA preservando nulos reales (limpia espacios y sufijo .0 de floats)
    ced_norm = (
        df_cc_comp["CEDULA"]
        .astype(str)
        .str.strip()
        .str.replace(r"\.0+$", "", regex=True)
    )
    df_cc_comp["CEDULA"] = ced_norm.where(
        df_cc_comp["CEDULA"].notna()
        & ~ced_norm.str.lower().isin(["", "nan", "none", "<na>"]),
        np.nan,
    )

    # Cobertura real de meses por año para transparentar períodos asimétricos
    meses_por_año = (
        df_cc_comp.groupby("Año", observed=True)["Mes"]
        .nunique()
        .sort_index()
        .to_dict()
    )
    if meses_por_año:
        resumen_meses = " | ".join(
            f"{año} ({n} {'mes' if n == 1 else 'meses'})"
            for año, n in meses_por_año.items()
        )
        st.caption(f"Meses comparados: {resumen_meses}")

    # Paso 1: Dotación única y valor mensual por CC (evita duplicados intra-mes por CEDULA)
    cc_mensual = (
        df_cc_comp.groupby(["C_correccion", "Año", "Mes"], observed=True)
        .agg(
            Valor_mes=("GRAN TOTAL", "sum"),
            Trab_mes=("CEDULA", "nunique"),
        )
        .reset_index()
    )

    # Paso 2: Consolidación anual por CC (Opción A: promedio sobre meses activos del CC)
    cc_agg = (
        cc_mensual.groupby(["C_correccion", "Año"], observed=True)
        .agg(
            Valor=("Valor_mes", "sum"),
            Trabajadores=("Trab_mes", "mean"),
            Personas_Mes=("Trab_mes", "sum"),
            Meses_Activos=("Mes", "nunique"),
        )
        .reset_index()
    )
    cc_agg["Trabajadores"] = np.ceil(cc_agg["Trabajadores"]).astype(int)
    cc_agg["Costo_Trab_Mes"] = np.where(
        cc_agg["Personas_Mes"] > 0,
        cc_agg["Valor"] / cc_agg["Personas_Mes"],
        0.0,
    )
    cc_agg["Año_str"] = cc_agg["Año"].astype(str)

    if cc_agg.empty:
        st.info("No hay datos por Centro de Costo para los meses seleccionados.")
    else:
        años_ord_comp = sorted(cc_agg["Año"].unique())
        años_str_ord = [str(a) for a in años_ord_comp]
        paleta_bold = px.colors.qualitative.Bold
        color_map_años = {
            str(a): paleta_bold[i % len(paleta_bold)]
            for i, a in enumerate(años_ord_comp)
        }

        top_n = None if sel_top_cc == "Todos (100%)" else int(sel_top_cc.replace("Top ", ""))

        def _preparar_orden_y_tabla(df_agg, col_metrica, label_var, decimales=0):
            pivot = df_agg.pivot_table(
                index="C_correccion", columns="Año", values=col_metrica,
                aggfunc="sum", fill_value=0, observed=True,
            )
            años_ord = sorted(pivot.columns)
            if años_ord:
                pivot = pivot.sort_values(by=años_ord[-1], ascending=False)
            orden_cc = list(pivot.index)
            fmt_base = f"{{:,.{decimales}f}}"
            fmt_sign = f"{{:+,.{decimales}f}}"
            fmt = {col: fmt_base for col in pivot.columns}
            for j in range(1, len(años_ord)):
                a_prev_c = años_ord[j - 1]
                a_curr_c = años_ord[j]
                col_diff = f"{label_var} {a_prev_c}→{a_curr_c}"
                col_pct = f"Var% {a_prev_c}→{a_curr_c}"
                pivot[col_diff] = pivot[a_curr_c] - pivot[a_prev_c]
                pivot[col_pct] = (
                    (pivot[a_curr_c] - pivot[a_prev_c])
                    / pivot[a_prev_c].replace(0, np.nan)
                    * 100
                ).round(1)
                fmt[col_diff] = fmt_sign
                fmt[col_pct] = "{:+.1f}%"
            return pivot, orden_cc, fmt

        es_un_mes = len(sel_meses_cc) == 1
        dec_trab = 0
        label_trab = "N° Trabajadores" if es_un_mes else "Prom. Trabajadores / Mes"
        fmt_x_trab = ":,.0f"

        pivot_val, orden_val, fmt_val = _preparar_orden_y_tabla(
            cc_agg, "Valor", "Var ($)", decimales=0
        )
        pivot_trab, orden_trab, fmt_trab = _preparar_orden_y_tabla(
            cc_agg, "Trabajadores", "Var", decimales=dec_trab
        )

        # Agregar Costo Prom./Trab-Mes por año a la tabla de Trabajadores sin alterar su ordenamiento
        pivot_costo_trab = cc_agg.pivot_table(
            index="C_correccion", columns="Año", values="Costo_Trab_Mes",
            aggfunc="mean", fill_value=np.nan, observed=True,
        )
        for año in años_ord_comp:
            col_costo = f"Costo/Trab {año}"
            if año in pivot_costo_trab.columns:
                pivot_trab[col_costo] = pivot_costo_trab[año].reindex(
                    pivot_trab.index, fill_value=np.nan
                )
            else:
                pivot_trab[col_costo] = np.nan
            fmt_trab[col_costo] = "${:,.0f}"

        cc_val_plot = cc_agg[cc_agg["C_correccion"].isin(orden_val[:top_n] if top_n else orden_val)].copy()
        cc_trab_plot = cc_agg[cc_agg["C_correccion"].isin(orden_trab[:top_n] if top_n else orden_trab)].copy()
        cc_val_plot["Año_str"] = cc_val_plot["Año"].astype(str)
        cc_trab_plot["Año_str"] = cc_trab_plot["Año"].astype(str)

        etiqueta_periodo = ", ".join(MESES_ES[m] for m in sorted(sel_meses_cc)) if sel_meses_cc else "Todos los meses"

        col_val, col_trab = st.columns(2)
        with col_val:
            st.markdown(f"##### 💰 Valor por Centro de Costo ({etiqueta_periodo})")
            orden_y_val = orden_val[:top_n] if top_n else orden_val
            fig_cc_val = px.bar(
                cc_val_plot,
                x="Valor", y="C_correccion", color="Año_str",
                barmode="group", orientation="h",
                category_orders={"C_correccion": orden_y_val, "Año_str": años_str_ord},
                color_discrete_map=color_map_años,
                custom_data=["Meses_Activos", "Costo_Trab_Mes"],
                labels={"Valor": "Total Nómina ($)", "C_correccion": "Centro de Costo", "Año_str": "Año"},
                title=f"Valor Nómina por CC ({sel_top_cc} — {etiqueta_periodo})",
                height=max(450, len(orden_y_val) * 28),
            )
            fig_cc_val.for_each_trace(
                lambda t: t.update(
                    hovertemplate=(
                        "<b>%{y}</b><br>"
                        f"Año: {t.name}<br>"
                        "Total Nómina: $%{x:,.0f}<br>"
                        "Meses con nómina: %{customdata[0]:,.0f}<br>"
                        "Costo Prom./Trab-Mes: $%{customdata[1]:,.0f}"
                        "<extra></extra>"
                    )
                )
            )
            st.plotly_chart(fig_cc_val, use_container_width=True)
            with st.expander(f"📋 Tabla Valor por Centro de Costo ({etiqueta_periodo})"):
                st.dataframe(pivot_val.style.format(fmt_val, na_rep="N/A"), use_container_width=True)

        with col_trab:
            st.markdown(f"##### 👥 {label_trab} por Centro de Costo ({etiqueta_periodo})")
            orden_y_trab = orden_trab[:top_n] if top_n else orden_trab
            fig_cc_trab = px.bar(
                cc_trab_plot,
                x="Trabajadores", y="C_correccion", color="Año_str",
                barmode="group", orientation="h",
                category_orders={"C_correccion": orden_y_trab, "Año_str": años_str_ord},
                color_discrete_map=color_map_años,
                custom_data=["Meses_Activos", "Costo_Trab_Mes"],
                labels={"Trabajadores": label_trab, "C_correccion": "Centro de Costo", "Año_str": "Año"},
                title=f"{label_trab} por CC ({sel_top_cc} — {etiqueta_periodo})",
                height=max(450, len(orden_y_trab) * 28),
            )
            fig_cc_trab.for_each_trace(
                lambda t: t.update(
                    hovertemplate=(
                        "<b>%{y}</b><br>"
                        f"Año: {t.name}<br>"
                        f"{label_trab}: %{{x{fmt_x_trab}}}<br>"
                        "Meses con nómina: %{customdata[0]:,.0f}<br>"
                        "Costo Prom./Trab-Mes: $%{customdata[1]:,.0f}"
                        "<extra></extra>"
                    )
                )
            )
            st.plotly_chart(fig_cc_trab, use_container_width=True)
            with st.expander(f"📋 Tabla {label_trab} por Centro de Costo ({etiqueta_periodo})"):
                st.dataframe(pivot_trab.style.format(fmt_trab, na_rep="N/A"), use_container_width=True)
