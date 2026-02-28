# Song Modifier

Small Python CLI to slightly change pitch, adjust tempo, and add an ultra-light variation (subtle detuned delayed mix).

## Installation

Install dependencies:

```bash
pip install -r requirements.txt
```

## Usage

### Command Line

Basic usage:

```bash
python process_song.py path/to/song.mp3
```

Options:
- `--pitch`: pitch shift in semitones (default 1.1). Recommended range: 1.0–1.2.
- `--tempo`: tempo rate for `librosa.time_stretch` (default 1.04) — values >1 speed up; 1.04 = +4% tempo.
- `--variation_mix`: ultra-light variation mix (default 0.02)
- `--detune`: detune semitones for variation (default 0.12)
- `--delay_ms`: delay in ms for the subtle delayed copy (default 20)
- `--noise_db`: micro white-noise level relative to signal RMS (default -25). Use -25 dB for very low, almost-inaudible noise.

Example with custom settings:

```bash
python process_song.py input.wav -o output.wav --pitch 1.1 --tempo 1.04 --variation_mix 0.02 --noise_db -25
```

### GUI Application

For a user-friendly Windows application, run the GUI script:

```bash
python song_processor_gui.py
```

Or use the standalone executable: `dist/song_processor_gui.exe`

The GUI allows you to:
- Browse and select input audio files
- Adjust all parameters with sliders
- Choose output location
- Process the file with a single click

## Files

- [process_song.py](process_song.py) - Main processing script
- [song_processor_gui.py](song_processor_gui.py) - GUI application
- [requirements.txt](requirements.txt) - Python dependencies
- [dist/song_processor_gui.exe](dist/song_processor_gui.exe) - Windows executable
