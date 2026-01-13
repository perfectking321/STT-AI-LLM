import sounddevice as sd
import numpy as np
from scipy.io.wavfile import write, read as read_wav
import whisper
import pyttsx3
import ollama
import os
import time
import subprocess
import tempfile
from gtts import gTTS

class VoiceAssistant:
    def __init__(self, model_name="tinyllama", whisper_model="base"):
        """
        Initialize the Voice Assistant
        
        Args:
            model_name: Ollama model to use (tinyllama, phi, mistral, etc.)
            whisper_model: Whisper model size (tiny, base, small, medium, large)
        """
        print("🚀 Initializing Voice Assistant...")
        
        # Audio settings
        self.sample_rate = 16000  # 16kHz for Whisper
        self.channels = 1  # Mono audio
        
        # Initialize Text-to-Speech engine
        print("📢 Loading Text-to-Speech engine...")
        self.tts_engine = pyttsx3.init()
        self.tts_engine.setProperty('rate', 150)  # Speaking speed
        self.tts_engine.setProperty('volume', 0.9)  # Volume
        
        # Initialize Whisper for Speech-to-Text
        print(f"🎤 Loading Whisper model: {whisper_model}...")
        self.whisper_model = whisper.load_model(whisper_model)
        
        # Set Ollama model
        self.llm_model = model_name
        print(f"🤖 Using LLM model: {model_name}")
        
        # Check if Ollama model exists
        try:
            ollama.show(model_name)
            print(f"✅ Model '{model_name}' is ready!")
        except:
            print(f"⚠️  Model '{model_name}' not found!")
            print(f"   Please run: ollama pull {model_name}")
            raise Exception(f"Model {model_name} not available")
        
        print("\n✨ Voice Assistant Ready!\n")
    
    def record_audio(self, duration=5):
        """
        Record audio from microphone
        
        Args:
            duration: Recording duration in seconds
        
        Returns:
            numpy array of audio data
        """
        print(f"🎙️  Recording for {duration} seconds... Speak now!")
        
        # Record audio
        recording = sd.rec(
            int(duration * self.sample_rate),
            samplerate=self.sample_rate,
            channels=self.channels,
            dtype='float32'
        )
        sd.wait()  # Wait until recording is finished
        
        print("✅ Recording complete!")
        return recording
    
    def speech_to_text(self, audio_data):
        """
        Convert speech to text using Whisper
        
        Args:
            audio_data: numpy array of audio
        
        Returns:
            Transcribed text
        """
        print("🔄 Converting speech to text...")
        
        # Save audio temporarily for Whisper
        temp_file = "temp_audio.wav"
        write(temp_file, self.sample_rate, audio_data)
        
        # Transcribe using Whisper
        result = self.whisper_model.transcribe(temp_file)
        transcribed_text = result["text"].strip()
        
        # Clean up temp file
        if os.path.exists(temp_file):
            os.remove(temp_file)
        
        print(f"📝 You said: '{transcribed_text}'")
        return transcribed_text
    
    def get_llm_response(self, user_text):
        """
        Get response from local LLM using Ollama
        
        Args:
            user_text: User's input text
        
        Returns:
            LLM response text
        """
        print("🤔 Thinking...")
        
        try:
            # Send text to Ollama
            response = ollama.chat(
                model=self.llm_model,
                messages=[
                    {
                        'role': 'user',
                        'content': user_text
                    }
                ]
            )
            
            llm_response = response['message']['content']
            print(f"💡 AI Response: '{llm_response}'")
            return llm_response
            
        except Exception as e:
            error_msg = f"Error communicating with LLM: {e}"
            print(f"❌ {error_msg}")
            return "Sorry, I encountered an error processing your request."
    
    def text_to_speech(self, text):
        """
        Convert text to speech and play it
        
        Args:
            text: Text to speak
        """
        print("🔊 Speaking response...")
        
        try:
            # Create temporary MP3 file for gTTS
            temp_audio = tempfile.NamedTemporaryFile(suffix='.mp3', delete=False)
            temp_audio_path = temp_audio.name
            temp_audio.close()
            
            # Generate speech with Google TTS (high quality, natural voice)
            tts = gTTS(text=text, lang='en', slow=False)
            tts.save(temp_audio_path)
            
            # Convert MP3 to WAV for sounddevice playback
            temp_wav = tempfile.NamedTemporaryFile(suffix='.wav', delete=False)
            temp_wav_path = temp_wav.name
            temp_wav.close()
            
            # Use ffmpeg to convert MP3 to WAV
            subprocess.run(
                ['ffmpeg', '-i', temp_audio_path, '-acodec', 'pcm_s16le', '-ar', '44100', temp_wav_path, '-y'],
                check=True,
                capture_output=True
            )
            
            # Read and play the WAV file
            sample_rate, audio_data = read_wav(temp_wav_path)
            sd.play(audio_data, sample_rate)
            sd.wait()  # Wait until playback is finished
            
            # Clean up
            os.unlink(temp_audio_path)
            os.unlink(temp_wav_path)
            
        except Exception as e:
            print(f"⚠️  gTTS error: {e}")
            print("Falling back to espeak-ng...")
            try:
                # Fallback to espeak-ng (local, offline)
                temp_wav = tempfile.NamedTemporaryFile(suffix='.wav', delete=False)
                temp_wav_path = temp_wav.name
                temp_wav.close()
                
                subprocess.run(
                    ['espeak-ng', '-w', temp_wav_path, text],
                    check=True,
                    capture_output=True
                )
                
                sample_rate, audio_data = read_wav(temp_wav_path)
                sd.play(audio_data, sample_rate)
                sd.wait()
                
                os.unlink(temp_wav_path)
                
            except Exception as e2:
                print(f"❌ All TTS methods failed: {e2}")
        
        print("✅ Finished speaking!")
    
    def run_conversation(self, duration=5):
        """
        Run a single conversation cycle
        
        Args:
            duration: Audio recording duration
        """
        print("\n" + "="*60)
        print("STARTING NEW CONVERSATION")
        print("="*60)
        
        # Step 1: Record audio
        audio_data = self.record_audio(duration)
        
        # Step 2: Speech to Text
        user_text = self.speech_to_text(audio_data)
        
        if not user_text or user_text.lower() in ['', ' ']:
            print("⚠️  No speech detected. Please try again.")
            return
        
        # Step 3: Get LLM response
        llm_response = self.get_llm_response(user_text)
        
        # Step 4: Text to Speech
        self.text_to_speech(llm_response)
        
        print("\n" + "="*60)
        print("CONVERSATION COMPLETE")
        print("="*60 + "\n")


