"""Interactive chord testing - play chords and verify detection."""

import sys
import signal
import threading
import time
sys.path.insert(0, 'src')

from records_chords.midi_listener import MIDIListener
from records_chords.chord_detector import ChordDetector

# Enharmonic equivalents (both spellings are correct)
ENHARMONICS = {
    "A#": "Bb", "Bb": "A#",
    "C#": "Db", "Db": "C#",
    "D#": "Eb", "Eb": "D#",
    "F#": "Gb", "Gb": "F#",
    "G#": "Ab", "Ab": "G#",
}


def normalize_chord(chord: str) -> set[str]:
    """Return all acceptable spellings of a chord."""
    if not chord:
        return {chord}
    
    # Extract root and suffix
    if len(chord) >= 2 and chord[1] in "#b":
        root = chord[:2]
        suffix = chord[2:]
    else:
        root = chord[0]
        suffix = chord[1:]
    
    # Get enharmonic root if exists
    alt_root = ENHARMONICS.get(root)
    
    if alt_root:
        return {root + suffix, alt_root + suffix}
    return {chord}


def chords_match(expected: str, detected: str) -> bool:
    """Check if two chords match, considering enharmonic equivalents."""
    if expected == detected:
        return True
    return detected in normalize_chord(expected)


# Test cases: (expected_chord, description, notes_hint)
TEST_CHORDS = [
    # Major triads
    ("C", "C major", "C-E-G"),
    ("F", "F major", "F-A-C"),
    ("G", "G major", "G-B-D"),
    ("D", "D major", "D-F#-A"),
    ("E", "E major", "E-G#-B"),
    ("A", "A major", "A-C#-E"),
    ("Bb", "Bb major", "Bb-D-F"),
    
    # Minor triads
    ("Cm", "C minor", "C-Eb-G"),
    ("Dm", "D minor", "D-F-A"),
    ("Em", "E minor", "E-G-B"),
    ("Fm", "F minor", "F-Ab-C"),
    ("Gm", "G minor", "G-Bb-D"),
    ("Am", "A minor", "A-C-E"),
    ("Bm", "B minor", "B-D-F#"),
    
    # Diminished
    ("Bdim", "B diminished", "B-D-F"),
    ("Cdim", "C diminished", "C-Eb-Gb"),
    
    # Augmented
    ("Caug", "C augmented", "C-E-G#"),
    
    # Dominant 7th
    ("C7", "C dominant 7", "C-E-G-Bb"),
    ("G7", "G dominant 7", "G-B-D-F"),
    ("D7", "D dominant 7", "D-F#-A-C"),
    ("F7", "F dominant 7", "F-A-C-Eb"),
    
    # Major 7th
    ("CM7", "C major 7", "C-E-G-B"),
    ("FM7", "F major 7", "F-A-C-E"),
    
    # Minor 7th
    ("Cm7", "C minor 7", "C-Eb-G-Bb"),
    ("Dm7", "D minor 7", "D-F-A-C"),
    ("Em7", "E minor 7", "E-G-B-D"),
    ("Am7", "A minor 7", "A-C-E-G"),
    ("Fm7", "F minor 7", "F-Ab-C-Eb"),
    
    # Suspended
    ("Csus4", "C suspended 4", "C-F-G"),
    ("Csus2", "C suspended 2", "C-D-G"),
]


class InteractiveTester:
    def __init__(self):
        self.detector = ChordDetector(use_flats=True)
        self.listener = None
        self.current_chord = None
        self.current_notes = None
        self.chord_detected = threading.Event()
        self.lock = threading.Lock()
        self.pending_timer = None
        self.results = []
    
    def on_notes_changed(self, notes: set[int]):
        with self.lock:
            if self.pending_timer:
                self.pending_timer.cancel()
            if notes:
                self.pending_timer = threading.Timer(0.3, self._process_chord, args=[notes.copy()])
                self.pending_timer.start()
    
    def _process_chord(self, notes: set[int]):
        with self.lock:
            self.current_notes = sorted(notes)
            self.current_chord = self.detector.detect_chord(notes)
            self.chord_detected.set()
    
    def wait_for_chord(self, timeout=30):
        """Wait for a chord to be played and released."""
        self.chord_detected.clear()
        self.current_chord = None
        self.current_notes = None
        
        if self.chord_detected.wait(timeout):
            return self.current_chord, self.current_notes
        return None, None
    
    def run(self):
        ports = MIDIListener.list_ports()
        if not ports:
            print("No MIDI ports found!")
            sys.exit(1)
        
        port = ports[0]
        print(f"Using MIDI port: {port}")
        print("=" * 60)
        print("INTERACTIVE CHORD TESTING")
        print("=" * 60)
        print(f"\nYou will be asked to play {len(TEST_CHORDS)} chords.")
        print("Play each chord when prompted, then release.")
        print("Press Ctrl+C to stop early.\n")
        input("Press Enter to start...")
        print()
        
        self.listener = MIDIListener(port)
        self.listener.open()
        self.listener.set_notes_changed_callback(self.on_notes_changed)
        
        # Start listening in background
        listen_thread = threading.Thread(target=self.listener.listen, daemon=True)
        listen_thread.start()
        
        try:
            for i, (expected, description, hint) in enumerate(TEST_CHORDS, 1):
                print("-" * 60)
                print(f"[{i}/{len(TEST_CHORDS)}] Play: {description}")
                print(f"         Notes: {hint}")
                print(f"         Expected: {expected}")
                print()
                
                detected, notes = self.wait_for_chord()
                
                if detected is None:
                    print("  ⏱️  Timeout - no chord detected")
                    self.results.append((expected, None, None, False))
                else:
                    passed = chords_match(expected, detected)
                    status = "✅ PASS" if passed else "❌ FAIL"
                    print(f"  Notes played: {notes}")
                    print(f"  Detected: {detected}")
                    print(f"  {status}")
                    self.results.append((expected, detected, notes, passed))
                
                print()
                time.sleep(0.5)  # Brief pause between chords
                
        except KeyboardInterrupt:
            print("\n\nTest interrupted!")
        finally:
            self.listener.close()
            self.print_summary()
    
    def print_summary(self):
        print("\n" + "=" * 60)
        print("TEST SUMMARY")
        print("=" * 60)
        
        passed = sum(1 for r in self.results if r[3])
        failed = sum(1 for r in self.results if not r[3])
        total = len(self.results)
        
        print(f"\nTotal: {total} | Passed: {passed} | Failed: {failed}")
        
        if failed > 0:
            print("\n❌ FAILED TESTS:")
            print("-" * 60)
            for expected, detected, notes, success in self.results:
                if not success:
                    print(f"  Expected: {expected:10} | Got: {detected or 'None':10} | Notes: {notes}")
        
        # Generate test code for failures
        if failed > 0:
            print("\n📝 TEST CASES TO ADD/FIX:")
            print("-" * 60)
            for expected, detected, notes, success in self.results:
                if not success and notes:
                    notes_set = "{" + ", ".join(str(n) for n in notes) + "}"
                    print(f'    # {expected}: assert detector.detect_chord({notes_set}) == "{expected}"')
        
        print()


def main():
    def handle_sigint(sig, frame):
        print("\nExiting...")
        sys.exit(0)
    
    signal.signal(signal.SIGINT, handle_sigint)
    
    tester = InteractiveTester()
    tester.run()


if __name__ == "__main__":
    main()
