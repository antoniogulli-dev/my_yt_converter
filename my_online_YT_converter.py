import streamlit as st
import yt_dlp
import os
import glob

# Configurazione Pagina
st.set_page_config(page_title="YT Cloud Converter", page_icon="☁️")

st.title("☁️ YouTube Cloud Downloader")
st.markdown("Scarica i tuoi brani preferiti direttamente dal browser.")

# --- INTERFACCIA ---
url = st.text_input("🔗 Incolla il link YouTube:")

col1, col2 = st.columns(2)
with col1:
    formato = st.radio("Formato?", ["Audio MP3", "Video MP4"])
with col2:
    qualita = st.select_slider("Qualità", options=["Bassa", "Media", "Alta"], value="Media")

# --- LOGICA DI CONVERSIONE ---
if st.button("🚀 AVVIA ELABORAZIONE", use_container_width=True):
    if not url:
        st.error("Inserisci un link!")
    else:
        # Usiamo una cartella temporanea sul server
        temp_dir = "temp_downloads"
        if not os.path.exists(temp_dir):
            os.makedirs(temp_dir)
        
        # Pulizia file vecchi nella cartella temporanea
        for f in glob.glob(f"{temp_dir}/*"):
            os.remove(f)

        with st.status("📥 Elaborazione sul server in corso...") as status:
            bitrate = {"Alta": "320", "Media": "192", "Bassa": "96"}[qualita]
            
            ydl_opts = {
                'nocheckcertificate': True,
                'outtmpl': f'{temp_dir}/%(title)s.%(ext)s',
                'extractor_args': {'youtube': {'player_client': ['android', 'web']}},
                'noplaylist': True, # Per sicurezza sul cloud meglio gestire video singoli
            }

            if formato == "Audio MP3":
                ydl_opts.update({
                    'format': 'bestaudio/best',
                    'postprocessors': [{
                        'key': 'FFmpegExtractAudio',
                        'preferredcodec': 'mp3',
                        'preferredquality': bitrate,
                    }],
                })
            else:
                ydl_opts.update({'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]'})

            try:
                with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                    ydl.download([url])
                
                # Cerchiamo il file appena creato
                downloaded_files = glob.glob(f"{temp_dir}/*")
                if downloaded_files:
                    file_path = downloaded_files[0]
                    file_name = os.path.basename(file_path)

                    # Leggiamo il file in memoria per permettere il download
                    with open(file_path, "rb") as f:
                        btn = st.download_button(
                            label="💾 CLICCA QUI PER SALVARE SUL TUO DISPOSITIVO",
                            data=f,
                            file_name=file_name,
                            mime="audio/mpeg" if formato == "Audio MP3" else "video/mp4",
                            use_container_width=True
                        )
                    
                    status.update(label="✅ Elaborazione completata! Clicca il tasto sotto.", state="complete")
                    st.success(f"Il file '{file_name}' è pronto!")
                
            except Exception as e:
                st.error(f"Errore: {e}")