"""Tests for chord detection."""

import pytest
from records_chords.chord_detector import ChordDetector


@pytest.fixture
def detector():
    return ChordDetector()


class TestMajorTriads:
    def test_c_major(self, detector):
        assert detector.detect_chord({60, 64, 67}) == "C"
    
    def test_f_major(self, detector):
        assert detector.detect_chord({65, 69, 72}) == "F"
    
    def test_g_major(self, detector):
        assert detector.detect_chord({67, 71, 74}) == "G"
    
    def test_d_major(self, detector):
        assert detector.detect_chord({62, 66, 69}) == "D"
    
    def test_e_major(self, detector):
        assert detector.detect_chord({64, 68, 71}) == "E"
    
    def test_c_major_octave_higher(self, detector):
        assert detector.detect_chord({72, 76, 79}) == "C"


class TestMinorTriads:
    def test_d_minor(self, detector):
        assert detector.detect_chord({62, 65, 69}) == "Dm"
    
    def test_e_minor(self, detector):
        assert detector.detect_chord({64, 67, 71}) == "Em"
    
    def test_a_minor(self, detector):
        assert detector.detect_chord({69, 72, 76}) == "Am"
    
    def test_c_minor(self, detector):
        assert detector.detect_chord({60, 63, 67}) == "Cm"
    
    def test_f_minor(self, detector):
        assert detector.detect_chord({65, 68, 72}) == "Fm"
    
    def test_g_minor(self, detector):
        assert detector.detect_chord({67, 70, 74}) == "Gm"
    
    def test_b_minor(self, detector):
        assert detector.detect_chord({71, 74, 78}) == "Bm"


class TestDiminished:
    def test_b_diminished(self, detector):
        assert detector.detect_chord({71, 74, 77}) == "Bdim"


class TestSeventhChords:
    def test_c_dominant_7(self, detector):
        assert detector.detect_chord({60, 64, 67, 70}) == "C7"
    
    def test_d_dominant_7(self, detector):
        assert detector.detect_chord({62, 66, 69, 72}) == "D7"
    
    def test_f_minor_7(self, detector):
        assert detector.detect_chord({65, 68, 72, 75}) == "Fm7"


class TestSingleNotes:
    def test_single_note_returns_note_name(self, detector):
        assert detector.detect_chord({60}) == "C"
        assert detector.detect_chord({69}) == "A"
    
    def test_empty_returns_none(self, detector):
        assert detector.detect_chord(set()) is None
