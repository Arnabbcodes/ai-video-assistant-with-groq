
from dotenv import load_dotenv
import os
import traceback

# Load environment variables before importing project modules
load_dotenv()

# Check Groq API configuration
if not os.getenv("GROQ_API_KEY"):
    raise ValueError("GROQ_API_KEY is missing from your .env file!")

from utils.audio_processor import process_input
from core.transcriber import transcribe_all
from core.summarize import summarize, generate_title
from core.extractor import (
    extract_action_items,
    extract_key_decisions,
    extract_questions
)


def main():

    source = "https://www.youtube.com/watch?v=_Q-e_nczWqM&t=223s"
    language = "english"  # english = Whisper, hinglish = Sarvam

    try:
        # STEP 1: Process video/audio
        print("\n" + "=" * 60)
        print("🎬 PROCESSING VIDEO")
        print("=" * 60)

        chunks = process_input(source)

        # STEP 2: Transcription
        print("\n🎙️ TRANSCRIBING AUDIO...")

        transcript = transcribe_all(chunks, language=language)

        if not transcript or not transcript.strip():
            raise ValueError("Transcription returned empty text.")

        print("\n" + "=" * 60)
        print("📝 TRANSCRIPT")
        print("=" * 60)
        print(transcript[:500] + "..." if len(transcript) > 500 else transcript)

        # STEP 3: Generate title using Groq
        print("\n🤖 GENERATING TITLE USING GROQ...")

        title = generate_title(transcript)

        print("\n" + "=" * 60)
        print(f"📌 TITLE: {title}")
        print("=" * 60)

        # STEP 4: Generate summary using Groq
        print("\n🤖 GENERATING SUMMARY USING GROQ...")

        summary = summarize(transcript)

        print("\n📋 SUMMARY")
        print("-" * 60)
        print(summary)

        # STEP 5: Extract action items
        print("\n🤖 EXTRACTING ACTION ITEMS...")

        action_items = extract_action_items(transcript)

        print("\n" + "=" * 60)
        print("✅ ACTION ITEMS")
        print("=" * 60)
        print(action_items)

        # STEP 6: Extract key decisions
        print("\n🤖 EXTRACTING KEY DECISIONS...")

        decisions = extract_key_decisions(transcript)

        print("\n" + "=" * 60)
        print("🔑 KEY DECISIONS")
        print("=" * 60)
        print(decisions)

        # STEP 7: Extract open questions
        print("\n🤖 EXTRACTING OPEN QUESTIONS...")

        questions = extract_questions(transcript)

        print("\n" + "=" * 60)
        print("❓ OPEN QUESTIONS")
        print("=" * 60)
        print(questions)

        # SUCCESS
        print("\n" + "=" * 60)
        print("🎉 AI VIDEO ASSISTANT TEST COMPLETED SUCCESSFULLY!")
        print("=" * 60)

    except Exception as e:
        print("\n" + "=" * 60)
        print("❌ ERROR OCCURRED")
        print("=" * 60)
        print(f"Error: {e}")
        traceback.print_exc()

if __name__ == "__main__":
    main()
    