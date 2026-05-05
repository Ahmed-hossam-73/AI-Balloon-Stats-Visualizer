import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import re

st.set_page_config(
    page_title="Inside the AI Balloon - Stats Dashboard",
    page_icon="🎈",
    layout="wide"
)

st.title("🎈 Inside the AI Balloon - Data Visualization Dashboard")
st.write("ادخل قيم رقمية وشوف الـ Mean, Median, Mode, Outliers والرسومات.")

# -----------------------------
# Session State
# -----------------------------

if "calculate_clicked" not in st.session_state:
    st.session_state.calculate_clicked = False

if "use_sample_csv" not in st.session_state:
    st.session_state.use_sample_csv = False

# -----------------------------
# Helper functions
# -----------------------------

def parse_numbers(text):
    parts = re.split(r"[,\n;\s]+", text.strip())
    numbers = []
    for part in parts:
        if part:
            try:
                numbers.append(float(part))
            except ValueError:
                pass
    return numbers


def calculate_stats(values):
    series = pd.Series(values)

    mean = series.mean()
    median = series.median()

    counts = series.value_counts()
    max_count = counts.max()

    if max_count == 1:
        modes = []
    else:
        modes = counts[counts == max_count].index.tolist()

    q1 = series.quantile(0.25)
    q3 = series.quantile(0.75)
    iqr = q3 - q1

    lower_bound = q1 - 1.5 * iqr
    upper_bound = q3 + 1.5 * iqr

    outliers = series[(series < lower_bound) | (series > upper_bound)].tolist()

    return {
        "mean": mean,
        "median": median,
        "modes": modes,
        "q1": q1,
        "q3": q3,
        "iqr": iqr,
        "lower_bound": lower_bound,
        "upper_bound": upper_bound,
        "outliers": outliers
    }


def get_sample_df():
    """
    بيرجع Sample DataFrame فيه أعمدة رقمية متعددة
    عشان نقدر نعمل Heatmap عليها
    """
    np.random.seed(42)
    n = 50

    study_hours = np.random.uniform(1, 10, n)
    exam_score  = study_hours * 8 + np.random.normal(0, 5, n)
    sleep_hours = np.random.uniform(4, 9, n)
    attendance  = study_hours * 5 + np.random.normal(0, 10, n)
    stress_level= 10 - sleep_hours + np.random.normal(0, 1, n)

    df = pd.DataFrame({
        "Study_Hours"  : np.round(study_hours, 2),
        "Exam_Score"   : np.round(np.clip(exam_score, 0, 100), 2),
        "Sleep_Hours"  : np.round(sleep_hours, 2),
        "Attendance"   : np.round(np.clip(attendance, 0, 100), 2),
        "Stress_Level" : np.round(np.clip(stress_level, 0, 10), 2),
    })

    return df


# -----------------------------
# Sidebar input
# -----------------------------

st.sidebar.header("📥 Input Data")

input_type = st.sidebar.radio(
    "اختار طريقة إدخال الداتا:",
    ["Manual values", "Upload CSV"]
)

values = []
df_uploaded = None
selected_column = None

if input_type == "Manual values":
    user_input = st.sidebar.text_area(
        "اكتب القيم مفصولة بفواصل أو مسافات:",
        value="70, 80, 90, 95, 40, 100, 88, 85, 92, 10"
    )
    values = parse_numbers(user_input)

