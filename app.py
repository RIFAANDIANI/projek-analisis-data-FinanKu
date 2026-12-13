
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# =====================================================
# 1. KONFIGURASI
# =====================================================

st.set_page_config(
    page_title="FinanKu | Credit Risk Analytics",
    page_icon="💳",
    layout="wide"
)

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "data" / "FinanKu Data All.csv"

# =====================================================
# 2. DESAIN DASHBOARD
# =====================================================

st.markdown("""
<style>
    .stApp {
        background-color: #F4F7FC;
    }

    [data-testid="stSidebar"] {
        background: linear-gradient(
            180deg, #14213D 0%, #1D3557 100%
        );
    }

    [data-testid="stSidebar"] * {
        color: white !important;
    }

    .main-title {
        font-size: 34px;
        font-weight: 800;
        color: #14213D;
        margin-bottom: 0px;
    }

    .subtitle {
        color: #64748B;
        font-size: 15px;
        margin-bottom: 20px;
    }

    .section-title {
        color: #14213D;
        font-size: 23px;
        font-weight: 700;
        margin-top: 15px;
    }

    div[data-testid="stMetric"] {
        background-color: white;
        border: 1px solid #E2E8F0;
        padding: 18px;
        border-radius: 12px;
        box-shadow: 0 3px 10px rgba(0,0,0,0.04);
    }

    div[data-testid="stMetricLabel"] {
        color: #64748B;
    }

    div[data-testid="stMetricValue"] {
        color: #14213D;
        font-weight: 800;
    }

    div[data-testid="stPlotlyChart"] {
        background-color: white;
        border-radius: 12px;
        padding: 10px;
        border: 1px solid #E2E8F0;
    }

    .info-card {
        background: white;
        border-left: 5px solid #3B82F6;
        padding: 18px;
        border-radius: 10px;
        margin-bottom: 15px;
        color: #334155;
    }

    .footer {
        text-align: center;
        color: #64748B;
        padding: 25px;
        font-size: 13px;
    }
</style>
""", unsafe_allow_html=True)

# =====================================================
# 3. MEMBACA DATA
# =====================================================

@st.cache_data
def load_data(path):
    return pd.read_csv(path)

if not DATA_PATH.exists():
    st.error(f"Dataset tidak ditemukan: {DATA_PATH}")
    st.stop()

df = load_data(DATA_PATH)

required_columns = [
    "Unpaid Tagging",
    "City",
    "Age",
    "Avg. Annual Income/Month"
]

missing_columns = [
    col for col in required_columns
    if col not in df.columns
]

if missing_columns:
    st.error(f"Kolom berikut tidak ditemukan: {missing_columns}")
    st.stop()

# Memastikan target berbentuk angka
df["Unpaid Tagging"] = pd.to_numeric(
    df["Unpaid Tagging"], errors="coerce"
)

df = df.dropna(subset=["Unpaid Tagging"])
df = df[df["Unpaid Tagging"].isin([0, 1])]

# =====================================================
# 4. FUNGSI BANTU
# =====================================================

def page_header(title, description):
    st.markdown(
        f'<div class="main-title">{title}</div>',
        unsafe_allow_html=True
    )
    st.markdown(
        f'<div class="subtitle">{description}</div>',
        unsafe_allow_html=True
    )

def target_label(value):
    return "Gagal Bayar" if value == 1 else "Tidak Gagal Bayar"

COLOR_STATUS = {
    "Tidak Gagal Bayar": "#2563EB",
    "Gagal Bayar": "#F43F5E"
}

# =====================================================
# 5. SIDEBAR
# =====================================================

st.sidebar.markdown("# 💳 FinanKu")
st.sidebar.caption("CREDIT RISK ANALYTICS")
st.sidebar.divider()

menu = st.sidebar.radio(
    "PROJECT WORKFLOW",
    [
        "Overview",
        "1. Business Understanding",
        "2. Data Understanding",
        "3. Data Preparation",
        "4. Modeling",
        "5. Evaluation",
        "6. Deployment"
    ]
)

