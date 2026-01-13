"""Main application entry point for MIDI chord recorder."""

import argparse
import sys
import signal
import threading
from datetime import datetime
from pathlib import Path
from typing import Optional

from .midi_listener import MIDIListener
from .chord_detector import ChordDetector


class ChordRecorder:
    """Main application for recording chords from MIDI input."""
    
    def __init__(
        self,
        output_file: Optional[str] = None,
        delay_seconds: float = 0.2,
        use_flats: bool = True,
    ):
        """Initialize the chord recorder.
        
        Args:
            output_file: Path to the output text file, or None to disable file output
            delay_seconds: Delay in seconds before detecting chord after notes change
            use_flats: If True, use flat notation (Bb). If False, use sharps (A#).
        """
        self.output_file = Path(output_file) if output_file else None
        self.listener: Optional[MIDIListener] = None
        self.detector = ChordDetector(use_flats=use_flats)
        self.current_chord: Optional[str] = None
        self.running = False
        self.delay_seconds = delay_seconds
        self.pending_timer: Optional[threading.Timer] = None
        self.pending_notes: Optional[set[int]] = None
        self.lock = threading.Lock()
    
    def select_midi_port(self) -> str:
        """Interactively select a MIDI input port.
        
        Returns:
            Selected port name
        """
        ports = MIDIListener.list_ports()
        
        if not ports:
            print("No MIDI input ports found.")
            sys.exit(1)
        
        # Auto-select if only one port available
        if len(ports) == 1:
            selected_port = ports[0]
            print(f"\nOnly one MIDI input port found: {selected_port}")
            print("Auto-selected.")
            return selected_port
        
        # Multiple ports - show selection menu
        print("\nAvailable MIDI input ports:")
        for i, port in enumerate(ports, 1):
            print(f"  {i}. {port}")
        
        while True:
            try:
                choice = input(f"\nSelect port (1-{len(ports)}): ").strip()
                index = int(choice) - 1
                if 0 <= index < len(ports):
                    return ports[index]
                else:
                    print(f"Please enter a number between 1 and {len(ports)}")
            except ValueError:
                print("Please enter a valid number")
            except KeyboardInterrupt:
                print("\nCancelled.")
                sys.exit(0)
    
    def on_notes_changed(self, notes: set[int]) -> None:
        """Callback when pressed notes change.
        
        Args:
            notes: Set of currently pressed MIDI note numbers
        """
        with self.lock:
            # Cancel any pending timer
            if self.pending_timer:
                self.pending_timer.cancel()
            
            # Store the current notes and start a new timer
            self.pending_notes = notes.copy()
            self.pending_timer = threading.Timer(self.delay_seconds, self._detect_chord_after_delay)
            self.pending_timer.start()
    
    def _detect_chord_after_delay(self) -> None:
        """Detect chord after the delay period."""
        with self.lock:
            if self.pending_notes is None:
                return
            
            notes = self.pending_notes
            self.pending_notes = None
            self.pending_timer = None
        
        # Detect chord outside the lock to avoid blocking
        chord_name = self.detector.detect_chord(notes)
        
        # Only record if chord actually changed
        if chord_name != self.current_chord:
            self.current_chord = chord_name
            if chord_name:
                self.record_chord(chord_name)
    
    def record_chord(self, chord_name: str) -> None:
        """Record a chord to the output file and/or console.
        
        Args:
            chord_name: Name of the chord to record
        """
        timestamp = datetime.now().strftime("%H:%M:%S.%f")[:-3]  # HH:MM:SS.mmm
        print(f"[{timestamp}] {chord_name}")
        
        if self.output_file:
            try:
                with open(self.output_file, "a", encoding="utf-8") as f:
                    f.write(f"[{timestamp}] {chord_name}\n")
            except IOError as e:
                print(f"Error writing to file: {e}", file=sys.stderr)
    
    def setup_signal_handlers(self) -> None:
        """Setup signal handlers for graceful shutdown."""
        def signal_handler(sig, frame):
            print("\n\nShutting down...")
            self.stop()
            sys.exit(0)
        
        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)
    
    def start(self) -> None:
        """Start the chord recording application."""
        print("MIDI Chord Recorder")
        print("=" * 50)
        
        # Select MIDI port
        port_name = self.select_midi_port()
        print(f"\nOpening MIDI port: {port_name}")
        
        # Initialize listener
        self.listener = MIDIListener(port_name)
        try:
            self.listener.open()
        except RuntimeError as e:
            print(f"Error: {e}", file=sys.stderr)
            sys.exit(1)
        
        # Set callback
        self.listener.set_notes_changed_callback(self.on_notes_changed)
        
        # Setup signal handlers
        self.setup_signal_handlers()
        
        if self.output_file:
            print(f"\nRecording chords to: {self.output_file}")
        else:
            print("\nFile output disabled (console only)")
        print("Press Ctrl+C to stop recording\n")
        print("-" * 50)
        
        # Start listening
        self.running = True
        try:
            self.listener.listen()
        except KeyboardInterrupt:
            pass
        finally:
            self.stop()
    
    def stop(self) -> None:
        """Stop the chord recording application."""
        if self.running:
            self.running = False
            with self.lock:
                if self.pending_timer:
                    self.pending_timer.cancel()
                    self.pending_timer = None
            if self.listener:
                self.listener.close()
            print("\nRecording stopped.")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description="Record chords from MIDI input")
    parser.add_argument(
        "--save",
        metavar="FILE",
        help="Save chords to a text file",
    )
    parser.add_argument(
        "--sharps",
        action="store_true",
        help="Use sharp notation (A#, D#) instead of flats (Bb, Eb)",
    )
    args = parser.parse_args()
    
    recorder = ChordRecorder(output_file=args.save, use_flats=not args.sharps)
    recorder.start()


if __name__ == "__main__":
    main()
