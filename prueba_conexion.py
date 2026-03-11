
from st_supabase_connection import SupabaseConnection
import streamlit as st
import pandas as pd

conn = st.connection("supabase", type=SupabaseConnection)

data = conn.query("*", table="consumos").execute()
df = pd.DataFrame(data.data)

if not df.empty:
    print("Datos cargados y procesados exitosamente!")
else:
    print("No se pudieron cargar los datos o la tabla está vacía.")

# def load_data():
#     try:
#         response = supabase.table("consumos").select("*").execute()
#         df = pd.DataFrame(response.data)
#         return df
#     except Exception as e:
#         print(f"Error al cargar las variables de entorno: {str(e)}")
#         print(f"Traceback: {traceback.format_exc()}")
#         return pd.DataFrame()

# df = load_data()

# if not df.empty:
#     print("Datos cargados y procesados exitosamente!")

# else:
#     print("No se pudieron cargar los datos o la tabla está vacía.")

# df.columns = df.columns.str.strip()