st.sidebar.divider()
st.sidebar.markdown("### Project Information")
st.sidebar.caption("Credit Card Default Prediction")
st.sidebar.caption("Data Analyst & Machine Learning Project")

# =====================================================
# 6. OVERVIEW
# =====================================================

if menu == "Overview":

    page_header(
        "💳 FinanKu Dashboard",
        "Credit Risk Analytics | Analisis Risiko Gagal Bayar Kartu Kredit"
    )

    total = len(df)
    gagal = (df["Unpaid Tagging"] == 1).sum()
    tidak_gagal = (df["Unpaid Tagging"] == 0).sum()

    persentase = gagal / total * 100 if total else 0

    # KPI
    col1, col2, col3, col4 = st.columns(4)

    col1.metric("👥 Total Nasabah", f"{total:,}")
    col2.metric("🔴 Gagal Bayar", f"{gagal:,}")
    col3.metric("🔵 Tidak Gagal Bayar", f"{tidak_gagal:,}")
    col4.metric("📊 Tingkat Gagal Bayar", f"{persentase:.2f}%")

    st.divider()

    # Distribusi target
    st.markdown(
        '<div class="section-title">Distribusi Status Pembayaran</div>',
        unsafe_allow_html=True
    )

    status = pd.DataFrame({
        "Status": ["Tidak Gagal Bayar", "Gagal Bayar"],
        "Jumlah": [tidak_gagal, gagal]
    })

    col1, col2 = st.columns([1.1, 1])

    with col1:
        fig = px.pie(
            status,
            names="Status",
            values="Jumlah",
            hole=0.55,
            color="Status",
            color_discrete_map=COLOR_STATUS
        )

        fig.update_traces(
            textinfo="percent+label",
            textposition="outside"
        )

        fig.update_layout(
            height=380,
            margin=dict(t=30, b=20, l=20, r=20),
            legend_title_text="Status"
        )

        st.plotly_chart(fig, use_container_width=True)

    with col2:
        fig_bar = px.bar(
            status,
            x="Status",
            y="Jumlah",
            color="Status",
            text="Jumlah",
            color_discrete_map=COLOR_STATUS,
            title="Jumlah Nasabah Berdasarkan Status"
        )

        fig_bar.update_layout(
            height=380,
            showlegend=False,
            xaxis_title="Status Pembayaran",
            yaxis_title="Jumlah Nasabah"
        )

        st.plotly_chart(fig_bar, use_container_width=True)

    st.divider()

    st.markdown(
        '<div class="section-title">Preview Dataset</div>',
        unsafe_allow_html=True
    )

    st.dataframe(
        df.head(10),
        use_container_width=True
    )

# =====================================================
# 7. BUSINESS UNDERSTANDING
# =====================================================

