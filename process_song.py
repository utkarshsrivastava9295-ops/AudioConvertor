# python process_song.py "C:\Users\User\Downloads\Kehna Hi Kya.mp3" --pitch 1.2 --tempo 1.2 --noise_db -25

import argparse
import os
from typing import Tuple

import librosa
import numpy as np
import soundfile as sf


def load_audio(path: str) -> Tuple[np.ndarray, int]:
    y, sr = librosa.load(path, sr=None, mono=False)
    return y, sr


def ensure_channels(y: np.ndarray) -> np.ndarray:
    if y.ndim == 1:
        return np.expand_dims(y, 0)
    return y


def process_channel(y_ch: np.ndarray, sr: int, pitch_steps: float, tempo: float) -> np.ndarray:
    y_ch = y_ch.astype(np.float32)
    if abs(pitch_steps) > 1e-9:
        y_ch = librosa.effects.pitch_shift(y=y_ch, sr=sr, n_steps=pitch_steps)
    if abs(tempo - 1.0) > 1e-9:
        # librosa time_stretch uses rate >1 to speed up
        y_ch = librosa.effects.time_stretch(y_ch, rate=tempo)
    return y_ch


def apply_ultra_light_variation(y: np.ndarray, sr: int, mix: float = 0.02, detune_semitones: float = 0.12, delay_ms: int = 20) -> np.ndarray:
    # y shape: (channels, samples)
    channels, _ = y.shape
    delay_samples = int(sr * delay_ms / 1000)
    out = y.copy()
    for c in range(channels):
        detuned = librosa.effects.pitch_shift(y=y[c], sr=sr, n_steps=detune_semitones)
        if detuned.shape[0] < y[c].shape[0]:
            detuned = np.pad(detuned, (0, y[c].shape[0] - detuned.shape[0]))
        elif detuned.shape[0] > y[c].shape[0]:
            detuned = detuned[: y[c].shape[0]]
        # apply a short delay
        delayed = np.concatenate((np.zeros(delay_samples, dtype=detuned.dtype), detuned))
        delayed = delayed[: y[c].shape[0]]
        out[c] = out[c] + mix * delayed
    return out


def add_micro_noise(y: np.ndarray, noise_db: float = -25.0) -> np.ndarray:
    """
    Add very low-level white noise per-channel at specified dB relative to signal RMS.
    noise_db: negative number, e.g. -25 means noise RMS = signal_rms * 10^(noise_db/20)
    """
    out = y.copy()
    channels = out.shape[0]
    for c in range(channels):
        sig = out[c]
        sig_rms = np.sqrt(np.mean(sig.astype(np.float64) ** 2)) + 1e-16
        noise_rms = sig_rms * (10 ** (noise_db / 20.0))
        noise = np.random.normal(0.0, 1.0, size=sig.shape).astype(sig.dtype)
        noise = noise * noise_rms
        out[c] = out[c] + noise
    return out


def normalize_audio(y: np.ndarray, peak: float = 0.99) -> np.ndarray:
    maxv = np.max(np.abs(y))
    if maxv <= 0:
        return y
    factor = peak / maxv
    return y * factor


def process_file(input_path: str, output_path: str, pitch: float, tempo: float, variation_mix: float, detune: float, delay_ms: int, noise_db: float):
    y, sr = load_audio(input_path)
    y = ensure_channels(y)
    channels = y.shape[0]

    processed_channels = []
    for c in range(channels):
        processed = process_channel(y[c], sr, pitch, tempo)
        processed_channels.append(processed)

    # pad channels to same length
    maxlen = max(p.shape[0] for p in processed_channels)
    proc = np.stack([np.pad(p, (0, maxlen - p.shape[0])) for p in processed_channels])

    # ultra-light variation (subtle detuned delayed mix)
    if variation_mix > 0:
        proc = apply_ultra_light_variation(proc, sr, mix=variation_mix, detune_semitones=detune, delay_ms=delay_ms)

    # micro white-noise layer (very low level) - applied after variation
    if noise_db is not None:
        proc = add_micro_noise(proc, noise_db=noise_db)

    # normalize
    proc = normalize_audio(proc)

    # soundfile expects shape (samples, channels)
    out = proc.T
    sf.write(output_path, out, sr)


def build_output_path(input_path: str) -> str:
    base, ext = os.path.splitext(os.path.basename(input_path))
    return os.path.join(os.path.dirname(input_path), f"{base}_modified.wav")


def main():
    p = argparse.ArgumentParser(description="Slightly change pitch, adjust tempo, add ultra-light variation to a song file")
    p.add_argument("input", help="Input audio file path (wav, mp3, etc.)")
    p.add_argument("-o", "--output", help="Output file path (defaults to input_modified.wav)")
    p.add_argument("--pitch", type=float, default=1.1, help="Pitch shift in semitones (positive raises pitch). Use ~1.0-1.2 per spec")
    p.add_argument("--tempo", type=float, default=1.04, help="Tempo rate for librosa.time_stretch (rate>1 speeds up). 1.04 = +4% tempo")
    p.add_argument("--variation_mix", type=float, default=0.02, help="Ultra-light variation mix level (0 to 0.2). Very small recommended")
    p.add_argument("--detune", type=float, default=0.12, help="Detune semitones for the subtle variation (small, e.g. 0.12)")
    p.add_argument("--noise_db", type=float, default=-25.0, help="Micro white-noise level in dB relative to signal RMS (negative). e.g. -25")
    p.add_argument("--delay_ms", type=int, default=20, help="Delay in ms for the subtle delayed copy (10-40 ms typical)")

    args = p.parse_args()
    out = args.output or build_output_path(args.input)
    process_file(args.input, out, args.pitch, args.tempo, args.variation_mix, args.detune, args.delay_ms, args.noise_db)
    print(f"Wrote modified file: {out}")


if __name__ == "__main__":
    main()
