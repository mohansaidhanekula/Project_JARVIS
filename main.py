import os
import sys
import argparse
import threading 
import time
from dotenv import load_dotenv
from core.voice import speak, listen
from core.registry import SkillRegistry
from core.engine import JarvisEngine
from gui.app import run_gui as run_gui_app

# Load Env
load_dotenv()

if not os.environ.get("GROQ_API_KEY"):
    print("Error: GROQ_API_KEY not found.")
    sys.exit(1)

def jarvis_loop(pause_event, registry, args, app_context):
    """
    Main loop for NOVA, running in a separate thread.
    """
    # Initialize Engine
    jarvis = JarvisEngine(registry)

    # Wait for GUI to initialize before sending signals
    while 'gui_window' not in app_context:
        time.sleep(0.1)
        
    gui = app_context['gui_window']
    
    # Update sidebar with skills
    gui.update_skills_signal.emit(registry.skills)

    startup_msg = "Yes boss. I am online and ready."
    if args.text:
        gui.update_log_signal.emit(f"[SYSTEM] {startup_msg} (Text Mode)")
    else:
        gui.update_log_signal.emit(f"[SYSTEM] {startup_msg}")
        speak(startup_msg)

    while True:
        if pause_event.is_set():
            time.sleep(0.5)
            continue

        if args.text:
            try:
                # In text mode, we still use console for input, but display on GUI
                user_query = input("YOU: ").lower()
                gui.update_log_signal.emit(f"YOU: {user_query}")
            except EOFError:
                break
        else:
            user_query = listen()
            if user_query and user_query != "none":
                gui.update_log_signal.emit(f"YOU: {user_query}")
            
        if pause_event.is_set():
            continue

        if user_query == "none" or not user_query: continue
        if "quit" in user_query or "exit" in user_query: 
            gui.update_log_signal.emit("[SYSTEM] Shutting down.")
            speak("Shutting down.")
            break
        
        # Wake word / Command filtering Logic
        direct_commands = [
            "open", "volume", "search", "create", "write", "read", "make",
            "who", "what", "when", "where", "how", "why", "thank", "hello",
            "joke", "news", "cpu", "memory", "battery", "system"
        ]
        
        is_direct = any(cmd in user_query for cmd in direct_commands)
        
        if "jarvis" not in user_query and not is_direct:
            continue
            
        clean_query = user_query.replace("jarvis", "").strip()
        
        try:
            gui.update_log_signal.emit(f"[NOVA] Thinking...")
            response = jarvis.run_conversation(clean_query)
            
            if pause_event.is_set():
                continue

            if response:
                gui.update_log_signal.emit(f"[NOVA] {response}")
                if not args.text:
                    speak(response)
        except Exception as e:
            err_msg = f"System error: {e}"
            gui.update_log_signal.emit(f"[ERROR] {err_msg}")
            if not args.text:
                speak("System error.")

def main():
    parser = argparse.ArgumentParser(description="NOVA AI Assistant")
    parser.add_argument("--text", action="store_true", help="Run in text mode (no voice I/O)")
    args = parser.parse_args()

    # 1. Setup Pause Event
    pause_event = threading.Event()
    context = {"pause_event": pause_event}
    app_context = {}

    # 2. Initialize Registry and Load Skills
    registry = SkillRegistry()
    skills_dir = os.path.join(os.path.dirname(__file__), "skills")
    registry.load_skills(skills_dir, context=context)
    
    # 3. Start Loop in Background Thread
    t = threading.Thread(target=jarvis_loop, args=(pause_event, registry, args, app_context), daemon=True)
    t.start()
    
    # 4. Start GUI in Main Thread
    run_gui_app(pause_event, app_context)

if __name__ == "__main__":
    main()