def main():
    """Main function to run the voice assistant"""
    
    print("""
╔═══════════════════════════════════════════════════════════╗
║           VOICE AI ASSISTANT - FULL PIPELINE             ║
║         Speech-to-Text → LLM → Text-to-Speech           ║
╚═══════════════════════════════════════════════════════════╝
    """)
    
    # Initialize the assistant
    try:
        # Change model_name to use different models: tinyllama, phi, mistral, etc.
        # Change whisper_model for better accuracy: tiny, base, small, medium, large
        assistant = VoiceAssistant(
            model_name="phi",  # Change this to your preferred model
            whisper_model="base"      # Change for better/faster transcription
        )
    except Exception as e:
        print(f"\n❌ Failed to initialize: {e}")
        print("\nMake sure:")
        print("1. Ollama is installed and running")
        print("2. You have pulled a model: ollama pull tinyllama")
        return
    
    # Main conversation loop
    while True:
        print("\n" + "─"*60)
        print("Press ENTER to start recording (or type 'quit' to exit)")
        user_input = input("→ ")
        
        if user_input.lower() in ['quit', 'exit', 'q']:
            print("\n👋 Goodbye!")
            break
        
        try:
            # Run one conversation cycle
            assistant.run_conversation(duration=5)
        except KeyboardInterrupt:
            print("\n\n👋 Interrupted! Goodbye!")
            break
        except Exception as e:
            print(f"\n❌ Error: {e}")
            print("Continuing to next conversation...")


if __name__ == "__main__":
    main()
