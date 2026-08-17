import speech_recognition as sr
import pyttsx3

print("Testing Voice System...")
print("="*50)

# Test Text-to-Speech
print("\n1. Testing Text-to-Speech (TTS)...")
engine = pyttsx3.init()
engine.setProperty('rate', 150)
engine.setProperty('volume', 1.0)

print("   Speaking: 'Hello, this is a test'")
engine.say("Hello, this is a test")
engine.runAndWait()
print("   ✅ TTS working")

# Test Speech Recognition
print("\n2. Testing Speech Recognition...")
print("   Please say something into your microphone...")

recognizer = sr.Recognizer()

try:
    with sr.Microphone() as source:
        print("   [Listening for 5 seconds...]")
        recognizer.adjust_for_ambient_noise(source, duration=1)
        audio = recognizer.listen(source, timeout=5, phrase_time_limit=5)
        
        print("   [Processing...]")
        text = recognizer.recognize_google(audio)
        print(f"   You said: '{text}'")
        print("   ✅ Speech Recognition working")
        
        # Speak back what was heard
        engine.say(f"I heard you say: {text}")
        engine.runAndWait()
        
except sr.WaitTimeoutError:
    print("   ❌ No speech detected. Check your microphone.")
except sr.UnknownValueError:
    print("   ❌ Could not understand audio. Speak louder/clearer.")
except sr.RequestError as e:
    print(f"   ❌ Speech recognition error: {e}")
except Exception as e:
    print(f"   ❌ Microphone error: {e}")
    print("   Make sure your microphone is connected and enabled.")

print("\n" + "="*50)
print("Voice test complete!")
