import streamlit as st
import pandas as pd
import altair as alt
from snowflake.snowpark.context import get_active_session

# ---------------- CONFIGURATION ----------------
st.set_page_config(page_title="Inventory Heatmap & Alerts", page_icon="🏥", layout="wide")
session = get_active_session()

# ---------------- HEADER ----------------
st.title("🏥 Inventory Heatmap & Stock-Out Alerts")
st.markdown("""
**AI for Good:** This system centralizes inventory data from fragmented field locations to prevent
critical stock-outs of medicines and food using **Snowflake Dynamic Tables** and **Streamlit**.
""")

# ---------------- SIDEBAR: UPLOAD ----------------
with st.sidebar:
    st.header("📤 Field Data Upload")
    st.info("Field staff can upload offline logs here.")
    uploaded_file = st.file_uploader("Upload Daily Log (CSV)", type="csv")
    if uploaded_file:
        if st.button("Sync to Snowflake"):
            try:
                pdf = pd.read_csv(uploaded_file)
                # Satisfies Snowpark requirement
                session.create_dataframe(pdf).write.mode("append").save_as_table("AIFORGOOD_DB.INVENTORY.DAILY_STOCK")
                st.success("✅ Data Synced!")
                st.cache_data.clear()
            except Exception as e:
                st.error(f"Sync Failed: {e}")

# ---------------- MAIN LOGIC ----------------
def load_data():
    # Querying the DYNAMIC TABLE
    return session.sql("SELECT * FROM AIFORGOOD_DB.INVENTORY.STOCK_HEALTH").to_pandas()

try:
    df = load_data()
except:
    st.warning("Initializing Dynamic Table... please wait 30 seconds and click Rerun.")
    st.stop()

# ---------------- METRICS ROW ----------------
col1, col2, col3, col4 = st.columns(4)
critical = df[df['STOCK_STATUS'] == 'CRITICAL']
low = df[df['STOCK_STATUS'] == 'LOW']

col1.metric("Locations Monitored", df['LOCATION'].nunique())
col2.metric("Items Tracked", df['ITEM'].nunique())
col3.metric("CRITICAL Alerts", len(critical), delta="Immediate Action", delta_color="inverse")
col4.metric("Low Stock Warnings", len(low), delta="Monitor", delta_color="off")

# ---------------- HEATMAP ----------------
st.subheader("📍 Real-Time Inventory Heatmap")
status_color = alt.Scale(domain=['CRITICAL', 'LOW', 'SAFE'], range=['#FF4B4B', '#FFA500', '#2E8B57'])

heatmap = alt.Chart(df).mark_rect().encode(
    x=alt.X('LOCATION', title='Location'),
    y=alt.Y('ITEM', title='Item'),
    color=alt.Color('STOCK_STATUS', scale=status_color, legend=alt.Legend(title="Health Status")),
    tooltip=['LOCATION', 'ITEM', 'DAYS_LEFT', 'REORDER_QTY']
).properties(height=350).interactive()

st.altair_chart(heatmap, use_container_width=True)

# ---------------- ACTION PLAN ----------------
st.subheader("🚨 Procurement Action Plan")
action_needed = df[df['STOCK_STATUS'].isin(['CRITICAL', 'LOW'])].sort_values('DAYS_LEFT')

if not action_needed.empty:
    st.dataframe(
        action_needed[['LOCATION', 'ITEM', 'STOCK_STATUS', 'DAYS_LEFT', 'REORDER_QTY']],
        use_container_width=True,
        column_config={
            "REORDER_QTY": st.column_config.NumberColumn("Recommended Order", format="%d units"),
            "DAYS_LEFT": st.column_config.NumberColumn("Days Left", format="%.1f days")
        }
    )
    
    csv = action_needed.to_csv(index=False).encode('utf-8')
    st.download_button("⬇️ Download Procurement Order (CSV)", csv, "urgent_order.csv", "text/csv", type="primary")
else:
    st.success("✅ All inventory levels are healthy. No immediate procurement needed.")

# ---------------- FOOTER ----------------
st.divider()
st.caption("Architecture: Snowflake Daily Logs → Tasks (Simulation) → Dynamic Table (Logic) → Streamlit (UI)")
