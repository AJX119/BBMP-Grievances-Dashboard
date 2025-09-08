import streamlit as st
import pandas as pd
import geopandas as gpd
import folium
import glob 
import os
import plotly.express as px
from streamlit_folium import st_folium

import xml.etree.ElementTree as ET
import pandas as pd

# Load Data
@st.cache_data
def load_grievances():
    file_paths = glob.glob("data/*-grievances.csv")

    dfs = []
    for path in file_paths:
        year = os.path.basename(path).split("-")[0]  # extract year from filename
        df = pd.read_csv(path)
        df["Year"] = int(year)
        dfs.append(df)
    
    grievances = pd.concat(dfs, ignore_index=True)
    return grievances

wards = gpd.read_file("data/bbmp_final_new_wards.kml", driver="KML")

try:
    tree = ET.parse("data/bbmp_final_new_wards.kml")
    root = tree.getroot()
    ns = {"kml": "http://www.opengis.net/kml/2.2"}

    records = []
    for placemark in root.findall(".//kml:Placemark", ns):
        attrs = {}
        for data in placemark.findall(".//kml:SimpleData", ns):
            attrs[data.attrib["name"]] = data.text
        records.append(attrs)

    attr_df = pd.DataFrame(records)

    if len(attr_df) == len(wards):
        wards = wards.join(attr_df)
    else:
        print("⚠️ Warning: mismatch between geometry and attributes count")

    print("✅ Ward attributes loaded:", wards.columns)

except Exception as e:
    print("⚠️ Could not parse KML attributes:", e)


