import yt_dlp
import os
import shutil
from pydub import AudioSegment
DOWNLOAD_DIR='downloads'
os.makedirs(DOWNLOAD_DIR, exist_ok=True)
def download_youtube_audio(url:str)->str:
    js_runtime = shutil.which("deno")
    runtime_name = "deno"
    if js_runtime is None:
        js_runtime = shutil.which("node")
        runtime_name = "node"
    if js_runtime is None:
        raise RuntimeError(
            "YouTube downloads require Deno 2.3+ or Node.js 22+ for JavaScript challenge support."
        )

    output_path=os.path.join(DOWNLOAD_DIR, '%(title)s.%(ext)s')
    ydl_opts={
        "format": "bestaudio/best",
        "js_runtimes": {runtime_name: {"path": js_runtime}},
        "outtmpl": output_path,
        "postprocessors": [{
            "key": "FFmpegExtractAudio",
            "preferredcodec": "mp3",
            "preferredquality": "192",
        }],
        "quiet": True,
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info=ydl.extract_info(url, download=True)
        filename=os.path.splitext(ydl.prepare_filename(info))[0]+'.mp3'
    return filename

def convert_to_wav(input_path:str)->str:
    """
    Converts an audio file to WAV format with a sample rate of 16000 Hz and mono"""
    output_path=os.path.splitext(input_path)[0]+"_converted.wav"
    audio=AudioSegment.from_file(input_path)
    audio=audio.set_channels(1).set_frame_rate(16000)
    audio.export(output_path, format='wav')
    return output_path

def chunk_audio(wav_path:str, chunk_minutes: int=10)->list:
    audio=AudioSegment.from_wav(wav_path)
    chunk_ms=chunk_minutes*60*1000
    chunks=[]
    for i, start in enumerate(range(0,len(audio),chunk_ms)):
        chunk=audio[start:start+chunk_ms]
        chunk_path=f"{wav_path}_chunk_{i}.wav"
        chunk.export(chunk_path,format="wav")
        chunks.append(chunk_path)
    return chunks
def process_input(source:str)->list:
    if source.startswith(("http://", "https://")):
        print("Detected Youtube URL.Downloading audio...")
        audio_path=download_youtube_audio(source)
        wav_path=convert_to_wav(audio_path)
    else:
        print("Detected local file,Converting to wav....")
        wav_path=convert_to_wav(source)
    print("Chunking audio into segments...")
    chunks=chunk_audio(wav_path)
    print(f"Audio processing complete. Generated {len(chunks)} chunks.")
    return chunks
   