else:
    # ----------------------------
    # Sample CSV Button
    # ----------------------------
    st.sidebar.markdown("---")

    if st.sidebar.button("Try Sample CSV 📊"):
        st.session_state.use_sample_csv = True
        st.session_state.calculate_clicked = False

    if st.sidebar.button("Clear Sample ❌"):
        st.session_state.use_sample_csv = False
        st.session_state.calculate_clicked = False

    st.sidebar.markdown("---")

    # ----------------------------
    # لو اختار Sample
    # ----------------------------
    if st.session_state.use_sample_csv:
        df_uploaded = get_sample_df()

        st.sidebar.success("✅ Sample CSV محملة!")

        numeric_columns = df_uploaded.select_dtypes(include=np.number).columns.tolist()

        selected_column = st.sidebar.selectbox(
            "اختار العمود الرقمي:",
            numeric_columns
        )

        values = df_uploaded[selected_column].dropna().tolist()

        # عرض preview للـ sample data في الـ sidebar
        with st.sidebar.expander("👀 Preview Sample Data"):
            st.dataframe(df_uploaded.head(10), use_container_width=True)

    # ----------------------------
    # لو رافع ملف فعلي
    # ----------------------------
    else:
        uploaded_file = st.sidebar.file_uploader("ارفع ملف CSV", type=["csv"])

        if uploaded_file is not None:
            df_uploaded = pd.read_csv(uploaded_file)
            st.session_state.use_sample_csv = False

            numeric_columns = df_uploaded.select_dtypes(include=np.number).columns.tolist()

            if len(numeric_columns) == 0:
                st.error("الملف مفيهوش أعمدة رقمية.")
            else:
                selected_column = st.sidebar.selectbox(
                    "اختار العمود الرقمي:",
                    numeric_columns
                )

                values = df_uploaded[selected_column].dropna().tolist()


# -----------------------------
# Buttons
# -----------------------------

calculate_button = st.sidebar.button("Calculate 🎈", type="primary")
reset_button     = st.sidebar.button("Reset 🔄")

if calculate_button:
    st.session_state.calculate_clicked = True

if reset_button:
    st.session_state.calculate_clicked = False


# -----------------------------
# Main dashboard
# -----------------------------

if not st.session_state.calculate_clicked:
    st.info("دخل القيم أو ارفع ملف CSV، وبعدين دوس على زرار Calculate 🎈")

    # لو فيه Sample محملة نوضح كده
    if st.session_state.use_sample_csv:
        st.info("✅ Sample CSV جاهزة، دوس Calculate 🎈 عشان تشوف النتائج والـ Heatmap!")

elif len(values) < 2:
    st.warning("دخل على الأقل رقمين عشان نقدر نحسب الإحصائيات.")

