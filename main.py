import streamlit as st
import googleapiclient.discovery
import yt_dlp
import os
from io import BytesIO

# 🔑 Sua chave da API do YouTube
YOUTUBE_API_KEY = "AIzaSyCgVJBwukJ4eaDTa3yxCSwYVf22VRVF1lU"

def search_youtube(query):
    """Busca vídeos no YouTube."""
    youtube = googleapiclient.discovery.build("youtube", "v3", developerKey=YOUTUBE_API_KEY)
    request = youtube.search().list(
        q=query,
        part="snippet",
        type="video",
        maxResults=10
    )
    response = request.execute()

    videos = []
    for item in response.get("items", []):
        videos.append({
            "title": item["snippet"]["title"],
            "video_id": item["id"]["videoId"],
            "thumbnail": item["snippet"]["thumbnails"]["high"]["url"],
            "channel": item["snippet"]["channelTitle"]
        })
    return videos

def download_audio(video_url):
    """Baixa e converte o vídeo do YouTube para MP3 em memória."""
    ydl_opts = {
        "format": "bestaudio/best",
        "outtmpl": "%(title)s.%(ext)s",  # nome do arquivo temporário
        "noplaylist": True,
        "postprocessors": [{
            "key": "FFmpegExtractAudio",
            "preferredcodec": "mp3",
            "preferredquality": "320",
        }],
    }

    buffer = BytesIO()

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(video_url, download=True)
        # Aqui pegamos o nome do arquivo final (já convertido para mp3)
        filename = ydl.prepare_filename(info)
        filename = os.path.splitext(filename)[0] + ".mp3"

    # Lê o arquivo final
    with open(filename, "rb") as f:
        buffer.write(f.read())

    buffer.seek(0)
    os.remove(filename)  # apaga arquivo temporário
    return buffer, info.get("title", "audio")

# --- APP STREAMLIT ---
st.title("🎵 YouTube → MP3 Converter")

query = st.text_input("Digite sua busca no YouTube:")

if query:
    results = search_youtube(query)

    for video in results:
        col1, col2 = st.columns([1, 3])

        with col1:
            st.image(video["thumbnail"], use_column_width=True)

        with col2:
            st.subheader(video["title"])
            st.caption(f"Canal: {video['channel']}")

            url = f"https://www.youtube.com/watch?v={video['video_id']}"

            if st.button(f"Baixar MP3 - {video['video_id']}", key=video["video_id"]):
                with st.spinner("🎶 Convertendo para MP3..."):
                    mp3_buffer, title = download_audio(url)

                    st.success("✅ Conversão concluída!")
                    st.download_button(
                        label=f"⬇️ Baixar {title}.mp3",
                        data=mp3_buffer,
                        file_name=f"{title}.mp3",
                        mime="audio/mpeg"
                    )
