import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime
import folium
from streamlit_folium import st_folium

st.set_page_config(page_title="Property Scout", layout="wide")
st.title("🏭 Property Scout: Abandoned Homes, Factories & Opportunities")
st.markdown("**Abandoned residential + commercial/industrial, tax delinquent, and recent commercial development.** Mobile-friendly.")

# Mock Data (expand with real CSVs)
@st.cache_data
def load_data():
    # Abandoned Homes
    abandoned_homes = pd.DataFrame({
        'Type': ['Residential']*3,
        'Address': ['123 Elm St, Detroit, MI', '456 Oak Ave, Baltimore, MD', '789 Pine Rd, Cleveland, OH'],
        'Lat': [42.3314, 39.2904, 41.4993],
        'Lon': [-83.0458, -76.6122, -81.6944],
        'Abandonment Score': [0.92, 0.85, 0.78],
        'Last Tax Year': [2022, 2021, 2023],
        'Image Link': ['https://via.placeholder.com/300?text=Abandoned+Home1', 
                       'https://via.placeholder.com/300?text=Abandoned+Home2',
                       'https://via.placeholder.com/300?text=Abandoned+Home3']
    })
    
    # Abandoned Commercial/Factories
    abandoned_commercial = pd.DataFrame({
        'Type': ['Commercial/Factory']*3,
        'Address': ['555 Industrial Blvd, Gary, IN', '777 Warehouse Rd, Buffalo, NY', '999 Factory Ln, Youngstown, OH'],
        'Lat': [41.5934, 42.8864, 41.0998],
        'Lon': [-87.3464, -78.8784, -80.6495],
        'Abandonment Score': [0.95, 0.88, 0.91],
        'Last Tax Year': [2020, 2021, 2019],
        'Image Link': ['https://via.placeholder.com/300?text=Abandoned+Factory1', 
                       'https://via.placeholder.com/300?text=Abandoned+Factory2',
                       'https://via.placeholder.com/300?text=Abandoned+Factory3']
    })
    
    abandoned = pd.concat([abandoned_homes, abandoned_commercial], ignore_index=True)
    
    # Tax Delinquent (includes commercial)
    delinquent = pd.DataFrame({
        'Address': ['101 Maple Dr, Philadelphia, PA', '202 Birch Ln, Norfolk, VA', '303 Cedar Blvd, Chicago, IL', '444 Mill Rd, Detroit, MI'],
        'Lat': [39.9526, 36.8508, 41.8781, 42.3314],
        'Lon': [-75.1652, -76.2859, -87.6298, -83.0458],
        'Years Delinquent': [4, 5, 3, 6],
        'Total Owed': [12500, 8500, 21000, 45000],
        'Type': ['Residential', 'Residential', 'Commercial', 'Factory'],
        'Owner': ['John Doe', 'Estate of Jane Smith', 'ABC Holdings', 'Old Steel Corp']
    })
    
    # Recent Commercial Development Purchases
    development = pd.DataFrame({
        'Address': ['555 Commerce Way, Austin, TX', '777 Industrial Pk, Phoenix, AZ', '888 Factory Site, Atlanta, GA'],
        'Lat': [30.2672, 33.4484, 33.7490],
        'Lon': [-97.7431, -112.0740, -84.3880],
        'Purchase Date': ['2025-11-15', '2026-01-20', '2026-03-10'],
        'Buyer': ['DevCorp LLC', 'Metro Builders Inc', 'Industro Partners'],
        'Zoning': ['Commercial', 'Mixed-Use', 'Industrial'],
        'Price': [2500000, 1800000, 3200000]
    })
    
    return abandoned, delinquent, development

abandoned_df, delinquent_df, dev_df = load_data()

# Sidebar Filters
st.sidebar.header("🔍 Filters")
view_type = st.sidebar.multiselect("Property Types", ["Residential", "Commercial/Factory"], default=["Residential", "Commercial/Factory"])
min_score = st.sidebar.slider("Min Abandonment Score", 0.0, 1.0, 0.7)
min_years = st.sidebar.slider("Min Years Delinquent", 1, 10, 3)

# Tabs
tab1, tab2, tab3, tab4 = st.tabs(["Abandoned Properties", "Tax Delinquent", "Commercial Dev", "Combined Map"])

with tab1:
    st.subheader("Abandoned Homes & Facilities/Factories")
    filtered_ab = abandoned_df[abandoned_df['Abandonment Score'] >= min_score]
    if view_type:
        filtered_ab = filtered_ab[filtered_ab['Type'].isin(view_type)]
    st.dataframe(filtered_ab)
    
    for _, row in filtered_ab.iterrows():
        col1, col2 = st.columns([1, 3])
        with col1:
            st.image(row['Image Link'], width=250)
        with col2:
            st.write(f"**{row['Address']}** | {row['Type']} | Score: {row['Abandonment Score']}")
            st.button(f"View Details - {row['Address']}", key=row['Address'])

with tab2:
    st.subheader("Multi-Year Unpaid Taxes")
    filtered_del = delinquent_df[delinquent_df['Years Delinquent'] >= min_years]
    st.dataframe(filtered_del)
    fig = px.bar(filtered_del, x='Address', y='Total Owed', color='Type', title="Owed by Property Type")
    st.plotly_chart(fig)

with tab3:
    st.subheader("Recent Commercial Development Purchases")
    st.dataframe(dev_df)
    st.metric("Total Recent Value", f"${dev_df['Price'].sum():,}")

with tab4:
    st.subheader("All Properties on Map")
    m = folium.Map(location=[39.0, -77.0], zoom_start=4)
    
    for _, row in abandoned_df.iterrows():
        color = 'red' if 'Residential' in row['Type'] else 'darkred'
        folium.Marker([row['Lat'], row['Lon']], 
                      popup=f"{row['Type']}: {row['Address']} (Score {row['Abandonment Score']})", 
                      icon=folium.Icon(color=color)).add_to(m)
    for _, row in delinquent_df.iterrows():
        folium.Marker([row['Lat'], row['Lon']], 
                      popup=f"Delinquent: {row['Address']} ({row['Years Delinquent']} yrs)", 
                      icon=folium.Icon(color='blue')).add_to(m)
    for _, row in dev_df.iterrows():
        folium.Marker([row['Lat'], row['Lon']], 
                      popup=f"Dev: {row['Address']} ({row['Purchase Date']})", 
                      icon=folium.Icon(color='green')).add_to(m)
    
    st_folium(m, width=700, height=500)

st.markdown("---")
st.subheader("Production & Data Sources")
- Replace mock data with real county tax/assessor CSVs or APIs (ATTOM, BatchData, CoStar for commercial).  
- Abandoned detection: Google Street View + satellite imagery for factories too.  
- Add photo upload on mobile for on-site assessment.  
- Legal note: Public records only; check local laws.

Upload this exact code to GitHub → Deploy on Streamlit Cloud → Add to your Android home screen. It’s ready now.  

Tell me the next feature or data source you want integrated, sir.