elif menu == "1. Business Understanding":

    page_header(
        "1. Business Understanding",
        "Memahami masalah bisnis dan menentukan tujuan analisis."
    )

    st.markdown("""
    <div class="info-card">
    <b>Latar Belakang</b><br>
    Risiko gagal bayar merupakan salah satu permasalahan
    yang perlu diperhatikan dalam layanan keuangan.
    Proyek FinanKu bertujuan menganalisis karakteristik
    nasabah dan membangun model untuk memprediksi
    kemungkinan gagal bayar kartu kredit.
    </div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("🎯 Permasalahan Bisnis")
        st.write("""
        - Bagaimana mengidentifikasi nasabah berisiko gagal bayar?
        - Faktor apa saja yang berkaitan dengan status pembayaran?
        - Bagaimana data dapat membantu analisis risiko kredit?
        """)

    with col2:
        st.subheader("🚀 Tujuan Proyek")
        st.write("""
        - Memahami karakteristik nasabah.
        - Menganalisis pola gagal bayar.
        - Membangun model Machine Learning.
        - Mengevaluasi performa model.
        - Menyajikan hasil analisis melalui dashboard.
        """)

    st.info(
        "Target prediksi: Unpaid Tagging | "
        "0 = Tidak Gagal Bayar | 1 = Gagal Bayar"
    )

# =====================================================
# 8. DATA UNDERSTANDING
# =====================================================

elif menu == "2. Data Understanding":

    page_header(
        "2. Data Understanding",
        "Mengenali struktur, karakteristik, dan pola dataset."
    )

    col1, col2, col3 = st.columns(3)

    col1.metric("Jumlah Data", f"{len(df):,}")
    col2.metric("Jumlah Kolom", f"{len(df.columns):,}")
    col3.metric(
        "Jumlah Kota",
        f"{df['City'].nunique():,}"
    )

    st.subheader("Preview Dataset")
    st.dataframe(df.head(10), use_container_width=True)

    st.subheader("Informasi Tipe Data")

    info = pd.DataFrame({
        "Kolom": df.columns,
        "Tipe Data": df.dtypes.astype(str).values,
        "Missing Value": df.isnull().sum().values
    })

    st.dataframe(info, use_container_width=True)

    st.divider()

    st.subheader("Distribusi Target")

    target = df["Unpaid Tagging"].map({
        0: "Tidak Gagal Bayar",
        1: "Gagal Bayar"
    }).value_counts().reset_index()

    target.columns = ["Status", "Jumlah"]

    fig = px.pie(
        target,
        names="Status",
        values="Jumlah",
        hole=0.5,
        color="Status",
        color_discrete_map=COLOR_STATUS,
        title="Komposisi Status Pembayaran"
    )

    st.plotly_chart(fig, use_container_width=True)

# =====================================================
# 9. DATA PREPARATION
# =====================================================

elif menu == "3. Data Preparation":

    page_header(
        "3. Data Preparation",
        "Memeriksa dan menyiapkan data sebelum pemodelan."
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Missing Value",
        f"{df.isnull().sum().sum():,}"
    )

    col2.metric(
        "Data Duplikat",
        f"{df.duplicated().sum():,}"
    )

    col3.metric(
        "Jumlah Fitur",
        f"{len(df.columns) - 1:,}"
    )

    st.subheader("Pemeriksaan Missing Value")

    missing = (
        df.isnull().sum()
        .reset_index()
    )

    missing.columns = ["Kolom", "Jumlah Missing"]

    missing = missing[
        missing["Jumlah Missing"] > 0
    ]

    if len(missing) > 0:
        fig = px.bar(
            missing,
            x="Kolom",
            y="Jumlah Missing",
            color="Jumlah Missing",
            title="Missing Value per Kolom"
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.success("Tidak ditemukan missing value pada dataset.")

    st.subheader("Tahapan Persiapan Data")

    st.write("""
    1. Memeriksa kelengkapan data.
    2. Memeriksa tipe data.
    3. Memeriksa data duplikat.
    4. Memisahkan fitur dan target.
    5. Menghapus kolom identitas dari fitur model.
    6. Melakukan preprocessing data.
    7. Menyesuaikan fitur training dan validasi.
    """)

    st.warning(
        "Angka pemeriksaan di atas menggambarkan dataset yang "
        "sedang dibaca dashboard, bukan otomatis bukti seluruh "
        "proses pembersihan sudah dilakukan."
    )

# =====================================================
# 10. MODELING
# =====================================================

elif menu == "4. Modeling":

    page_header(
        "4. Modeling",
        "Membangun model Machine Learning untuk prediksi gagal bayar."
    )

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### 🔵 Logistic Regression")
        st.write("""
        Algoritma klasifikasi yang digunakan untuk
        memperkirakan kemungkinan nasabah gagal bayar
        berdasarkan pola fitur yang tersedia.
        """)

    with col2:
        st.markdown("### 🟣 Random Forest")
        st.write("""
        Algoritma ensemble yang menggabungkan beberapa
        decision tree untuk menghasilkan prediksi klasifikasi.
        """)

    st.divider()

    st.subheader("Alur Pemodelan")

    st.write("""
    1. Menentukan fitur dan target.
    2. Melakukan preprocessing fitur.
    3. Melatih Logistic Regression.
    4. Melatih Random Forest.
    5. Melakukan prediksi pada data validasi.
    6. Membandingkan performa kedua model.
    """)

    model_path = BASE_DIR / "model_finanku.pkl"
    feature_path = BASE_DIR / "fitur_finanku.pkl"

    col1, col2 = st.columns(2)

    col1.metric(
        "File Model",
        "Tersedia" if model_path.exists() else "Belum tersedia"
    )

    col2.metric(
        "File Fitur",
        "Tersedia" if feature_path.exists() else "Belum tersedia"
    )

    st.info(
        "Model yang digunakan dalam proyek ini adalah "
        "Logistic Regression dan Random Forest."
    )

# =====================================================
# 11. EVALUATION
# =====================================================

elif menu == "5. Evaluation":

    page_header(
        "5. Evaluation",
        "Mengukur performa model dalam memprediksi gagal bayar."
    )

    st.subheader("Metrik Evaluasi")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### Accuracy")
        st.write("Proporsi seluruh prediksi yang benar.")

        st.markdown("### Precision")
        st.write("Ketepatan prediksi positif atau gagal bayar.")

    with col2:
        st.markdown("### Recall")
        st.write("Kemampuan menemukan nasabah yang benar-benar gagal bayar.")

        st.markdown("### F1-Score")
        st.write("Keseimbangan antara Precision dan Recall.")

    st.divider()

    st.subheader("Perbandingan Performa Model")

    st.warning(
        "Masukkan hasil evaluasi aktual dari Google Colab "
        "sebelum menampilkan grafik perbandingan. "
        "Angka performa tidak dibuat secara otomatis."
    )

    st.write("""
    Model yang dibandingkan:
    - Logistic Regression
    - Random Forest
    """)

# =====================================================
# 12. DEPLOYMENT
# =====================================================

elif menu == "6. Deployment":

    page_header(
        "6. Deployment",
        "Menyajikan hasil analisis melalui aplikasi dashboard."
    )

    st.markdown("""
    <div class="info-card">
    <b>Implementasi FinanKu</b><br>
    Hasil analisis dan pemodelan disajikan melalui aplikasi
    berbasis web menggunakan Streamlit. Dashboard ini
    membantu pengguna melihat karakteristik nasabah,
    hasil eksplorasi data, dan informasi model.
    </div>
    """, unsafe_allow_html=True)

    tools = pd.DataFrame({
        "Teknologi": [
            "Python",
            "Google Colab",
            "Pandas",
            "Scikit-learn",
            "Plotly",
            "Streamlit",
            "Joblib"
        ],
        "Penggunaan": [
            "Bahasa pemrograman",
            "Eksperimen dan pengolahan data",
            "Manipulasi dataset",
            "Machine Learning",
            "Visualisasi grafik",
            "Pembuatan dashboard",
            "Penyimpanan model"
        ]
    })

    st.dataframe(tools, use_container_width=True)

    st.success("Dashboard FinanKu berhasil dijalankan.")

# =====================================================
# 13. CUSTOMER ANALYSIS
# =====================================================

st.sidebar.divider()

if st.sidebar.button("📊 Buka Customer Analysis", use_container_width=True):
    st.session_state["show_customer_analysis"] = True

if st.session_state.get("show_customer_analysis", False):

    page_header(
        "Customer Analysis",
        "Eksplorasi karakteristik nasabah berdasarkan dataset."
    )

    if "City" in df.columns:

        st.subheader("1. Gagal Bayar Berdasarkan Kota")

        city = (
            df.groupby("City")
            .agg(
                Total=("Unpaid Tagging", "count"),
                Gagal=("Unpaid Tagging", "sum")
            )
            .reset_index()
        )

        city["Persentase"] = city["Gagal"] / city["Total"] * 100

        fig = px.bar(
            city.sort_values("Persentase", ascending=False),
            x="City",
            y="Persentase",
            color="Persentase",
            color_continuous_scale="Reds",
            text_auto=".2f",
            title="Persentase Gagal Bayar Berdasarkan Kota"
        )

        st.plotly_chart(fig, use_container_width=True)

    if "Age" in df.columns:

        st.subheader("2. Gagal Bayar Berdasarkan Usia")

        age_df = df.copy()

        age_df["Kelompok Usia"] = pd.cut(
            age_df["Age"],
            bins=[0, 25, 35, 45, 55, 120],
            labels=[
                "≤25 Tahun",
                "26–35 Tahun",
                "36–45 Tahun",
                "46–55 Tahun",
                ">55 Tahun"
            ]
        )

        age_result = (
            age_df.groupby("Kelompok Usia", observed=False)
            ["Unpaid Tagging"]
            .mean()
            .mul(100)
            .reset_index(name="Persentase")
        )

        fig = px.bar(
            age_result,
            x="Kelompok Usia",
            y="Persentase",
            color="Persentase",
            color_continuous_scale="Blues",
            text_auto=".2f",
            title="Persentase Gagal Bayar Berdasarkan Usia"
        )

        st.plotly_chart(fig, use_container_width=True)

    if "Avg. Annual Income/Month" in df.columns:

        st.subheader("3. Gagal Bayar Berdasarkan Pendapatan")

        income_df = df.copy()

        income_df["Kelompok Pendapatan"] = pd.qcut(
            income_df["Avg. Annual Income/Month"],
            q=4,
            labels=["Rendah", "Menengah", "Tinggi", "Sangat Tinggi"],
            duplicates="drop"
        )

        income_result = (
            income_df.groupby("Kelompok Pendapatan", observed=False)
            ["Unpaid Tagging"]
            .mean()
            .mul(100)
            .reset_index(name="Persentase")
        )

        fig = px.bar(
            income_result,
            x="Kelompok Pendapatan",
            y="Persentase",
            color="Persentase",
            color_continuous_scale="Purples",
            text_auto=".2f",
            title="Persentase Gagal Bayar Berdasarkan Pendapatan"
        )

        st.plotly_chart(fig, use_container_width=True)

    if "Balance Q4" in df.columns:

        st.subheader("4. Analisis Saldo Nasabah")

        fig = px.box(
            df,
            x="Unpaid Tagging",
            y="Balance Q4",
            color="Unpaid Tagging",
            color_discrete_map={
                0: "#2563EB",
                1: "#F43F5E"
            },
            title="Distribusi Balance Q4 Berdasarkan Status Pembayaran",
            labels={
                "Unpaid Tagging": "Status Pembayaran",
                "Balance Q4": "Saldo Q4"
            }
        )

        fig.update_xaxes(
            tickvals=[0, 1],
            ticktext=["Tidak Gagal Bayar", "Gagal Bayar"]
        )

        st.plotly_chart(fig, use_container_width=True)

    if "ActiveMember Q4" in df.columns:

        st.subheader("5. Analisis Status Keaktifan Nasabah")

        active_df = df.copy()

        active_df["Status Keaktifan"] = (
            active_df["ActiveMember Q4"]
            .map({
                0: "Tidak Aktif",
                1: "Aktif"
            })
        )

        active_result = (
            active_df.groupby("Status Keaktifan")
            ["Unpaid Tagging"]
            .mean()
            .mul(100)
            .reset_index(name="Persentase")
        )

        fig = px.bar(
            active_result,
            x="Status Keaktifan",
            y="Persentase",
            color="Status Keaktifan",
            color_discrete_map={
                "Aktif": "#10B981",
                "Tidak Aktif": "#F59E0B"
            },
            text_auto=".2f",
            title="Persentase Gagal Bayar Berdasarkan Keaktifan"
        )

        st.plotly_chart(fig, use_container_width=True)

    st.caption(
        "Catatan: Analisis saldo dan keaktifan menggunakan "
        "kolom Q4 apabila tersedia pada dataset."
    )

st.markdown("""
<div class="footer">
    FinanKu | Credit Risk Analytics<br>
    Credit Card Default Prediction Project
</div>
""", unsafe_allow_html=True)
