import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# --------------------------------------------------
# PAGE CONFIG
# --------------------------------------------------
st.set_page_config(
    page_title="EduPro Analytics Dashboard",
    page_icon="🎓",
    layout="wide"
)

# --------------------------------------------------
# CUSTOM CSS
# --------------------------------------------------
st.markdown("""
<style>

.main{
    background-color:#F5F7FB;
}

.block-container{
    padding-top:1.5rem;
}

h1{
    color:#1F4E79;
    font-weight:700;
}

div[data-testid="stMetric"]{
    background:white;
    padding:18px;
    border-radius:16px;
    box-shadow:0 4px 12px rgba(0,0,0,.08);
    color: black !important;
}
div[data-testid="stMetricValue"]{
    color:#111827 !important;
    font-size:32px !important;
    font-weight:bold !important;
}

div[data-testid="stMetricLabel"]{
    color:#374151 !important;
    font-weight:600 !important;
}

section[data-testid="stSidebar"]{
    background:#0F172A;
}

section[data-testid="stSidebar"] *{
    color:white;
}

</style>
""", unsafe_allow_html=True)

# --------------------------------------------------
# TITLE
# --------------------------------------------------

st.markdown("""
<div style="
background:linear-gradient(90deg,#2563EB,#7C3AED);
padding:30px;
border-radius:18px;
text-align:center;
margin-bottom:20px;
">

<h1 style="color:white;">
🎓 EduPro Insights Dashboard
</h1>

<p style="color:white;font-size:18px;">
Instructor Performance • Course Quality • Student Analytics
</p>

</div>
""", unsafe_allow_html=True)

# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

FILE = "../EduPro Online Platform.xlsx"

users = pd.read_excel(FILE, sheet_name="Users")

teachers = pd.read_excel(FILE, sheet_name="Teachers")

courses = pd.read_excel(FILE, sheet_name="Courses")

transactions = pd.read_excel(FILE, sheet_name="Transactions")

transactions["TransactionDate"] = pd.to_datetime(
    transactions["TransactionDate"]
)

# --------------------------------------------------
# MERGE
# --------------------------------------------------

df = (
    transactions
    .merge(users,on="UserID")
    .merge(courses,on="CourseID")
    .merge(teachers,on="TeacherID")
)

# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

st.sidebar.title("🎯 Dashboard Filters")

expertise = st.sidebar.selectbox(
    "Expertise",
    ["All"] + sorted(df["Expertise"].unique())
)

category = st.sidebar.selectbox(
    "Course Category",
    ["All"] + sorted(df["CourseCategory"].unique())
)

level = st.sidebar.selectbox(
    "Course Level",
    ["All"] + sorted(df["CourseLevel"].unique())
)

payment = st.sidebar.selectbox(
    "Payment Method",
    ["All"] + sorted(df["PaymentMethod"].unique())
)

# --------------------------------------------------
# FILTER
# --------------------------------------------------

filtered = df.copy()

if expertise != "All":
    filtered = filtered[
        filtered["Expertise"] == expertise
    ]

if category != "All":
    filtered = filtered[
        filtered["CourseCategory"] == category
    ]

if level != "All":
    filtered = filtered[
        filtered["CourseLevel"] == level
    ]

if payment != "All":
    filtered = filtered[
        filtered["PaymentMethod"] == payment
    ]

# --------------------------------------------------
# KPI CARDS
# --------------------------------------------------

total_sales = filtered["Amount"].sum()

avg_teacher = round(
    filtered["TeacherRating"].mean(),
    2
)

avg_course = round(
    filtered["CourseRating"].mean(),
    2
)

teachers_count = filtered["TeacherID"].nunique()

courses_count = filtered["CourseID"].nunique()

users_count = filtered["UserID"].nunique()

c1,c2,c3 = st.columns(3)

c1.metric(
    "💰 Revenue",
    f"₹ {total_sales:,.0f}"
)

c2.metric(
    "⭐ Avg Teacher Rating",
    avg_teacher
)