# =====================
# Main App
# =====================
def main():
    st.set_page_config(page_title="BBMP Grievances Dashboard (2020–2025)", layout="wide")
    st.title("📊 BBMP Grievances Dashboard (2020–2025)")

    # Load data 
    grievances = load_grievances()

    # Sidebar navigation
    view = st.sidebar.radio("Choose a View:", ["Complaint Summary", "Ward Map"])

    # Sidebar year filter
    years = sorted(grievances["Year"].unique())
    selected_year = st.selectbox("Select Year:", ["All"] + years)

    if selected_year != "All":
        grievances = grievances[grievances["Year"] == selected_year]

    # Naming errors
    name_corrections = {
        "Vishwanathnagenahlli": "Vishwanath Nagenahalli",
        "Vasanth Nagar": "Vasanthnagar",
        "Bilekahalli": "Bilekhalli",
        "Garudacharpalya": "Garudachar Palya",
        "Agrahara Dasarahalli": "Dr. Raj Kumar Agrahara Dasarahalli",
        "K.R.Puram": "K R Puram",
        "Shiva Nagar": "Shivanagara",
        "Malleshwaram": "Malleswaram",
        "Bagalagunte": "Bagalakunte",
        "Hebbal": "Hebbala",
        "J.P.Nagar": "J P Nagar",
        "Madiwala": "Madivala",
        "C.V.Raman Nagar": "C V Raman Nagar",
        "Vidyapeetha": "Vidyapeeta Ward",
        "Chamrajpet": "Chamrajapet",
        "Binnipet": "Binnipete",
        "Yeshwanthpur": "Yeshwanthpura",
        "Vijay Nagar": "Vijayanagar",
        "Ramaswamy Palya": "Ramaswamypalya",
        "Vrushabhavati Nagar": "Vrisabhavathi Nagar",
        "Jayachamarajendra Nagar":"Jayachamarajendra  Nagar",
        "Govindraja Nagara": "Govindaraja Nagar",
        "Sudduguntepalya": "Suddagunte Palya",
        "Chikpete": "Chickpete",
        "Moodalapalya": "Mudalapalya",
        "Neelasandra": "Nilasandra",
        "Aramane Nagar": "Aramane Nagara",
        "Doddabommasandra": "Dodda Bommasandra",
        "Sagayapuram": "Sagayarapuram",
        "Sri Nagar": "Srinagar",
        "Maruthi Mandira Ward": "Maruthi Mandir Ward",
        "Jakkur": "Jakkuru",
        "Gayathri Nagar": "Gayithri Nagar",
        "Bellandur": "Bellanduru",
        "Doddanekkundi": "Dodda Nekkundi",
        "Vishwanathnagenahalli": "Vishwanath Nagenahalli",
        "J.P.Park": "Jp Park",
        "Anjanapur": "Anjanapura",
        "Chikkalasandra": "Chikkalsandra",
        "T-Dasarahalli": "T Dasarahalli",
        "Kavalbyrasandra": "Kaval Bairasandra",
        "Lingarajapuram": "Lingarajapura",
        "Sanjay Nagar": "Sanjaya Nagar",
        "Kottigepalya": "Kottegepalya",
        "Dattathreya Temple": "Dattatreya Temple",
        "Cottonpet": "Cottonpete",
        "Visvesvarapuram": "Vishveshwara Puram",
        "K.R.Market": "K R Market",
        "Devarajeevanahalli": "Devara Jeevanahalli",
        "Dharmarayaswamy Temple Ward": "Dharmaraya Swamy Temple",
        "Shankaramata": "Shankar Matt",
        "Marathalli": "Marathahalli",
        "Rajagopala Nagar": "Rajagopal Nagar",
        "Sri Rammandira": "Sriramamandir",
        "Mathikere": "Mattikere",
        "A.Narayanapura": "A. Narayanapura",
        "Kacharakanahalli": "Kacharkanahalli",
        "Yelachenahalli": "Yelchenahalli",
        "Banaswadi": "Banasavadi",
        "Jnanabharathi Ward": "Jnana Bharathi Ward",
        "Pulikeshi Nagar": "Pulikeshinagar",
        "Ganeshmandira Ward": "Ganesh Mandir Ward",
        "S.K.Garden": "S K Garden",
        "Shakthiganapathi Nagar": "Shakthi Ganapathi Nagar",
        "Lakshmidevi Nagar": "Laxmidevi Nagar",
        "Yadiyuru": "Yediyur",
        "Newthippasandra": "New Tippasandara",
        "Radhakrishna Temple": "Radhakrishna Temple Ward",
        "Vignana Nagar": "Vijnana Nagar",
        "Vijanapura": "Vijinapura",
        "Vasanthapura": "Vasanthpura",
        "Chowdeshwari Ward": "Chowdeswari Ward",
        "Dodda Bidarkallu": "Dodda Bidarakallu",
        "Nayandanahalli": "Nayandahalli",
        "Varthur": "Varthuru",
        "Gandhi Nagar": "Gandhinagar",
        "Gali Anjaneya Swamy Temple Ward" :"Gali Anjaneya Temple Ward",
        "Rajamahal": "Rajamahal Guttahalli",
        "Someshwara": "Someswara Temple Ward",
        "Hoodi": "Hudi",
        "Dr.Rajkumar Ward": "Dr. Raj Kumar Agrahara Dasarahalli",
        "Jayangar": "Jayanagar East",

# new changes from delimitation 2023 and more changes
        "Marappana Palya": "Rajiv Nagar",
        # "Dr. Puneet Rajkumar": "Nalvadi Krishna Raja Wadiyar",    Check if Nalvadi Krishna Raja Wadiyar has any grievances
        "Nandini Layout": "Dr. Puneet Rajkumar",
        "Prakash Nagar": "Sriramamandir",
        "Shanthala Nagar": "Ashok Nagar",
        "Hanumantha Nagar": "Gavi Gangadhareshwara",
        "Basavanagudi": "Dodda Ganapati",
        "Giri Nagar" : "Swamy Vivekananda",
        "Yelahanka old Satellite Town": "Yelahanka Satellite Town",
        "Subedarapalya" : "Malleswaram",
        "Arakere": "Bommanahalli",
        "Gangenahalli": "Ganga Nagar",
        "H.M.T": "Rajarajeshwari Nagar",
        "Siddapura" : "B Venkata Reddy Nagar",
        "Bapuji Nagar": "Vijayanagar",

        # Unmappable wards due to boundary split, i.e, After delimitation these places were split into 2 or more boundaries, hence they cannot be mapped to a single locality/ward.
        "Jagajeevanram Nagar": "Non-Mappable Localities",
        "Jayamahal" : "Non-Mappable Localities",
        "Karisandra" : "Non-Mappable Localities",
        "Pattabhiram Nagar": "Non-Mappable Localities",
        "Hagadooru": "Non-Mappable Localities",
        "Sarvagna Nagar": "Non-Mappable Localities",
        "Shettyhalli": "Non-Mappable Localities",
        "Singasandra": "Non-Mappable Localities", 
        "Sudam Nagar": "Non-Mappable Localities",
        "Non Ward": "Non-Mappable Localities",
    }

    # Apply corrections
    grievances["Ward Name"] = grievances["Ward Name"].replace(name_corrections)

    # Normalize case/whitespace
    grievances["Ward Name"] = grievances["Ward Name"].str.strip().str.title()
    wards["name_en"] = wards["name_en"].str.strip().str.title()


    if view == "Complaint Summary":
        st.header("📌 Complaint Summary")

        total_complaints = grievances.shape[0]
        closed = grievances[grievances["Grievance Status"] == "Closed"].shape[0]
        open_ = grievances[grievances["Grievance Status"] != "Closed"].shape[0]

        col1, col2, col3 = st.columns(3)
        col1.metric("Total Complaints", total_complaints)
        col2.metric("Closed", closed)
        col3.metric("Pending", open_)
        st.subheader("")  # For spacing 


        df = grievances.copy()

        df["Grievance Date"] = pd.to_datetime(df["Grievance Date"], errors="coerce")

        # drop rows with missing dates (optional, or handle separately)
        df = df[df["Grievance Date"].notna()]

        # Year and month number
        df["Year"] = df["Grievance Date"].dt.year
        df["Month_Num"] = df["Grievance Date"].dt.month  # 1..12

        # month mapping: "01 - January", etc.
        month_map = {
            1: "January", 2: "February", 3: "March", 4: "April", 5: "May", 6: "June", 7: "July", 8: "August", 9: "September", 10: "October", 11: "November", 12: "December",
        }

        df["Month_Label"] = df["Month_Num"].map(month_map)

        df["Months"] = df["Month_Label"] + ", " + df["Year"].astype(str)

        # If user selected a single year, filter to that year
        if selected_year != "All":
            # ensure selected_year is int
            sel_year = int(selected_year)
            df_plot = df[df["Year"] == sel_year]
            title_suffix = f"({sel_year})"
        else:
            df_plot = df.copy()
            title_suffix = "(All Years)"

        # Group and order by Year, Month_Num (so ordering is chronological)
        monthly_counts = (
            df_plot.groupby(["Year", "Month_Num", "Months"])
                .size()
                .reset_index(name="Count")
                .sort_values(["Year", "Month_Num"])
        )

        # Create an ordered list of Months for consistent axis ordering
        ordered_month_year = monthly_counts["Months"].tolist()

        col4, col5 = st.columns(2)

        with col4: 
            st.subheader(f"📈 Complaints Over Time ({selected_year})")
            fig = px.line(
                monthly_counts,
                x="Months",
                y="Count",
                # title=f"Complaints Over Time {title_suffix}",
            )

            fig.update_xaxes(categoryorder="array", categoryarray=ordered_month_year)

            fig.update_traces(mode="lines+markers")
            fig.update_layout(xaxis_tickangle=-45, margin=dict(l=40, r=20, t=60, b=140), height=420)

            st.plotly_chart(fig, use_container_width=True)

        with col5:
            st.subheader("📊 Complaints by Category")
            category_counts = grievances["Category"].value_counts().reset_index()
            category_counts.columns = ["Category", "Count"]

            fig = px.pie(
                category_counts.head(10),  # top 10 categories for readability
                names="Category",
                values="Count",
                hole=0.4,  # donut chart
                title="Top Complaint Categories"
            )
            st.plotly_chart(fig, use_container_width=True)

        # ---- Row 3: Top Sub-Categories ----
        st.subheader("")
        st.subheader("🏷 Top 10 Sub-Categories")
        if "Sub Category" in grievances.columns:
            subcat_counts = grievances["Sub Category"].value_counts().head(10)
            st.bar_chart(subcat_counts)
        else:
            st.info("No 'Sub Category' column found in data.")

    elif view == "Ward Map":
        st.header(f"🗺 Ward-wise Complaints Map ({selected_year})")

        # Aggregate complaints by ward with open/closed breakdown
        ward_counts = grievances.groupby("Ward Name").agg(
            complaint_count=("Ward Name", "size"),
            closed_count=("Grievance Status", lambda x: (x == "Closed").sum()),
            open_count=("Grievance Status", lambda x: (x != "Closed").sum())
        ).reset_index()


        # Merge with ward shapefile (using name_en)
        merged = wards.merge(ward_counts, left_on="name_en", right_on="Ward Name", how="left")
        merged[["complaint_count", "closed_count", "open_count"]] = merged[["complaint_count", "closed_count", "open_count"]].fillna(0)        

        # Sidebar choice for metric
        metric_choice = st.selectbox(
            "Select metric for map shading:",
            ["Total Complaints", "Open Complaints", "Closed Complaints"]
        )

        metric_map = {
            "Total Complaints": "complaint_count",
            "Open Complaints": "open_count",
            "Closed Complaints": "closed_count"
        }
        selected_metric = metric_map[metric_choice]

        # DEBUG: grievances not matching any ward in shapefile  (Remove comment to check debug)
        # grievance_wards = set(grievances["Ward Name"].unique())
        # shapefile_wards = set(wards["name_en"].unique())

        # unmatched_grievances = grievance_wards - shapefile_wards
        # if unmatched_grievances:
        #     st.write("⚠️ Grievances referring to wards not in shapefile:", unmatched_grievances)

        #     # New debug: show complaint counts for unmatched wards
        #     st.subheader("🔍 Complaint Counts for Unmatched Wards")
        #     for ward in sorted(unmatched_grievances):
        #         count = grievances[grievances["Ward Name"] == ward].shape[0]
        #         st.write(f"{ward}: {count} complaints")
        # else:
        #     st.write("✅ All grievance wards matched with shapefile wards")


        # Create Folium map
        m = folium.Map(location=[12.9716, 77.5946], zoom_start=11, tiles="cartodbpositron")
        choropleth = folium.Choropleth(
            geo_data=merged,
            data=merged,
            columns=["name_en", selected_metric],
            key_on="feature.properties.name_en",
            fill_color="YlOrRd",
            fill_opacity=0.7,
            line_opacity=0.2,
            legend_name=f"{metric_choice}"
        )
        choropleth.add_to(m)

        # Add hover tooltip to the choropleth
        folium.GeoJsonTooltip(
            fields=["name_en", "complaint_count", "open_count", "closed_count"],
            aliases=["Ward:", "Total:", "Open:", "Closed:"],
            localize=True
        ).add_to(choropleth.geojson)

        # Display map in Streamlit
        st_folium(m, width=1200, height=600)



if __name__ == "__main__":
    main()
