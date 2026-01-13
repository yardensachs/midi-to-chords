# MIDI Chord Recorder

A Python application that listens to MIDI input ports, detects chords in real-time, and records them to a text file.

## Features

- Real-time chord detection from MIDI input
- Interactive MIDI port selection
- Timestamped chord recording
- Graceful error handling for MIDI port issues
- Clean shutdown on interrupt

## Requirements

- Python 3.9 or higher
- `uv` package manager (recommended) or `pip`
- A MIDI input device (keyboard, controller, etc.)

## Installation

### Using uv (Recommended)

1. Install `uv` if you haven't already:
   ```bash
   curl -LsSf https://astral.sh/uv/install.sh | sh
   ```

2. Install dependencies:
   ```bash
   uv sync
   ```

### Using pip

1. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. Install dependencies:
   ```bash
   pip install -e .
   ```

## Usage

### Running the Application

Using `uv`:
```bash
uv run python -m records_chords
```

Or using pip:
```bash
python -m records_chords
```

### How It Works

1. The application will list all available MIDI input ports
2. Select the port number you want to use
3. Start playing chords on your MIDI device
4. Chords will be detected and recorded in real-time
5. Press `Ctrl+C` to stop recording

### Output Format

Chords are recorded to `chords_recorded.txt` in the following format:
```
[HH:MM:SS.mmm] ChordName
```

Example:
```
[14:23:15.123] C major
[14:23:16.456] A minor
[14:23:17.789] F major
```

## Dependencies

- `mido` - MIDI input/output handling
- `python-rtmidi` - Backend for mido (system MIDI support)
- `music21` - Music theory library for chord detection and naming

## Troubleshooting

### No MIDI ports found
- Make sure your MIDI device is connected and powered on
- On macOS, you may need to grant Terminal/IDE access to your microphone/audio devices
- Try restarting your MIDI device or computer

### Port already in use
- Close other applications that might be using the MIDI port
- Try selecting a different port

### Chord detection issues
- The application uses music21 for chord detection, which may not recognize all chord voicings
- Complex or ambiguous chord combinations may be displayed as note names instead of chord names

## License

This project is provided as-is for personal use.