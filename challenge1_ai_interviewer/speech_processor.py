"""Speech-to-text processing module"""
import sounddevice as sd
import numpy as np
import io
import wave
import threading
import queue
from typing import Optional, Callable
from openai import OpenAI
import config

class SpeechProcessor:
    """Handles real-time speech-to-text transcription"""
    
    def __init__(self):
        self.client = OpenAI(api_key=config.OPENAI_API_KEY)
        self.is_listening = False
        self.audio_queue = queue.Queue()
        self.transcription_callback = None
        self.listen_thread = None
        
    def start_listening(self, callback: Callable[[str], None]):
        """Start listening for speech"""
        self.transcription_callback = callback
        self.is_listening = True
        
        # Start audio recording thread
        self.listen_thread = threading.Thread(target=self._listen_loop, daemon=True)
        self.listen_thread.start()
        
        # Start transcription thread
        self.transcribe_thread = threading.Thread(target=self._transcribe_loop, daemon=True)
        self.transcribe_thread.start()
        
        print("🎤 Speech recognition started")
        
    def stop_listening(self):
        """Stop listening for speech"""
        self.is_listening = False
        if self.listen_thread:
            self.listen_thread.join(timeout=2)
        if self.transcribe_thread:
            self.transcribe_thread.join(timeout=2)
        print("🎤 Speech recognition stopped")
        
    def _listen_loop(self):
        """Continuous audio recording loop"""
        chunk_size = int(config.SAMPLE_RATE * config.CHUNK_DURATION)
        
        def audio_callback(indata, frames, time_info, status):
            if status:
                print(f"⚠ Audio status: {status}")
            if self.is_listening:
                self.audio_queue.put(indata.copy())
        
        try:
            with sd.InputStream(
                samplerate=config.SAMPLE_RATE,
                channels=config.CHANNELS,
                callback=audio_callback,
                blocksize=chunk_size
            ):
                while self.is_listening:
                    sd.sleep(100)
        except Exception as e:
            print(f"⚠ Audio recording error: {e}")
            
    def _transcribe_loop(self):
        """Continuous transcription loop"""
        while self.is_listening:
            try:
                # Get audio chunk from queue (with timeout)
                try:
                    audio_data = self.audio_queue.get(timeout=1)
                except queue.Empty:
                    continue
                
                # Check if audio has sufficient energy (not silence)
                if not self._has_speech(audio_data):
                    continue
                
                # Convert to WAV format
                wav_data = self._numpy_to_wav(audio_data)
                
                # Transcribe using OpenAI Whisper
                transcription = self._transcribe_audio(wav_data)
                
                if transcription and self.transcription_callback:
                    self.transcription_callback(transcription)
                    print(f"🗣 Transcribed: {transcription[:50]}...")
                    
            except Exception as e:
                print(f"⚠ Transcription error: {e}")
                
    def _has_speech(self, audio_data: np.ndarray, threshold: float = 0.01) -> bool:
        """Check if audio contains speech (simple energy-based detection)"""
        energy = np.sqrt(np.mean(audio_data ** 2))
        return energy > threshold
        
    def _numpy_to_wav(self, audio_data: np.ndarray) -> bytes:
        """Convert numpy array to WAV bytes"""
        # Normalize to 16-bit PCM
        audio_int16 = (audio_data * 32767).astype(np.int16)
        
        # Create WAV file in memory
        wav_buffer = io.BytesIO()
        with wave.open(wav_buffer, 'wb') as wav_file:
            wav_file.setnchannels(config.CHANNELS)
            wav_file.setsampwidth(2)  # 16-bit
            wav_file.setframerate(config.SAMPLE_RATE)
            wav_file.writeframes(audio_int16.tobytes())
        
        wav_buffer.seek(0)
        return wav_buffer.read()
        
    def _transcribe_audio(self, wav_data: bytes) -> Optional[str]:
        """Transcribe audio using OpenAI Whisper API"""
        try:
            # Create a file-like object
            audio_file = io.BytesIO(wav_data)
            audio_file.name = "audio.wav"
            
            # Call Whisper API
            response = self.client.audio.transcriptions.create(
                model="whisper-1",
                file=audio_file,
                language="en"
            )
            
            return response.text.strip()
            
        except Exception as e:
            print(f"⚠ Whisper API error: {e}")
            return None
            
    def transcribe_once(self, duration: int = 5) -> Optional[str]:
        """Record and transcribe a single utterance"""
        print(f"🎤 Recording for {duration} seconds...")
        
        try:
            # Record audio
            audio_data = sd.rec(
                int(duration * config.SAMPLE_RATE),
                samplerate=config.SAMPLE_RATE,
                channels=config.CHANNELS,
                dtype=np.float32
            )
            sd.wait()
            
            # Convert to WAV
            wav_data = self._numpy_to_wav(audio_data)
            
            # Transcribe
            transcription = self._transcribe_audio(wav_data)
            
            if transcription:
                print(f"🗣 Transcribed: {transcription}")
            
            return transcription
            
        except Exception as e:
            print(f"⚠ Recording error: {e}")
            return None
