# 🎙️ Voice AI Assistant - Complete STT → LLM → TTS Pipeline

A fully functional voice-activated AI assistant that runs **100% locally** (except for TTS voice quality). Speak to your computer, get intelligent responses, and hear them spoken back to you!

## 🌟 Features

- 🎤 **Speech-to-Text (STT)**: Uses OpenAI Whisper for accurate voice recognition
- 🤖 **Local LLM Processing**: Powered by Ollama (phi, mistral, llama, etc.)
- 🔊 **Text-to-Speech (TTS)**: Google TTS for natural voice (with offline fallback)
- 🔒 **Privacy-First**: LLM runs completely on your machine
- 🚀 **Easy to Use**: Just press Enter and speak!

## 📋 Prerequisites

- **Python 3.8+**
- **Microphone** (built-in or USB)
- **Speakers/Headphones**
- **Internet connection** (for initial setup and Google TTS)

## 🔧 Installation

### Step 1: Install System Dependencies

**For Arch Linux (pacman):**
```bash
sudo pacman -S espeak-ng ffmpeg portaudio python-pip
```

**For Ubuntu/Debian (apt):**
```bash
sudo apt-get update
sudo apt-get install espeak-ng ffmpeg portaudio19-dev python3-pip
```

**For macOS (homebrew):**
```bash
brew install espeak-ng ffmpeg portaudio
```

### Step 2: Install Ollama

Visit [https://ollama.com](https://ollama.com) and download the installer for your OS.

**Or use command line:**

**Linux/macOS:**
```bash
curl -fsSL https://ollama.com/install.sh | sh
```

**Windows:**
Download from [https://ollama.com/download](https://ollama.com/download)

### Step 3: Pull an LLM Model

Choose one based on your hardware:

```bash
# Fastest, smallest (637MB) - Good for low-end hardware
ollama pull tinyllama

# Best balance (2.3GB) - Recommended
ollama pull phi

# Best quality (4.1GB) - Requires good hardware
ollama pull mistral
```

### Step 4: Create Python Virtual Environment

```bash
# Navigate to project directory
cd "HACK SPEECH TO TEXT"

# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate  # Linux/macOS
# OR
venv\Scripts\activate  # Windows
```

### Step 5: Install Python Dependencies

```bash
pip install openai-whisper sounddevice scipy pyttsx3 ollama numpy gTTS
```

## 🚀 Usage

### Start the Voice Assistant

```bash
# Make sure you're in the project directory with venv activated
source venv/bin/activate  # if not already activated
python voice_assistant.py
```

### How to Use

1. **Press Enter** when prompted
2. **Speak clearly** into your microphone (default: 5 seconds)
3. Wait for the AI to:
   - Convert your speech to text (Whisper)
   - Process with LLM (Ollama)
   - Speak the response (gTTS)
4. **Repeat** or type `quit` to exit

### Example Conversation

```
Press ENTER to start recording (or type 'quit' to exit)
→ [Press Enter]

🎙️  Recording for 5 seconds... Speak now!
✅ Recording complete!
📝 You said: 'What is Python?'
🤔 Thinking...
💡 AI Response: 'Python is a high-level programming language...'
🔊 Speaking response...
✅ Finished speaking!
```

## ⚙️ Configuration

### Change LLM Model

Edit `voice_assistant.py` line ~204:

```python
assistant = VoiceAssistant(
    model_name="phi",        # Change to: tinyllama, mistral, llama3.2
    whisper_model="base"
)
```

### Change Whisper Model

For better accuracy (uses more RAM):

```python
assistant = VoiceAssistant(
    model_name="phi",
    whisper_model="small"    # Options: tiny, base, small, medium, large
)
```

| Whisper Model | Size | RAM | Accuracy |
|--------------|------|-----|----------|
| tiny | 39MB | ~1GB | Good |
| base | 74MB | ~1GB | Better |
| small | 244MB | ~2GB | Good |
| medium | 769MB | ~5GB | Very Good |
| large | 1550MB | ~10GB | Best |

### Change Recording Duration

Edit `voice_assistant.py` line ~221:

```python
assistant.run_conversation(duration=10)  # Change from 5 to 10 seconds
```

### Use Offline TTS (No Internet)

If you prefer offline TTS (robotic voice), edit the `text_to_speech` method to skip gTTS and use espeak-ng directly.

## 🐛 Troubleshooting

### No audio output / Can't hear TTS

**Check your speakers:**
```bash
pactl list sinks short  # Linux
# Make sure your speakers are set as default
```

**Test audio:**
```bash
espeak-ng "Test" -w /tmp/test.wav && paplay /tmp/test.wav
```

### "Model not found" error

```bash
# List installed models
ollama list

# Pull the model you want
ollama pull phi
```

### Microphone not working

```bash
# List audio devices
python -c "import sounddevice as sd; print(sd.query_devices())"

# Test recording
python -c "import sounddevice as sd; import numpy as np; print('Recording...'); rec = sd.rec(int(3*16000), samplerate=16000, channels=1); sd.wait(); print('Done!')"
```

### Whisper model download fails

Whisper models download automatically on first run. If it fails:
- Check internet connection
- Clear cache: `rm -rf ~/.cache/whisper/`
- Run again

### gTTS not working (no internet)

The system will automatically fallback to espeak-ng (offline) if gTTS fails.

## 📊 Hardware Requirements

| Component | Minimum | Recommended |
|-----------|---------|-------------|
| RAM | 4GB | 8GB+ |
| CPU | Dual-core | Quad-core+ |
| Storage | 2GB free | 5GB+ free |
| GPU | None | NVIDIA GPU (optional, speeds up Whisper) |

## 🎯 Model Recommendations

| Your Hardware | Best LLM | Whisper Model |
|--------------|----------|---------------|
| 4GB RAM | tinyllama | tiny or base |
| 8GB RAM | phi | base or small |
| 16GB+ RAM | mistral | small or medium |

## 🔐 Privacy & Security

- ✅ **LLM runs locally**: Your conversations never leave your computer
- ✅ **Whisper runs locally**: Speech recognition is offline
- ⚠️ **gTTS requires internet**: Voice synthesis uses Google's API (can fallback to offline espeak-ng)

## 📚 Tech Stack

| Component | Library | Purpose |
|-----------|---------|---------|
| Speech-to-Text | OpenAI Whisper | Convert voice to text |
| LLM | Ollama | Process and generate responses |
| Text-to-Speech | gTTS + espeak-ng | Convert text to voice |
| Audio I/O | sounddevice | Record & play audio |
| Audio Processing | scipy, ffmpeg | Process audio files |

## 🤝 Contributing

Feel free to:
- Report bugs
- Suggest features
- Submit pull requests
- Improve documentation

## 📝 License

This project is open source and available under the MIT License.

## 🎓 Learn More

- **Whisper**: [https://github.com/openai/whisper](https://github.com/openai/whisper)
- **Ollama**: [https://ollama.com](https://ollama.com)
- **gTTS**: [https://gtts.readthedocs.io](https://gtts.readthedocs.io)

## 🚀 Next Steps

Want to enhance your assistant? Try:
- Add wake word detection ("Hey Assistant")
- Implement continuous listening
- Add camera for vision (Qwen2-VL)
- Create a web interface
- Add function calling (calculator, weather, etc.)
- Multi-language support

---

**Made with ❤️ for the local AI community**
