import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime

# ======================
# ตั้งค่า
# ======================
st.set_page_config(page_title="ระบบบริหารครุภัณฑ์", layout="wide")

# ======================
# โหลดข้อมูลอัตโนมัติ
# ======================
@st.cache_data
def load_data():
    df = pd.read_csv("durable_articles.csv", low_memory=False)

    df = df.rename(columns={
        "AMOUNT_AFTER_VAT": "ราคา",
        "DOC_DATE": "วันที่ซื้อ",
        "PROGROUP_NAME": "ประเภท",
        "SECTION_DESC_C": "หน่วยงาน",
        "STATUS_ASSET": "สถานะ",
        "VEN_NAME": "vendor"
    })

    df["ราคา"] = (
        df["ราคา"]
        .astype(str)
        .str.replace(",", "")
        .str.replace("บาท", "")
        .str.strip()
    )

    df["ราคา"] = pd.to_numeric(df["ราคา"], errors="coerce").fillna(0)
    df["วันที่ซื้อ"] = pd.to_datetime(df["วันที่ซื้อ"], errors='coerce')
    df["ปี"] = df["วันที่ซื้อ"].dt.year

    return df

df = load_data()

# ======================
# Sidebar (เมนูซ้าย)
# ======================
st.sidebar.title("📊 ระบบครุภัณฑ์")

menu = st.sidebar.radio(
    "เมนู",
    ["Dashboard", "วิเคราะห์ข้อมูล", "ตารางข้อมูล"]
)

# ======================
# Filter
# ======================
st.sidebar.subheader("🔎 ตัวกรอง")

year_filter = st.sidebar.multiselect("เลือกปี", df["ปี"].dropna().unique())
dept_filter = st.sidebar.multiselect("เลือกหน่วยงาน", df["หน่วยงาน"].unique())
type_filter = st.sidebar.multiselect("เลือกประเภท", df["ประเภท"].unique())

# Apply filter
if year_filter:
    df = df[df["ปี"].isin(year_filter)]
if dept_filter:
    df = df[df["หน่วยงาน"].isin(dept_filter)]
if type_filter:
    df = df[df["ประเภท"].isin(type_filter)]

# ======================
# หน้า Dashboard
# ======================
if menu == "Dashboard":

    st.title("📊 Dashboard ครุภัณฑ์")

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("ครุภัณฑ์ทั้งหมด", len(df))
    col2.metric("มูลค่ารวม", f"{df['ราคา'].sum():,.0f} บาท")
    col3.metric("จำนวนประเภท", df["ประเภท"].nunique())
    col4.metric("จำนวนหน่วยงาน", df["หน่วยงาน"].nunique())

    st.divider()

    col_left, col_right = st.columns(2)

    with col_left:
        yearly = df.groupby("ปี")["ราคา"].sum().reset_index()
        fig = px.line(yearly, x="ปี", y="ราคา", title="งบประมาณตามปี")
        st.plotly_chart(fig, use_container_width=True)

    with col_right:
        status = df["สถานะ"].value_counts().reset_index()
        status.columns = ["สถานะ", "จำนวน"]
        fig2 = px.pie(status, names="สถานะ", values="จำนวน", hole=0.5)
        st.plotly_chart(fig2, use_container_width=True)

# ======================
# หน้า วิเคราะห์
# ======================
elif menu == "วิเคราะห์ข้อมูล":

    st.title("📈 วิเคราะห์ข้อมูล")

    col1, col2 = st.columns(2)

    with col1:
        top_type = df["ประเภท"].value_counts().head(10).reset_index()
        top_type.columns = ["ประเภท", "จำนวน"]
        fig = px.bar(top_type, x="ประเภท", y="จำนวน", title="ประเภทมากที่สุด")
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        top_dept = df["หน่วยงาน"].value_counts().head(10).reset_index()
        top_dept.columns = ["หน่วยงาน", "จำนวน"]
        fig = px.bar(top_dept, x="หน่วยงาน", y="จำนวน", title="หน่วยงานมากที่สุด")
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("🏪 Vendor ที่ซื้อบ่อย")
    st.dataframe(df["vendor"].value_counts().head(10))

    # ค่าเสื่อม
    df["ค่าเสื่อม"] = df["ราคา"] * 0.2
    st.subheader("💸 ค่าเสื่อมรวม")
    st.write(f"{df['ค่าเสื่อม'].sum():,.0f} บาท")

    # ใกล้หมดอายุ
    current_year = datetime.now().year
    df["อายุ"] = current_year - df["ปี"]
    near = df[df["อายุ"] >= 4]

    st.subheader("⏳ ใกล้หมดอายุ")
    st.write("จำนวน:", len(near))
    st.dataframe(near.head(10))

# ======================
# หน้า ตาราง
# ======================
elif menu == "ตารางข้อมูล":

    st.title("📋 ทะเบียนครุภัณฑ์")

    st.dataframe(df)