else:
    stats = calculate_stats(values)

    df = pd.DataFrame({
        "index": list(range(1, len(values) + 1)),
        "value": values
    })

    df["is_outlier"] = df["value"].apply(
        lambda x: x < stats["lower_bound"] or x > stats["upper_bound"]
    )

    # لو sample محملة نعرض Badge
    if st.session_state.use_sample_csv and input_type == "Upload CSV":
        st.success("📊 بتشوف نتايج الـ Sample CSV — عمود: " + str(selected_column))

    # -----------------------------
    # Metrics
    # -----------------------------

    st.subheader("📊 Summary Statistics")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Mean", f"{stats['mean']:.2f}")
    col2.metric("Median", f"{stats['median']:.2f}")

    if len(stats["modes"]) == 0:
        mode_text = "No mode"
    else:
        mode_text = ", ".join([str(x) for x in stats["modes"]])

    col3.metric("Mode", mode_text)
    col4.metric("Outliers Count", len(stats["outliers"]))

    col5, col6, col7 = st.columns(3)

    col5.metric("Q1", f"{stats['q1']:.2f}")
    col6.metric("Q3", f"{stats['q3']:.2f}")
    col7.metric("IQR", f"{stats['iqr']:.2f}")

    # -----------------------------
    # Outlier explanation
    # -----------------------------

    st.subheader("🚨 Outlier Detection")

    st.write("بنستخدم طريقة IQR لاكتشاف الـ Outliers:")

    st.latex(r"IQR = Q3 - Q1")
    st.latex(r"Lower\ Bound = Q1 - 1.5 \times IQR")
    st.latex(r"Upper\ Bound = Q3 + 1.5 \times IQR")

    st.info(
        f"""
        Q1 = {stats['q1']:.2f}  
        Q3 = {stats['q3']:.2f}  
        IQR = {stats['iqr']:.2f}  

        Lower Bound = {stats['lower_bound']:.2f}  
        Upper Bound = {stats['upper_bound']:.2f}
        """
    )

    if len(stats["outliers"]) == 0:
        st.success("مفيش Outliers في الداتا دي ✅")
    else:
        st.error(f"فيه Outliers: {stats['outliers']}")

    # -----------------------------
    # Data table
    # -----------------------------

    st.subheader("🧾 Data Table")

    st.dataframe(df, use_container_width=True)

    # -----------------------------
    # Charts
    # -----------------------------

    st.subheader("📈 Visualizations")

    tab1, tab2, tab3, tab4 = st.tabs(
        ["Histogram", "Boxplot", "Scatter Plot", "Heatmap"]
    )

    with tab1:
        fig_hist = px.histogram(
            df,
            x="value",
            nbins=10,
            title="Histogram of Values",
            color_discrete_sequence=["#4C78A8"]
        )

        fig_hist.add_vline(
            x=stats["mean"],
            line_dash="dash",
            line_color="red",
            annotation_text="Mean",
            annotation_position="top"
        )

        fig_hist.add_vline(
            x=stats["median"],
            line_dash="dash",
            line_color="green",
            annotation_text="Median",
            annotation_position="bottom"
        )

        st.plotly_chart(fig_hist, use_container_width=True)

    with tab2:
        fig_box = px.box(
            df,
            y="value",
            points="all",
            title="Boxplot of Values",
            color_discrete_sequence=["#F58518"]
        )

        st.plotly_chart(fig_box, use_container_width=True)

    with tab3:
        fig_scatter = px.scatter(
            df,
            x="index",
            y="value",
            color="is_outlier",
            title="Scatter Plot: Index vs Value",
            labels={
                "index": "Data Point Number",
                "value": "Value",
                "is_outlier": "Is Outlier?"
            },
            color_discrete_map={
                True: "red",
                False: "blue"
            }
        )

        st.plotly_chart(fig_scatter, use_container_width=True)

    with tab4:
        # لو sample أو uploaded CSV موجودة
        if input_type == "Upload CSV" and df_uploaded is not None:
            numeric_df = df_uploaded.select_dtypes(include=np.number)

            if numeric_df.shape[1] >= 2:
                corr = numeric_df.corr()

                fig_heatmap = px.imshow(
                    corr,
                    color_continuous_scale="RdBu_r",
                    title="Correlation Heatmap",
                    zmin=-1,
                    zmax=1
                )

                # إضافة قيم الـ correlation جوه كل خلية
                fig_heatmap.update_traces(
                    text=np.round(corr.values, 2),
                    texttemplate="%{text}"
                )

                st.plotly_chart(fig_heatmap, use_container_width=True)

                # شرح الـ Heatmap
                st.markdown("""
                **📖 إزاي تقرأ الـ Heatmap؟**
                - **1.0** = ارتباط تام موجب 🟥
                - **-1.0** = ارتباط تام سالب 🟦
                - **0** = مفيش ارتباط ⬜
                """)

            else:
                st.warning("لازم CSV يكون فيه عمودين رقميين أو أكتر عشان نعمل Heatmap.")
        else:
            st.warning("روح على Upload CSV واختار ملف أو دوس Try Sample CSV 📊")

    # -----------------------------
    # Educational explanation
    # -----------------------------

    st.subheader("🧠 What does this mean?")

    st.markdown(
        """
        - **Mean** هو المتوسط الحسابي: مجموع القيم ÷ عددها.
        - **Median** هو القيمة اللي في النص بعد ترتيب الداتا.
        - **Mode** هو أكتر رقم متكرر.
        - **Boxplot** بيوضح الـ Median والـ Spread والـ Outliers.
        - **Histogram** بيوضح توزيع القيم.
        - **Scatter Plot** هنا بيوضح شكل القيم بالترتيب.
        - **Heatmap** بتوضح العلاقة بين الأعمدة الرقمية في CSV.
        """
    )