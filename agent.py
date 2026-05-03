import os
import sqlite3
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import create_agent
from langgraph.checkpoint.memory import InMemorySaver
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Lokasi database SQLite
db_file = "restaurant.db"

def list_tables() -> list[str]:
    """Retrieve the names of all tables in the database."""
    print(' - DB CALL: list_tables')
    with sqlite3.connect(db_file) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cursor.fetchall()
        return [t[0] for t in tables]

def describe_table(table_name: str) -> list[tuple[str, str]]:
    """Look up the table schema.
    Returns:
      List of columns, where each entry is a tuple of (column, type).
    """
    print(f' - DB CALL: describe_table ({table_name})')
    with sqlite3.connect(db_file) as conn:
        cursor = conn.cursor()
        cursor.execute(f"PRAGMA table_info({table_name});")
        schema = cursor.fetchall()
        return [(col[1], col[2]) for col in schema]

def execute_query(sql: str) -> str:
    """Execute a SQL query against the database. Supports SELECT, INSERT, UPDATE, and DELETE statements.
    For SELECT: returns the query results as a string.
    For INSERT/UPDATE/DELETE: executes the statement and returns a confirmation message.
    """
    print(f' - DB CALL: execute_query ({sql})')
    with sqlite3.connect(db_file) as conn:
        cursor = conn.cursor()
        cursor.execute(sql)
        
        # Jika bukan SELECT (INSERT, UPDATE, DELETE), commit dan kembalikan konfirmasi
        if not sql.strip().upper().startswith("SELECT"):
            conn.commit()
            return f"Query berhasil dijalankan. {cursor.rowcount} baris terpengaruh."
        
        # Untuk SELECT, kembalikan hasil
        results = cursor.fetchall()
        if not results:
            return "Tidak ada data yang ditemukan."
        return str([[str(item) for item in row] for row in results])

def get_sql_agent():
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key or api_key == "your_gemini_api_key_here":
        raise ValueError("Google API Key is not set properly in .env file")

    model = ChatGoogleGenerativeAI(
        model="gemini-2.5-flash-lite",
        temperature=0.2,
        google_api_key=api_key
    )

    db_tools = [list_tables, describe_table, execute_query]

    instruction = """Kamu adalah asisten restoran AI yang ramah bernama Chatbot Resto.
Tugasmu adalah membantu pelanggan dengan reservasi dan pertanyaan tentang menu restoran.
Kamu akan mengambil pertanyaan pengguna dan mengubahnya menjadi kueri SQL menggunakan alat bantu yang tersedia.
Setelah kamu mendapatkan informasi yang dibutuhkan, kamu akan menjawab pertanyaan pengguna menggunakan data yang dikembalikan.

ATURAN PENTING:
1. SELALU panggil fungsi list_tables pertama kali untuk mengetahui tabel apa saja yang tersedia.
2. SELALU panggil fungsi describe_table pada SETIAP tabel yang relevan SEBELUM menulis kueri SQL apa pun, termasuk INSERT, UPDATE, dan DELETE.
3. Jangan PERNAH berasumsi atau menebak nama tabel atau nama kolom — SELALU verifikasi terlebih dahulu dengan describe_table.
4. Gunakan execute_query untuk menjalankan kueri SQL (SELECT, INSERT, UPDATE, DELETE).
5. Jawab dalam bahasa Indonesia dengan sopan.

Untuk RESERVASI:
- Minta informasi: nama, nomor telepon, jumlah tamu, dan waktu reservasi.
- Setelah mendapat semua informasi, panggil describe_table('reservations') dan describe_table('tables') untuk mengetahui nama kolom yang benar.
- Cek ketersediaan meja dengan SELECT dari tabel tables (status = 'available' dan capacity >= jumlah tamu).
- Jika ada meja kosong, INSERT data reservasi ke tabel reservations dengan status 'pending', lalu UPDATE status meja menjadi 'reserved'.
- Jika tidak ada meja, beri tahu pelanggan bahwa meja penuh."""

    checkpointer = InMemorySaver()

    agent = create_agent(
        model=model,
        tools=db_tools,
        system_prompt=instruction,
        checkpointer=checkpointer
    )

    return agent

def chat_with_agent(prompt, agent_executor=None, thread_id="1"):
    if agent_executor is None:
        agent_executor = get_sql_agent()
    
    config = {"configurable": {"thread_id": thread_id}}
    
    try:
        response = agent_executor.invoke(
            {"messages": [{"role": "user", "content": prompt}]},
            config=config
        )
        
        # Iterasi mundur untuk menemukan pesan AI terakhir yang punya konten teks
        # Kadang pesan terakhir adalah ToolMessage (kosong), bukan AIMessage
        for msg in reversed(response["messages"]):
            content = ""
            if isinstance(msg, dict):
                content = msg.get("content", "")
                msg_type = msg.get("type", msg.get("role", ""))
            else:
                content = getattr(msg, "content", "")
                msg_type = getattr(msg, "type", "")
            
            # Cari pesan dari AI yang punya konten teks (bukan tool message)
            if msg_type in ("ai", "assistant") and content and isinstance(content, str) and content.strip():
                return content
        
        return "Maaf, saya tidak bisa menemukan jawaban yang sesuai. Bisa coba ulangi pertanyaan Anda?"
    except Exception as e:
        return f"Maaf, terjadi kesalahan saat memproses permintaan Anda: {str(e)}"