c3.metric(
    "📚 Avg Course Rating",
    avg_course
)

c4,c5,c6 = st.columns(3)

c4.metric(
    "👨‍🏫 Teachers",
    teachers_count
)

c5.metric(
    "📖 Courses",
    courses_count
)

c6.metric(
    "👨‍🎓 Students",
    users_count
)

st.markdown("---")
# ==================================================
# DASHBOARD CHARTS
# ==================================================

tab1, tab2, tab3 = st.tabs(
    ["📊 Dashboard", "👨‍🏫 Teachers", "📚 Courses"]
)

# ==================================================
# TAB 1
# ==================================================

with tab1:

    col1, col2 = st.columns(2)

    with col1:

        fig = px.histogram(
            filtered,
            x="TeacherRating",
            nbins=10,
            title="Teacher Rating Distribution",
            color_discrete_sequence=["#4F46E5"]
        )

        fig.update_layout(
            template="plotly_white",
            height=420
        )

        st.plotly_chart(fig, use_container_width=True)

    with col2:

        fig = px.scatter(
            filtered,
            x="YearsOfExperience",
            y="TeacherRating",
            color="Expertise",
            size="CoursePrice",
            hover_name="TeacherName",
            title="Experience vs Teacher Rating"
        )

        st.plotly_chart(fig, use_container_width=True)

    st.markdown("---")

    c1, c2 = st.columns(2)

    with c1:

        category = (
            filtered
            .groupby("CourseCategory")["CourseRating"]
            .mean()
            .reset_index()
        )

        fig = px.bar(
            category,
            x="CourseCategory",
            y="CourseRating",
            color="CourseRating",
            title="Course Category Performance"
        )

        st.plotly_chart(fig, use_container_width=True)

    with c2:

        level = (
            filtered["CourseLevel"]
            .value_counts()
            .reset_index()
        )

        level.columns = [
            "CourseLevel",
            "Count"
        ]

        fig = px.pie(
            level,
            names="CourseLevel",
            values="Count",
            hole=.55,
            title="Course Level Distribution"
        )

        st.plotly_chart(fig, use_container_width=True)

# ==================================================
# TAB 2
# ==================================================

with tab2:

    top10 = (
        filtered
        .groupby("TeacherName")["TeacherRating"]
        .mean()
        .sort_values(ascending=False)
        .head(10)
        .reset_index()
    )

    fig = px.bar(
        top10,
        x="TeacherRating",
        y="TeacherName",
        orientation="h",
        color="TeacherRating",
        title="Top 10 Instructors"
    )

    st.plotly_chart(fig, use_container_width=True)

# ==================================================
# TAB 3
# ==================================================

with tab3:

    st.subheader("Merged Dataset")

    st.dataframe(
        filtered,
        use_container_width=True
    )

    csv = filtered.to_csv(index=False)

    st.download_button(
        "📥 Download CSV",
        csv,
        "EduPro_Filtered_Data.csv",
        "text/csv"
    )

# ==================================================
# INSIGHTS
# ==================================================

st.markdown("---")

st.subheader("📌 Key Insights")

left, right = st.columns(2)

with left:

    st.success(
        f"""
✅ Total Revenue : ₹ {total_sales:,.0f}

✅ Total Students : {users_count}

✅ Total Courses : {courses_count}

✅ Avg Teacher Rating : {avg_teacher}
"""
    )

with right:

    st.info(
        """
⭐ Higher experience generally leads to better ratings.

📚 Course quality strongly influences learner satisfaction.

👨‍🏫 Highly rated teachers consistently receive better feedback.

📈 Dashboard filters allow dynamic analysis.
"""
    )

st.markdown("---")

st.caption(
    "Developed by ❤️ Samriddhi Srivastava | EduPro Analytics Dashboard"
)
st.sidebar.markdown("---")

st.sidebar.success(
"""
👩‍💻 Developed by

**Samriddhi Srivastava**
"""
)