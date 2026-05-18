# Local Subtitle Generator

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)

A powerful Python tool that generates multi-language subtitle files (`.vtt`) from audio using **local AI models** without requiring any API keys or subscriptions. Perfect for content creators, educators, and developers who need offline subtitle generation with automatic translation.

## 🌟 Features

- **Local Speech-to-Text**: Uses `faster-whisper` or `openai-whisper` for accurate audio transcription
- **Automatic Translation**: Leverages Hugging Face translation models for multi-language support
- **Subscription-Free**: Completely offline - no API keys or internet calls required after model download
- **WebVTT Format**: Generates standard `.vtt` subtitle files with precise timestamps
- **Multi-Language Support**: Default support for English, French, Spanish, and German
- **GPU Acceleration**: Automatic CUDA detection for faster processing
- **Flexible Audio Support**: Works with MP3, WAV, M4A, and FLAC formats

## 📋 Requirements

- Python 3.8 or higher
- 8GB+ RAM (16GB+ recommended for faster processing)
- CUDA-capable GPU (optional, but speeds up processing significantly)
- FFmpeg (for `openai-whisper` only)

## 🚀 Quick Start

### 1. Clone or Download the Project

```bash
cd "Python for Subtitle Creation"
```

### 2. Create and Activate Virtual Environment

**Windows (PowerShell):**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
```

**Windows (Command Prompt):**
```cmd
python -m venv .venv
.venv\Scripts\activate.bat
python -m pip install --upgrade pip
```

**macOS/Linux:**
```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Install FFmpeg (if using openai-whisper)

- **Windows**: Download from https://ffmpeg.org/download.html and add to PATH
- **macOS**: `brew install ffmpeg`
- **Linux**: `sudo apt-get install ffmpeg`

## 📁 Project Structure

```
Python for Subtitle Creation/
├── Audio/                          # Place audio files here
├── subtitles/                      # Generated subtitle files
├── src/
│   └── subtitle_generator.py       # Main generator script
├── requirements.txt                # Python dependencies
└── README.md                       # This file
```

## 💻 Usage

### Method 1: Direct Python Import

```python
from src.subtitle_generator import generate_subtitles

# Generate subtitles for Audio/episode.mp3
# Will create subtitle files in subtitles/ folder for all target languages
generate_subtitles("Audio/episode.mp3")
```

### Method 2: Command-Line Interface

```powershell
# Use default audio file from Audio/ folder
python src/subtitle_generator.py

# Specify audio file
python src/subtitle_generator.py --audio-file "Audio/episode.mp3"

# Use faster-whisper if available
python src/subtitle_generator.py --use-faster-whisper
```

## ⚙️ Configuration

Edit `src/subtitle_generator.py` to customize:

- **`TARGET_LANGS`**: List of target languages (default: `["fr", "es", "de", "en"]`)
  - Supports: en, fr, es, de, it, pt, nl, and many more
  
- **Whisper Model Size**: Change `"medium"` to:
  - `"tiny"` - Fastest, lowest quality
  - `"base"` - Balanced speed/quality
  - `"small"` - Good quality
  - `"medium"` - Better quality (default)
  - `"large"` - Best quality, slowest

## 📦 Dependencies

| Package | Purpose |
|---------|---------|
| `faster-whisper` | Fast, optimized speech-to-text |
| `openai-whisper` | Alternative speech-to-text (fallback) |
| `transformers` | Hugging Face models for translation |
| `sentencepiece` | Tokenization for models |
| `torch` | Deep learning framework |
| `numpy` | Numerical computing |

## 🎯 Workflow Example

1. **Prepare**: Place your audio file in `Audio/` folder
   ```
   Audio/podcast-episode-01.mp3
   ```

2. **Generate**: Run the script
   ```powershell
   python src/subtitle_generator.py
   ```

3. **Output**: Find generated subtitles in `subtitles/` folder
   ```
   subtitles/
   ├── podcast-episode-01_en.vtt
   ├── podcast-episode-01_fr.vtt
   ├── podcast-episode-01_es.vtt
   └── podcast-episode-01_de.vtt
   ```

4. **Use**: Add subtitle files to your video player or editor

## 🔍 Troubleshooting

| Issue | Solution |
|-------|----------|
| CUDA not detected | Install GPU drivers; uses CPU fallback automatically |
| Audio file not found | Ensure file is in `Audio/` folder with supported format |
| Memory error | Use smaller Whisper model (`"small"` or `"tiny"`) |
| Slow processing | Enable GPU support or use `faster-whisper` |
| Translation quality | Check supported language pairs; some require English intermediary |

## 📝 Notes

- **First Run**: Initial model downloads may take time (~2-5 minutes depending on model size)
- **Language Pairs**: Translation models support English ↔ Other languages; for other pairs, English acts as intermediary
- **Custom Models**: Edit `src/subtitle_generator.py` to use different Hugging Face translation models
- **Output Format**: All subtitles are in WebVTT format compatible with most video platforms

## 🛠️ Advanced Usage

### Using Custom Translation Models

```python
from src.subtitle_generator import translate_subtitles

# Use a specific Helsinki-NLP model
segments = translate_subtitles(segments, model_name="Helsinki-NLP/opus-mt-en-ja")
```

### Batch Processing

```python
from pathlib import Path
from src.subtitle_generator import generate_subtitles

audio_dir = Path("Audio")
for audio_file in audio_dir.glob("*.mp3"):
    generate_subtitles(str(audio_file))
```

## 📄 Output File Format

Generated `.vtt` files follow the WebVTT standard:

```vtt
WEBVTT

00:00:00.000 --> 00:00:05.000
This is the first subtitle

00:00:05.000 --> 00:00:10.000
This is the second subtitle
```

## 🤝 Contributing

Contributions are welcome! Feel free to fork, modify, and improve this project.

## 📜 License

This project is provided as-is for educational and personal use.

## ⚡ Performance Tips

1. **Use GPU**: Ensures faster processing (5-10x speedup)
2. **Use faster-whisper**: Optimized version of Whisper with better performance
3. **Smaller models for drafts**: Use `"tiny"` or `"base"` for quick previews
4. **Batch processing**: Process multiple files sequentially overnight

## 📧 Support

For issues or questions, refer to:
- [Faster Whisper Documentation](https://github.com/guillaumekln/faster-whisper)
- [OpenAI Whisper GitHub](https://github.com/openai/whisper)
- [Hugging Face Models](https://huggingface.co/models)
