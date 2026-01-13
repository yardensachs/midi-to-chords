"""Capture MIDI notes and detected chords for creating tests."""

import sys
import signal
import threading
sys.path.insert(0, 'src')

from records_chords.midi_listener import MIDIListener
from records_chords.chord_detector import ChordDetector


def main():
    detector = ChordDetector()
    pending_timer = None
    pending_notes = None
    lock = threading.Lock()
    
    def detect_after_delay():
        nonlocal pending_notes
        with lock:
            if pending_notes is None:
                return
            notes = pending_notes
            pending_notes = None
        
        chord_name = detector.detect_chord(notes)
        if notes and chord_name:
            print(f"notes={sorted(notes)}  ->  \"{chord_name}\"")
    
    def on_notes_changed(notes: set[int]):
        nonlocal pending_timer, pending_notes
        with lock:
            if pending_timer:
                pending_timer.cancel()
            pending_notes = notes.copy()
            pending_timer = threading.Timer(0.2, detect_after_delay)
            pending_timer.start()
    
    ports = MIDIListener.list_ports()
    if not ports:
        print("No MIDI ports found")
        sys.exit(1)
    
    port = ports[0]
    print(f"Using: {port}")
    print("Play chords! Format: notes=[midi_notes] -> \"detected_chord\"")
    print("Press Ctrl+C to stop\n")
    
    listener = MIDIListener(port)
    listener.open()
    listener.set_notes_changed_callback(on_notes_changed)
    
    def stop(sig, frame):
        print("\nDone!")
        listener.close()
        sys.exit(0)
    
    signal.signal(signal.SIGINT, stop)
    listener.listen()


if __name__ == "__main__":
    main()
