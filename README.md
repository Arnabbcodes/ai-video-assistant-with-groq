# AI Video Assistant

Turn a YouTube video or uploaded audio/video file into a transcript, a concise
summary, action items, decisions, open questions, and a chat interface for
asking questions about the transcript.

The project provides a Streamlit web app and a command-line runner. It uses
Groq for language-model tasks, Whisper locally for English transcription, and
Sarvam for Hinglish transcription with English translation.

## Features

- Process YouTube URLs or uploaded audio/video files.
- Transcribe English audio locally with Whisper.
- Transcribe Hinglish audio with Sarvam and translate it to English.
- Generate a short title and a combined summary.
- Extract action items, owners, deadlines, key decisions, and open questions.
- Build a local Chroma vector store and ask questions about the transcript.
- Display results in Streamlit and download a Markdown report.

## Requirements

- Python 3.11 or newer.
- FFmpeg installed and available on `PATH` for audio conversion.
- For YouTube downloads, either Deno 2.3+ or Node.js 22+ on `PATH`.
- A Groq API key.
- A Sarvam API key only when using the Hinglish transcription option.

The first run may download the Whisper model and the sentence-transformer
embedding model.

## Setup

Run commands from the project root.

### Windows PowerShell

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### macOS or Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Install FFmpeg separately using your operating system's package manager or the
official FFmpeg download, then verify that `ffmpeg` is on `PATH`.

For YouTube input, install Deno 2.3+ or Node.js 22+ and verify that `deno` or
`node` is on `PATH`. Local file input does not require either JavaScript
runtime.

## Configuration

Create a `.env` file in the project root. Do not commit this file or put real
API keys in source code.

```dotenv
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=openai/gpt-oss-120b

# Needed only for Hinglish transcription:
SARVAM_API_KEY=your_sarvam_api_key
SARVAM_STT_MODEL=saaras:v2.5

# Optional local Whisper model name; defaults to "small":
WHISPER_MODEL=small
```

| Variable | Required | Default | Used for |
|---|---|---|---|
| `GROQ_API_KEY` | Yes | — | Groq title, summary, extraction, and chat calls |
| `GROQ_MODEL` | No | `openai/gpt-oss-120b` | Title, summary, and extraction calls |
| `WHISPER_MODEL` | No | `small` | Local English transcription |
| `SARVAM_API_KEY` | Hinglish only | — | Sarvam speech-to-text translation requests |
| `SARVAM_STT_MODEL` | No | `saaras:v2.5` | Sarvam transcription model |

The RAG chat client currently specifies `openai/gpt-oss-120b` directly in
`core/rag_engine.py`; changing `GROQ_MODEL` does not change that client.

## Run

### Streamlit web app

```bash
streamlit run app.py
```

Choose **YouTube URL** or **Upload file**, select `english` or `hinglish`, and
click **Analyze video**. The uploader accepts MP4, MKV, MOV, WebM, MP3, WAV, and
M4A files.

The results include the title, summary, action items, key decisions, open
questions, and transcript. The **Chat** tab answers questions using the
transcript, and **Download report** saves the analysis as Markdown.

### Command-line runner

```bash
python main.py
```

Enter a YouTube URL or local file path, then choose `english` or `hinglish`.
The runner prints the generated analysis and opens a terminal chat loop. Use
`exit`, `quit`, or `q` to end the chat.

### Workflow demo

```bash
python test.py
```

`test.py` runs a full sample workflow using a YouTube URL defined in the script.
It downloads media and makes transcription/Groq requests; edit its `source`
and `language` values before running it for another input.

## Processing flow

1. `utils.audio_processor` downloads a YouTube audio track or reads a local
   media file, converts it to mono 16 kHz WAV, and creates 10-minute chunks.
2. `core.transcriber` transcribes each chunk with local Whisper for English.
   For Hinglish, it creates 25-second pieces and sends them to Sarvam for
   English translation and transcription.
3. `core.summarize` splits the transcript into 3,000-character chunks with
   200-character overlap, summarizes the chunks, and combines them. It also
   generates a title of up to eight words.
4. `core.extractor` asks Groq for action items, decisions, and unresolved
   questions.
5. `core.vector_store` creates transcript chunks of 500 characters with
   50-character overlap, embeds them with `all-MiniLM-L6-v2`, and stores them
   in the local `vector_db/` directory.
6. `core.rag_engine` retrieves up to four relevant chunks to answer chat
   questions.

English transcription and embeddings run locally. For Hinglish, audio pieces
are sent to Sarvam. Transcript text is sent to Groq for generation and question
answering.

## Function reference

### `app.py`

| Function | Purpose |
|---|---|
| `as_text(value)` | Formats a string or list/tuple as Markdown, with a fallback when there is no content. |
| `run_pipeline(source, language)` | Runs audio preparation, transcription, title/summary generation, extraction, and RAG setup while showing Streamlit progress. |
| `draw()` *(embedded JavaScript)* | Renders the animated particle-orbit artwork in the app's hero section. |

### `main.py`

| Function | Purpose |
|---|---|
| `run_pipeline(source, language="english")` | Runs the complete analysis pipeline and returns the transcript, title, summary, extracted items, and RAG chain. |

