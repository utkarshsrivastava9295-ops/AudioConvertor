import tkinter as tk
from tkinter import filedialog, messagebox
import os
import threading
from process_song import process_file, build_output_path
from youtube_download import download_youtube_audio, is_youtube_url

class SongProcessorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Song Processor")
        self.root.geometry("500x600")

        # YouTube URL (optional)
        tk.Label(root, text="Or paste YouTube URL:").pack(pady=5)
        self.youtube_frame = tk.Frame(root)
        self.youtube_frame.pack(pady=5)
        self.youtube_entry = tk.Entry(self.youtube_frame, width=40)
        self.youtube_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        self.youtube_entry.insert(0, "")

        # Input file
        tk.Label(root, text="Input Audio File:").pack(pady=5)
        self.input_frame = tk.Frame(root)
        self.input_frame.pack(pady=5)
        self.input_entry = tk.Entry(self.input_frame, width=40)
        self.input_entry.pack(side=tk.LEFT)
        tk.Button(self.input_frame, text="Browse", command=self.select_input).pack(side=tk.LEFT)

        # Output file
        tk.Label(root, text="Output Audio File (optional):").pack(pady=5)
        self.output_frame = tk.Frame(root)
        self.output_frame.pack(pady=5)
        self.output_entry = tk.Entry(self.output_frame, width=40)
        self.output_entry.pack(side=tk.LEFT)
        tk.Button(self.output_frame, text="Browse", command=self.select_output).pack(side=tk.LEFT)

        # Parameters
        params_frame = tk.Frame(root)
        params_frame.pack(pady=10)

        # Pitch
        tk.Label(params_frame, text="Pitch Shift (semitones):").grid(row=0, column=0, sticky='w')
        self.pitch_var = tk.DoubleVar(value=1.1)
        tk.Scale(params_frame, from_=0.5, to=2.0, resolution=0.1, orient=tk.HORIZONTAL, variable=self.pitch_var).grid(row=0, column=1)

        # Tempo
        tk.Label(params_frame, text="Tempo Rate:").grid(row=1, column=0, sticky='w')
        self.tempo_var = tk.DoubleVar(value=1.04)
        tk.Scale(params_frame, from_=0.5, to=2.0, resolution=0.01, orient=tk.HORIZONTAL, variable=self.tempo_var).grid(row=1, column=1)

        # Variation Mix
        tk.Label(params_frame, text="Variation Mix:").grid(row=2, column=0, sticky='w')
        self.variation_var = tk.DoubleVar(value=0.02)
        tk.Scale(params_frame, from_=0.0, to=0.2, resolution=0.01, orient=tk.HORIZONTAL, variable=self.variation_var).grid(row=2, column=1)

        # Detune
        tk.Label(params_frame, text="Detune (semitones):").grid(row=3, column=0, sticky='w')
        self.detune_var = tk.DoubleVar(value=0.12)
        tk.Scale(params_frame, from_=0.0, to=0.5, resolution=0.01, orient=tk.HORIZONTAL, variable=self.detune_var).grid(row=3, column=1)

        # Noise DB
        tk.Label(params_frame, text="Noise Level (dB):").grid(row=4, column=0, sticky='w')
        self.noise_var = tk.DoubleVar(value=-25.0)
        tk.Scale(params_frame, from_=-40.0, to=-10.0, resolution=1.0, orient=tk.HORIZONTAL, variable=self.noise_var).grid(row=4, column=1)

        # Delay MS
        tk.Label(params_frame, text="Delay (ms):").grid(row=5, column=0, sticky='w')
        self.delay_var = tk.IntVar(value=20)
        tk.Scale(params_frame, from_=10, to=50, orient=tk.HORIZONTAL, variable=self.delay_var).grid(row=5, column=1)

        # Process button
        self.process_btn = tk.Button(root, text="Process Audio", command=self.start_processing)
        self.process_btn.pack(pady=20)

        # Status
        self.status_label = tk.Label(root, text="")
        self.status_label.pack(pady=5)

    def select_input(self):
        file_path = filedialog.askopenfilename(filetypes=[("Audio Files", "*.wav *.mp3 *.flac *.ogg")])
        if file_path:
            self.input_entry.delete(0, tk.END)
            self.input_entry.insert(0, file_path)
            # Auto-fill output if empty
            if not self.output_entry.get():
                self.output_entry.insert(0, build_output_path(file_path))

    def select_output(self):
        file_path = filedialog.asksaveasfilename(defaultextension=".wav", filetypes=[("WAV Files", "*.wav")])
        if file_path:
            self.output_entry.delete(0, tk.END)
            self.output_entry.insert(0, file_path)

    def start_processing(self):
        youtube_url = self.youtube_entry.get().strip()
        input_path = self.input_entry.get().strip()
        use_youtube = bool(youtube_url and is_youtube_url(youtube_url))

        if use_youtube:
            output_path = self.output_entry.get().strip()
        else:
            if not input_path or not os.path.exists(input_path):
                messagebox.showerror("Error", "Please select a valid input file or paste a YouTube URL.")
                return
            output_path = self.output_entry.get() or build_output_path(input_path)

        self.process_btn.config(state=tk.DISABLED)
        self.status_label.config(text="Downloading..." if use_youtube else "Processing...")

        thread = threading.Thread(
            target=self.process_audio,
            args=(youtube_url if use_youtube else input_path, output_path, use_youtube),
        )
        thread.start()

    def process_audio(self, input_or_url, output_path, from_youtube):
        downloaded_path = None
        try:
            if from_youtube:
                self.root.after(0, lambda: self.status_label.config(text="Downloading audio..."))
                downloaded_path = download_youtube_audio(input_or_url)
                input_path = downloaded_path
                output_path = output_path or build_output_path(downloaded_path)
                self.root.after(0, lambda: self.status_label.config(text="Processing..."))
            else:
                input_path = input_or_url

            process_file(
                input_path=input_path,
                output_path=output_path,
                pitch=self.pitch_var.get(),
                tempo=self.tempo_var.get(),
                variation_mix=self.variation_var.get(),
                detune=self.detune_var.get(),
                delay_ms=self.delay_var.get(),
                noise_db=self.noise_var.get(),
            )
            self.root.after(0, lambda: self.status_label.config(text=f"Processed successfully: {output_path}"))
        except Exception as e:
            self.root.after(0, lambda: self.status_label.config(text=f"Error: {str(e)}"))
        finally:
            if downloaded_path and os.path.isfile(downloaded_path):
                try:
                    os.remove(downloaded_path)
                except Exception:
                    pass
            self.root.after(0, lambda: self.process_btn.config(state=tk.NORMAL))

if __name__ == "__main__":
    root = tk.Tk()
    app = SongProcessorApp(root)
    root.mainloop()