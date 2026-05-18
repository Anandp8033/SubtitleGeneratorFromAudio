import argparse
from datetime import timedelta
from pathlib import Path
from typing import Dict, List, Optional

ROOT_DIR = Path(__file__).resolve().parent.parent
AUDIO_DIR = ROOT_DIR / "Audio"
OUTPUT_DIR = ROOT_DIR / "subtitles"
TARGET_LANGS = ["fr", "es", "de" , "en"]


def get_default_audio_path() -> Path:
    if not AUDIO_DIR.exists():
        raise FileNotFoundError(f"Audio folder not found: {AUDIO_DIR}")

    for ext in ("*.mp3", "*.wav", "*.m4a", "*.flac"):
        files = sorted(AUDIO_DIR.glob(ext))
        if files:
            return files[0]

    raise FileNotFoundError(
        f"No audio file found in {AUDIO_DIR}. Place an audio file there or pass --audio-file."
    )


def resolve_audio_path(audio_file_path: Optional[str] = None) -> Path:
    if not audio_file_path:
        return get_default_audio_path()

    audio_path = Path(audio_file_path)
    if audio_path.is_absolute():
        if audio_path.exists():
            return audio_path
        raise FileNotFoundError(f"Audio file not found: {audio_path}")

    candidates = [
        ROOT_DIR / audio_path,
        AUDIO_DIR / audio_path.name,
        AUDIO_DIR / audio_path,
    ]
    for candidate in candidates:
        if candidate.exists():
            return candidate

    raise FileNotFoundError(
        f"Audio file not found: {audio_file_path}. Checked {candidates}"
    )


def format_timestamp(milliseconds: int) -> str:
    total_seconds = milliseconds / 1000
    hours = int(total_seconds // 3600)
    minutes = int((total_seconds % 3600) // 60)
    seconds = int(total_seconds % 60)
    millis = int(milliseconds % 1000)
    return f"{hours:02}:{minutes:02}:{seconds:02}.{millis:03}"


def write_vtt(segments: List[Dict], output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as f:
        f.write("WEBVTT\n\n")
        for segment in segments:
            f.write(f"{format_timestamp(segment['start_ms'])} --> {format_timestamp(segment['end_ms'])}\n")
            f.write(segment["text"].strip() + "\n\n")


def get_device() -> str:
    try:
        import torch

        return "cuda" if torch.cuda.is_available() else "cpu"
    except ImportError:
        return "cpu"


def transcribe_audio(audio_path: str, source_lang: str = "en", use_faster_whisper: bool = True) -> List[Dict]:
    if use_faster_whisper:
        try:
            from faster_whisper import WhisperModel

            device = get_device()
            compute_type = "int8" if device == "cpu" else "float16"
            model = WhisperModel("medium", device=device, compute_type=compute_type)
            segments, _ = model.transcribe(audio_path, language=source_lang, task="transcribe")
            return [
                {
                    "start_ms": int(segment.start * 1000),
                    "end_ms": int(segment.end * 1000),
                    "text": segment.text.strip(),
                }
                for segment in segments
            ]
        except Exception as exc:
            print(f"faster-whisper unavailable or failed: {exc}")
            print("Falling back to openai-whisper.")

    try:
        import whisper

        model = whisper.load_model("medium")
        result = model.transcribe(audio_path, language=source_lang)
        return [
            {
                "start_ms": int(segment["start"] * 1000),
                "end_ms": int(segment["end"] * 1000),
                "text": segment["text"].strip(),
            }
            for segment in result.get("segments", [])
        ]
    except Exception as exc:
        raise RuntimeError(f"Unable to transcribe audio: {exc}") from exc


def get_translation_model_name(source_lang: str, target_lang: str) -> str:
    if source_lang == target_lang:
        raise ValueError("Source and target language must be different for translation.")
    if source_lang == "en":
        return f"Helsinki-NLP/opus-mt-en-{target_lang}"
    if target_lang == "en":
        return f"Helsinki-NLP/opus-mt-{source_lang}-en"
    raise ValueError(
        "Non-English to non-English translation is not supported by this script by default."
    )


def translate_texts(texts: List[str], source_lang: str, target_lang: str, batch_size: int = 4) -> List[str]:
    from transformers import AutoModelForSeq2SeqLM, AutoTokenizer

    model_name = get_translation_model_name(source_lang, target_lang)
    device = get_device()
    tokenizer = AutoTokenizer.from_pretrained(model_name)
    model = AutoModelForSeq2SeqLM.from_pretrained(model_name).to(device)

    translations: List[str] = []
    for start in range(0, len(texts), batch_size):
        batch = texts[start : start + batch_size]
        inputs = tokenizer(batch, return_tensors="pt", padding=True, truncation=True, max_length=512)
        inputs = {k: v.to(device) for k, v in inputs.items()}
        outputs = model.generate(**inputs, max_length=512)
        translations.extend(
            tokenizer.batch_decode(outputs, skip_special_tokens=True)
        )
    return translations


def translate_segments(segments: List[Dict], source_lang: str, target_lang: str) -> List[Dict]:
    if source_lang == target_lang:
        return segments
    texts = [segment["text"] for segment in segments]
    translated_texts = translate_texts(texts, source_lang, target_lang)
    return [
        {**segment, "text": translated_texts[idx]}
        for idx, segment in enumerate(segments)
    ]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate local .vtt subtitles from audio.")
    parser.add_argument(
        "--audio-file",
        default=None,
        help="Path to the source audio file. If omitted, the first audio file in Audio/ is used.",
    )
    parser.add_argument("--source-lang", default="en", help="Source language code (default: en).")
    parser.add_argument(
        "--target-langs",
        nargs="+",
        help="Target language codes for translation, e.g. fr es de. Defaults to the internal language list.",
    )
    parser.add_argument(
        "--output-dir",
        default=str(OUTPUT_DIR),
        help="Directory where .vtt files are written.",
    )
    parser.add_argument(
        "--use-faster-whisper",
        action="store_true",
        help="Prefer faster-whisper for transcription when available.",
    )
    return parser.parse_args()


def generate_subtitles(
    audio_file_path: Optional[str] = None,
    source_lang: str = "en",
    target_langs: Optional[List[str]] = None,
    output_dir: Optional[Path] = None,
    use_faster_whisper: bool = True,
) -> List[Path]:
    if target_langs is None:
        target_langs = TARGET_LANGS
    if output_dir is None:
        output_dir = OUTPUT_DIR

    audio_path = resolve_audio_path(audio_file_path)

    segments = transcribe_audio(
        str(audio_path), source_lang=source_lang, use_faster_whisper=use_faster_whisper
    )
    if not segments:
        raise RuntimeError("No transcription segments detected.")

    output_dir.mkdir(parents=True, exist_ok=True)
    generated_files: List[Path] = []
    audio_stem = audio_path.stem
    for target_lang in target_langs:
        translated_segments = translate_segments(segments, source_lang, target_lang)
        output_path = output_dir / f"{audio_stem}_{target_lang}.vtt"
        write_vtt(translated_segments, output_path)
        generated_files.append(output_path)
        print(f"Generated: {output_path}")

    return generated_files


def main() -> None:
    args = parse_args()
    target_langs = args.target_langs or TARGET_LANGS
    output_dir = Path(args.output_dir) if args.output_dir else OUTPUT_DIR

    generate_subtitles(
        audio_file_path=args.audio_file,
        source_lang=args.source_lang,
        target_langs=target_langs,
        output_dir=output_dir,
        use_faster_whisper=args.use_faster_whisper,
    )


if __name__ == "__main__":
    main()