The script's `__main__` block prompts for input and manages the terminal chat
loop.

### `utils/audio_processor.py`

| Function | Purpose |
|---|---|
| `download_youtube_audio(url)` | Downloads the best available YouTube audio and converts it to MP3 using yt-dlp and FFmpeg. Requires Deno or Node.js for YouTube's JavaScript challenge support. |
| `convert_to_wav(input_path)` | Converts a media file to mono, 16 kHz WAV. |
| `chunk_audio(wav_path, chunk_minutes=10)` | Splits a WAV file into numbered chunks. |
| `process_input(source)` | Routes a URL or local file through download/conversion and returns its WAV chunk paths. |

### `core/transcriber.py`

| Function | Purpose |
|---|---|
| `load_model()` | Lazily loads and caches the configured Whisper model. |
| `transcribe_chunk_whisper(chunk_path)` | Transcribes one audio chunk locally with Whisper. |
| `_send_to_sarvam(piece_path)` | Sends one WAV piece to Sarvam and returns its English transcript. |
| `transcribe_chunk_sarvam(chunk_path)` | Splits an audio chunk into 25-second pieces, transcribes/translates them with Sarvam, and joins the results. |
| `transcribe_chunk(chunk_path, language="english")` | Routes a chunk to Whisper or Sarvam according to the selected language. |
| `transcribe_all(chunks, language="english")` | Transcribes and joins all audio chunks. |

### `core/summarize.py`

| Function | Purpose |
|---|---|
| `get_llm()` | Creates the configured Groq chat model and checks for `GROQ_API_KEY`. |
| `split_transcript(transcript)` | Splits transcript text into 3,000-character segments with overlap. |
| `summarize(transcript)` | Summarizes each segment and combines the results into a professional bullet-point summary. |
| `generate_title(transcript)` | Generates a professional meeting title of up to eight words. |

### `core/extractor.py`

| Function | Purpose |
|---|---|
| `get_llm()` | Creates the configured Groq chat model and checks for `GROQ_API_KEY`. |
| `build_chain(system_prompt)` | Builds a prompt-to-Groq-to-string extraction chain. |
| `extract_action_items(transcript)` | Extracts tasks, owners, and mentioned deadlines. |
| `extract_key_decisions(transcript)` | Extracts key decisions from the transcript. |
| `extract_questions(transcript)` | Extracts unresolved questions and topics needing follow-up. |

### `core/vector_store.py`

| Function | Purpose |
|---|---|
| `get_embeddings()` | Creates the local `all-MiniLM-L6-v2` embedding model. |
| `build_vector_store(transcript)` | Splits, embeds, and persists transcript documents in Chroma under `vector_db/`. |
| `load_vector_store()` | Opens the persisted Chroma vector store. |
| `get_retriever(vector_store, k=4)` | Creates a similarity retriever for the supplied vector store. |

### `core/rag_engine.py`

| Function | Purpose |
|---|---|
| `get_llm()` | Creates the Groq model used for RAG answers. |
| `format_docs(docs)` | Joins retrieved document contents into a context string. |
| `build_rag_chain(transcript)` | Builds the vector store and returns a question-answer chain grounded in that transcript. |
| `load_rag_chain()` | Intended to create a question-answer chain from a saved vector store. The current implementation calls `get_retriever()` without its required `vector_store` argument, so this helper needs that call corrected before use. |
| `ask_questions(rag_chain, question)` | Invokes a RAG chain with a question and returns the answer. |

### `test.py`

| Function | Purpose |
|---|---|
| `main()` | Runs the hard-coded sample video through transcription, title/summary generation, and extraction; prints a traceback if the sample run fails. |

## Project layout

```text
.
├── app.py                    # Streamlit interface
├── main.py                   # Interactive command-line runner
├── test.py                   # Hard-coded workflow demo
├── requirements.txt
├── core/
│   ├── extractor.py          # Action items, decisions, and questions
│   ├── rag_engine.py         # Transcript question-answering
│   ├── summarize.py          # Title and summary generation
│   ├── transcriber.py        # Whisper and Sarvam transcription
│   └── vector_store.py       # Chroma and local embeddings
└── utils/
    └── audio_processor.py    # Download, convert, and chunk media
```

Generated audio is stored under `downloads/`; the persistent local vector
index is stored under `vector_db/`.

## Troubleshooting

- **Missing Groq key:** Add `GROQ_API_KEY` to the root `.env` file.
- **Hinglish transcription fails:** Add `SARVAM_API_KEY`; it is not needed for
  English transcription.
- **YouTube JavaScript challenge error:** Install Deno 2.3+ or Node.js 22+ and
  ensure the executable is on `PATH`.
- **Audio conversion error:** Install FFmpeg and ensure `ffmpeg` is on `PATH`.
- **Chroma HTTP-only client error:** This app requires the full `chromadb`
  package for local persistence. Do not install `chromadb-client` alongside
  it in the same environment.

##Note

  -**Currently this takes only an uploaded file and performs all the functions and gives the users their desired results along with a QNA option. YT-DLP is not working because youtube does not allow cloud streamlit to access their information.**
  **THANK YOU**
  
