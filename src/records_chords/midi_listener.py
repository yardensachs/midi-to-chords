"""MIDI input listener for tracking note events."""

import mido
from typing import Set, Callable, Optional


class MIDIListener:
    """Listens to MIDI input and tracks currently pressed notes."""
    
    def __init__(self, port_name: str):
        """Initialize MIDI listener with a specific port.
        
        Args:
            port_name: Name of the MIDI input port to open
        """
        self.port_name = port_name
        self.port: Optional[mido.ports.BaseInput] = None
        self.pressed_notes: Set[int] = set()
        self.on_notes_changed: Optional[Callable[[Set[int]], None]] = None
    
    @staticmethod
    def list_ports() -> list[str]:
        """List all available MIDI input ports.
        
        Returns:
            List of port names
        """
        return mido.get_input_names()
    
    def open(self) -> None:
        """Open the MIDI input port."""
        try:
            self.port = mido.open_input(self.port_name)
        except OSError as e:
            raise RuntimeError(f"Failed to open MIDI port '{self.port_name}': {e}")
    
    def close(self) -> None:
        """Close the MIDI input port."""
        if self.port:
            self.port.close()
            self.port = None
    
    def set_notes_changed_callback(self, callback: Callable[[Set[int]], None]) -> None:
        """Set callback function to be called when pressed notes change.
        
        Args:
            callback: Function that receives a set of currently pressed MIDI note numbers
        """
        self.on_notes_changed = callback
    
    def process_message(self, msg: mido.Message) -> None:
        """Process a MIDI message and update pressed notes.
        
        Args:
            msg: MIDI message to process
        """
        if msg.type == 'note_on' and msg.velocity > 0:
            # Note pressed
            old_notes = self.pressed_notes.copy()
            self.pressed_notes.add(msg.note)
            if self.pressed_notes != old_notes and self.on_notes_changed:
                self.on_notes_changed(self.pressed_notes.copy())
        
        elif msg.type == 'note_off' or (msg.type == 'note_on' and msg.velocity == 0):
            # Note released
            old_notes = self.pressed_notes.copy()
            self.pressed_notes.discard(msg.note)
            if self.pressed_notes != old_notes and self.on_notes_changed:
                self.on_notes_changed(self.pressed_notes.copy())
    
    def listen(self) -> None:
        """Start listening for MIDI messages (blocking).
        
        This method will block until the port is closed or an error occurs.
        """
        if not self.port:
            raise RuntimeError("Port not opened. Call open() first.")
        
        try:
            for msg in self.port:
                self.process_message(msg)
        except KeyboardInterrupt:
            raise
        except Exception as e:
            raise RuntimeError(f"Error while listening to MIDI: {e}")
