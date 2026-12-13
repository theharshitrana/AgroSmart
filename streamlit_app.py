"""Optional Streamlit analytics and irrigation planning interface for AgroSmart."""
import os
import requests
import pandas as pd
import streamlit as st

API = os.getenv("AGROSMART_API_URL", "http://127.0.0.1:5000").rstrip("/")
st.set_page_config(page_title="AgroSmart Analytics", layout="wide")
st.title("AgroSmart | Agriculture analytics")
st.caption("Local decision-support dashboard. Start the Flask backend first.")
def post(path, payload):
    response = requests.post(API + path, json=payload, timeout=30)
    result = response.json()
    if not response.ok:
        raise ValueError(result.get("error", "Request failed"))
    return result
if "history" not in st.session_state:
    st.session_state.history = []
crop, network, analytics = st.tabs(["Crop recommendation", "Irrigation network", "Prediction analytics"])
with crop:
    with st.form("crop"):
        cols=st.columns(3)
        labels={"N":"Nitrogen","P":"Phosphorus","K":"Potassium","temperature":"Temperature (°C)","humidity":"Humidity (%)","ph":"Soil pH","rainfall":"Rainfall (mm)"}
        defaults=[90,42,43,20.8,82,6.5,202]
        limits=[(0,500),(0,500),(0,500),(-20,65),(0,100),(0,14),(0,2000)]
        values={}
        for i,(key,label) in enumerate(labels.items()):
            low,high=limits[i]
            values[key]=cols[i%3].number_input(label,min_value=float(low),max_value=float(high),value=float(defaults[i]))
        submit=st.form_submit_button("Recommend crop")
    if submit:
        try:
            result=post("/api/predict",values)
            st.session_state.history.append({**values,"crop":result["crop"],"confidence":float(result["confidence"])})
            st.success("Recommended crop: "+str(result["crop"]))
            st.metric("Model confidence",f'{result["confidence"]}%')
            st.caption("Confidence is not a measure of overall model accuracy.")
        except (requests.RequestException,ValueError,KeyError) as e:
            st.error(f"Prediction unavailable: {e}")
with network:
    st.write("Enter possible pipe connections and their lengths or costs. Both algorithms minimize the same supplied edge weights.")
    nodes=st.text_input("Field / junction names (comma-separated)","Well,Field A,Field B")
    starting=pd.DataFrame([{"from":"Well","to":"Field A","weight":10.0},{"from":"Well","to":"Field B","weight":18.0},{"from":"Field A","to":"Field B","weight":6.0}])
    edges=st.data_editor(starting,num_rows="dynamic",key="network_edges")
    if st.button("Calculate minimum spanning trees"):
        try:
            result=post("/api/irrigation/network",{"nodes":[n.strip() for n in nodes.split(",") if n.strip()],"edges":edges.to_dict("records")})
            for col,method in zip(st.columns(2),["prim","kruskal"]):
                with col:
                    st.subheader(method.title())
                    st.metric("Total edge weight",result[method]["total_weight"])
                    st.dataframe(result[method]["edges"],hide_index=True)
            st.info(result["note"])
        except (requests.RequestException,ValueError,KeyError) as e:
            st.error(f"Network calculation failed: {e}")
with analytics:
    st.caption("Results from this Streamlit session only; persistent account history remains in the React application.")
    if st.session_state.history:
        frame=pd.DataFrame(st.session_state.history)
        left,right=st.columns(2)
        left.metric("Predictions",len(frame))
        right.metric("Mean confidence",f'{frame["confidence"].mean():.1f}%')
        st.bar_chart(frame["crop"].value_counts())
        st.line_chart(frame["confidence"])
        st.dataframe(frame,hide_index=True)
        st.download_button("Export CSV",frame.to_csv(index=False),"agrosmart_predictions.csv","text/csv")
    else:
        st.info("Run a crop recommendation to populate analytics.")
