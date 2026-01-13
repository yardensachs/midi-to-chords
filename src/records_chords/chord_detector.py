"""Chord detection from MIDI note sets."""

import re
from typing import Set, Optional
from pychord.analyzer import find_chords_from_notes


class ChordDetector:
    """Detects chord names from sets of MIDI note numbers."""
    
    # Note names for MIDI conversion (using sharps)
    NOTE_NAMES_SHARP = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
    NOTE_NAMES_FLAT = ['C', 'Db', 'D', 'Eb', 'E', 'F', 'Gb', 'G', 'Ab', 'A', 'Bb', 'B']
    
    # Mapping from sharps to flats
    SHARP_TO_FLAT = {
        'C#': 'Db',
        'D#': 'Eb',
        'F#': 'Gb',
        'G#': 'Ab',
        'A#': 'Bb',
    }
    
    def __init__(self, use_flats: bool = True):
        """Initialize the chord detector.
        
        Args:
            use_flats: If True, use flat notation (Bb, Eb). If False, use sharps (A#, D#).
        """
        self.use_flats = use_flats
    
    def midi_to_note_name(self, midi_note: int) -> str:
        """Convert MIDI note number to note name (without octave).
        
        Args:
            midi_note: MIDI note number (0-127)
            
        Returns:
            Note name (e.g., 'C', 'Bb' or 'A#' depending on use_flats setting)
        """
        if self.use_flats:
            return self.NOTE_NAMES_FLAT[midi_note % 12]
        return self.NOTE_NAMES_SHARP[midi_note % 12]
    
    def _convert_to_flats(self, chord_name: str) -> str:
        """Convert sharp notes in chord name to flats.
        
        Args:
            chord_name: Chord name possibly containing sharps
            
        Returns:
            Chord name with flats instead of sharps
        """
        # Replace sharp roots (at the start of chord name)
        for sharp, flat in self.SHARP_TO_FLAT.items():
            if chord_name.startswith(sharp):
                chord_name = flat + chord_name[2:]
                break
        
        # Handle slash chords (e.g., Cm7/G#)
        if '/' in chord_name:
            parts = chord_name.split('/')
            bass = parts[1]
            for sharp, flat in self.SHARP_TO_FLAT.items():
                if bass == sharp:
                    chord_name = parts[0] + '/' + flat
                    break
        
        return chord_name
    
    def detect_chord(self, midi_notes: Set[int]) -> Optional[str]:
        """Detect chord name from a set of MIDI note numbers.
        
        Args:
            midi_notes: Set of currently pressed MIDI note numbers
            
        Returns:
            Chord name (e.g., 'C', 'Am', 'Fm7') or None if no chord detected
        """
        if not midi_notes:
            return None
        
        if len(midi_notes) == 1:
            return self.midi_to_note_name(list(midi_notes)[0])
        
        sorted_notes = sorted(midi_notes)
        note_names = [self.midi_to_note_name(n) for n in sorted_notes]
        
        # Remove duplicates while preserving order
        seen = set()
        unique_notes = []
        for n in note_names:
            if n not in seen:
                seen.add(n)
                unique_notes.append(n)
        
        try:
            chords = find_chords_from_notes(unique_notes)
            if chords:
                chord_name = str(chords[0])
                if self.use_flats:
                    chord_name = self._convert_to_flats(chord_name)
                return chord_name
            return "-".join(unique_notes)
        except Exception:
            return "-".join(unique_notes)
