import streamlit as st
import pandas as pd
import sqlite3
from agent import chat_with_agent, get_sql_agent

# Konfigurasi Halaman Streamlit
st.set_page_config(
    page_title="Resto AI - Reservasi Cerdas",
    page_icon="🍽️",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# ========== CUSTOM CSS ==========
st.markdown("""
<style>
    /* Import Google Font */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

    /* Global */
    html, body, [class*="st-"] {
        font-family: 'Inter', sans-serif;
    }
    
    /* Hide Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    
    /* Main container */
    .stApp {
        background: linear-gradient(135deg, #0f0c29 0%, #302b63 50%, #24243e 100%);
    }
    
    /* Tab styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background: rgba(255, 255, 255, 0.05);
        border-radius: 16px;
        padding: 6px;
        border: 1px solid rgba(255, 255, 255, 0.08);
    }
    
    .stTabs [data-baseweb="tab"] {
        border-radius: 12px;
        color: rgba(255, 255, 255, 0.6);
        font-weight: 500;
        padding: 10px 24px;
        transition: all 0.3s ease;
    }
    
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
        color: white !important;
        border-radius: 12px;
    }

    .stTabs [data-baseweb="tab-border"] {
        display: none;
    }

    .stTabs [data-baseweb="tab-highlight"] {
        display: none;
    }

    /* Hero header */
    .hero-header {
        text-align: center;
        padding: 20px 0 10px 0;
    }
    
    .hero-header h1 {
        font-size: 2.2rem;
        font-weight: 700;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 50%, #f093fb 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 4px;
    }
    
    .hero-subtitle {
        color: rgba(255, 255, 255, 0.5);
        font-size: 0.95rem;
        font-weight: 300;
    }
    
    /* Chat container */
    .chat-container {
        background: rgba(255, 255, 255, 0.03);
        border: 1px solid rgba(255, 255, 255, 0.06);
        border-radius: 20px;
        padding: 20px;
        margin-top: 10px;
    }
    
    /* Chat messages styling */
    .stChatMessage {
        background: rgba(255, 255, 255, 0.04) !important;
        border: 1px solid rgba(255, 255, 255, 0.06) !important;
        border-radius: 16px !important;
        padding: 12px 16px !important;
        margin-bottom: 10px !important;
    }
    
    /* Chat input */
    .stChatInput > div {
        background: rgba(255, 255, 255, 0.06) !important;
        border: 1px solid rgba(255, 255, 255, 0.1) !important;
        border-radius: 16px !important;
    }
    
    .stChatInput input {
        color: white !important;
    }
    
    .stChatInput input::placeholder {
        color: rgba(255, 255, 255, 0.4) !important;
    }

    /* Welcome card */
    .welcome-card {
        background: linear-gradient(135deg, rgba(102, 126, 234, 0.15) 0%, rgba(118, 75, 162, 0.15) 100%);
        border: 1px solid rgba(102, 126, 234, 0.2);
        border-radius: 20px;
        padding: 28px;
        margin: 16px 0;
        text-align: center;
    }
    
    .welcome-card h3 {
        color: white;
        font-weight: 600;
        margin-bottom: 8px;
    }
    
    .welcome-card p {
        color: rgba(255, 255, 255, 0.6);
        font-size: 0.9rem;
        line-height: 1.6;
    }
    
    /* Feature chips */
    .feature-chips {
        display: flex;
        gap: 8px;
        justify-content: center;
        flex-wrap: wrap;
        margin-top: 16px;
    }
    
    .chip {
        background: rgba(255, 255, 255, 0.08);
        border: 1px solid rgba(255, 255, 255, 0.1);
        color: rgba(255, 255, 255, 0.7);
        padding: 6px 14px;
        border-radius: 20px;
        font-size: 0.8rem;
        font-weight: 400;
    }

    /* Admin section */
    .admin-header {
        background: linear-gradient(135deg, rgba(255, 165, 0, 0.12) 0%, rgba(255, 69, 0, 0.12) 100%);
        border: 1px solid rgba(255, 165, 0, 0.2);
        border-radius: 16px;
        padding: 16px 20px;
        margin-bottom: 20px;
    }
    
    .admin-header h3 {
        color: #ffa500;
        font-weight: 600;
        margin: 0;
    }
    
    .admin-header p {
        color: rgba(255, 255, 255, 0.5);
        font-size: 0.85rem;
        margin: 4px 0 0 0;
    }
    
    /* Metric cards */
    [data-testid="stMetric"] {
        background: rgba(255, 255, 255, 0.05);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 16px;
        padding: 16px;
    }
    
    [data-testid="stMetricLabel"] {
        color: rgba(255, 255, 255, 0.5) !important;
    }
    
    [data-testid="stMetricValue"] {
        color: white !important;
        font-weight: 600 !important;
    }
    
    /* Dataframe styling */
    .stDataFrame {
        border-radius: 12px;
        overflow: hidden;
    }
    
    /* Divider */
    hr {
        border-color: rgba(255, 255, 255, 0.06) !important;
    }
    
    /* Spinner */
    .stSpinner > div {
        border-top-color: #667eea !important;
    }

    /* Status indicator */
    .status-online {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        background: rgba(50, 205, 50, 0.12);
        border: 1px solid rgba(50, 205, 50, 0.25);
        color: #32cd32;
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 0.75rem;
        font-weight: 500;
    }
    
    .status-dot {
        width: 6px;
        height: 6px;
        background: #32cd32;
        border-radius: 50%;
        display: inline-block;
        animation: pulse 2s infinite;
    }
    
    @keyframes pulse {
        0%, 100% { opacity: 1; }
        50% { opacity: 0.4; }
    }
</style>
""", unsafe_allow_html=True)


# ========== FUNGSI DATABASE ==========
def load_data(query):
    conn = sqlite3.connect("restaurant.db")
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df


# ========== HEADER ==========
st.markdown("""
<div class="hero-header">
    <h1>Resto AI</h1>
    <p class="hero-subtitle">Reservasi cerdas dengan asisten virtual</p>
</div>
""", unsafe_allow_html=True)


# ========== TABS ==========
tab_chat, tab_admin = st.tabs(["💬 Reservasi", "🔐 Admin Dashboard"])


# ========== TAB 1: CHAT RESERVASI (USER FACING) ==========
with tab_chat:
    
    # Welcome card (hanya tampil jika belum ada chat)
    if "messages" not in st.session_state:
        st.session_state.messages = []
        st.session_state.messages.append({
            "role": "assistant",
            "content": "Halo! Selamat datang di **Resto AI** 👋\n\nSaya asisten virtual yang siap membantu Anda. Silakan tanyakan apa saja tentang menu atau lakukan reservasi meja!"
        })

    # Status online indicator
    st.markdown("""
    <div style="text-align: center; margin-bottom: 12px;">
        <span class="status-online">
            <span class="status-dot"></span>
            Asisten Online
        </span>
    </div>
    """, unsafe_allow_html=True)
    
    # Feature chips (hanya tampil jika baru mulai)
    if len(st.session_state.messages) <= 1:
        st.markdown("""
        <div class="welcome-card">
            <h3>Apa yang bisa saya bantu?</h3>
            <p>Saya dapat membantu Anda melihat menu, mengecek ketersediaan meja, dan melakukan reservasi secara otomatis.</p>
            <div class="feature-chips">
                <span class="chip">📋 Lihat Menu</span>
                <span class="chip">🪑 Cek Meja Kosong</span>
                <span class="chip">📝 Reservasi Meja</span>
                <span class="chip">💰 Harga Menu</span>
            </div>
        </div>
        """, unsafe_allow_html=True)

    # Tampilkan riwayat chat
    AVATAR_BOT = "🍽️"
    AVATAR_USER = "🧑"
    
    for message in st.session_state.messages:
        avatar = AVATAR_BOT if message["role"] == "assistant" else AVATAR_USER
        with st.chat_message(message["role"], avatar=avatar):
            st.markdown(message["content"])

    # Inisialisasi agent
    if "agent" not in st.session_state or st.session_state.agent is None:
        try:
            st.session_state.agent = get_sql_agent()
        except Exception as e:
            st.error(f"Gagal menginisialisasi chatbot: {e}")
            st.session_state.agent = None

    # Input chat
    if prompt := st.chat_input("Ketik pesan Anda di sini... 💬"):
        st.session_state.messages.append({"role": "user", "content": prompt})

        if st.session_state.agent:
            response = chat_with_agent(prompt, st.session_state.agent)
        else:
            response = "Maaf, sistem chatbot sedang tidak tersedia. Silakan coba beberapa saat lagi."

        st.session_state.messages.append({"role": "assistant", "content": response})
        st.rerun()


# ========== TAB 2: ADMIN DASHBOARD ==========
with tab_admin:
    
    st.markdown("""
    <div class="admin-header">
        <h3>🔐 Admin Dashboard</h3>
        <p>Kelola dan pantau data restoran Anda</p>
    </div>
    """, unsafe_allow_html=True)
    
    try:
        tables_df = load_data("SELECT * FROM tables")
        reservations_df = load_data("SELECT * FROM reservations")
        menu_df = load_data("SELECT * FROM menu")

        # Metrik
        available_tables = len(tables_df[tables_df['status'] == 'available'])
        total_reservations = len(reservations_df)
        pending_reservations = len(reservations_df[reservations_df['status'] == 'pending'])
        total_menu = len(menu_df)

        col1, col2, col3, col4 = st.columns(4)
        col1.metric("🪑 Meja Tersedia", f"{available_tables}/{len(tables_df)}")
        col2.metric("📋 Total Reservasi", total_reservations)
        col3.metric("⏳ Menunggu", pending_reservations)
        col4.metric("🍽️ Item Menu", total_menu)

        st.markdown("---")
        
        # Sub-tabs untuk data admin
        admin_tab1, admin_tab2, admin_tab3 = st.tabs(["📋 Reservasi", "🪑 Meja", "🍽️ Menu"])
        
        with admin_tab1:
            st.subheader("Daftar Reservasi")
            if not reservations_df.empty:
                st.dataframe(reservations_df, width="stretch", hide_index=True)
            else:
                st.info("Belum ada reservasi.")
                
        with admin_tab2:
            st.subheader("Status Meja")
            st.dataframe(tables_df, width="stretch", hide_index=True)
            
        with admin_tab3:
            st.subheader("Daftar Menu")
            st.dataframe(menu_df, width="stretch", hide_index=True)
            
    except Exception as e:
        st.error(f"Gagal memuat data. Pastikan database sudah diinisialisasi. Error: {e}")
