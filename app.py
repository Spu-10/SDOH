# app.py — Interactive Anaemia Dashboard (NFHS-5, India)
import streamlit as st
import geopandas as gpd
import pandas as pd
import folium
from streamlit_folium import st_folium

# -------------------------------
# Page setup
# -------------------------------
st.set_page_config(page_title="Anaemia GIS Dashboard", layout="wide")
st.title("🩸 Anaemia Risk Mapping Dashboard (NFHS-5, India)")
st.write("This dashboard visualizes district-level anaemia prevalence (NFHS-5) across India using spatial data.")

# -------------------------------
# Load data
# -------------------------------
@st.cache_data
def load_data():
    # Shapefile (district boundaries)
    gdf = gpd.read_file("india_shapefile/gadm41_IND_2.shp")
    # Merged anaemia GeoJSON (created in previous step)
    df = gpd.read_file("merged_anaemia.geojson")
    return gdf, df

try:
    gdf, df = load_data()
except Exception as e:
    st.error(f"❌ Error loading data: {e}")
    st.stop()

# -------------------------------
# Prepare anaemia column
# -------------------------------
anaemia_col = "81. Children age 6-59 months who are anaemic (<11.0 g/dl)22 (%)"

if anaemia_col not in df.columns:
    st.error(f"❌ Anaemia column not found! Available columns:\n{list(df.columns)[:10]}")
    st.stop()

df[anaemia_col] = pd.to_numeric(df[anaemia_col], errors="coerce")

# -------------------------------
# Create Folium Map
# -------------------------------
m = folium.Map(location=[22.5, 78.9], zoom_start=5, tiles="cartodb positron")

# Choropleth layer
folium.Choropleth(
    geo_data=df,
    data=df,
    columns=["District_clean", anaemia_col],
    key_on="feature.properties.District_clean",
    fill_color="Reds",
    fill_opacity=0.7,
    line_opacity=0.2,
    legend_name="Anaemia (%)"
).add_to(m)

# GeoJson tooltip layer
geojson = folium.GeoJson(
    df,
    name="Anaemia Map",
    tooltip=folium.GeoJsonTooltip(
        fields=["NAME_2", "NAME_1", anaemia_col],
        aliases=["District:", "State:", "Anaemia (%):"],
        localize=True
    )
)
geojson.add_to(m)

folium.LayerControl().add_to(m)

# -------------------------------
# Display Map in Streamlit
# -------------------------------
st.markdown("### 🗺️ Anaemia Prevalence Map")
st_folium(m, width=1200, height=700)

# -------------------------------
# Footer
# -------------------------------
st.markdown("""
---
**Data Sources:**
- NFHS-5 District-Level Indicators (Ministry of Health & Family Welfare, Govt. of India)
- GADM v4.1 District Boundaries (University of California, Davis)

Developed using **Streamlit**, **GeoPandas**, and **Folium**.
""")
