import subprocess
import time
import os
from pyngrok import ngrok
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def start_app():
    # Cek ngrok authtoken
    authtoken = os.getenv("NGROK_AUTHTOKEN")
    if authtoken and authtoken != "your_ngrok_authtoken_here":
        ngrok.set_auth_token(authtoken)
        print("Ngrok Authtoken diatur.")
    else:
        print("Peringatan: NGROK_AUTHTOKEN tidak disetel di .env. Menggunakan sesi publik terbatas.")

    # Jalankan Streamlit di background
    print("Memulai Streamlit...")
    port = 8501
    import sys
    streamlit_process = subprocess.Popen([sys.executable, "-m", "streamlit", "run", "app.py", "--server.port", str(port)])
    
    # Tunggu beberapa detik agar Streamlit menyala
    time.sleep(3)
    
    # Jalankan Ngrok
    print("Membuka koneksi Ngrok...")
    public_url = ngrok.connect(port).public_url
    
    print(f"\n" + "="*50)
    print(f"Streamlit berjalan di lokal: http://localhost:{port}")
    print(f"Aplikasi dapat diakses secara publik di: {public_url}")
    print(f"="*50 + "\n")
    
    print("Tekan Ctrl+C untuk menghentikan server.")
    
    try:
        # Tahan proses agar tidak keluar
        streamlit_process.wait()
    except KeyboardInterrupt:
        print("\nMenghentikan server...")
        ngrok.kill()
        streamlit_process.kill()
        print("Server dihentikan.")

if __name__ == "__main__":
    start_app()
