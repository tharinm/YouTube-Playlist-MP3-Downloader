import customtkinter as ctk
import threading
from downloader import download_playlist

class DownloaderApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        # App Configuration
        self.title("YouTube Playlist MP3 Downloader")
        self.geometry("600x400")
        ctk.set_appearance_mode("System")  # Uses the system's light/dark mode
        ctk.set_default_color_theme("blue")

        # Title Label
        self.title_label = ctk.CTkLabel(self, text="YouTube MP3 Downloader", font=ctk.CTkFont(size=24, weight="bold"))
        self.title_label.pack(pady=(30, 20))

        # URL Input Section
        self.url_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.url_frame.pack(pady=10, padx=30, fill="x")
        self.url_label = ctk.CTkLabel(self.url_frame, text="Playlist URL:")
        self.url_label.pack(side="left", padx=5)
        self.url_entry = ctk.CTkEntry(self.url_frame, width=380, placeholder_text="https://www.youtube.com/playlist?list=...")
        self.url_entry.pack(side="left", padx=10, fill="x", expand=True)

        # Settings Section (Quality Selection)
        self.options_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.options_frame.pack(pady=10, padx=30, fill="x")
        
        self.quality_label = ctk.CTkLabel(self.options_frame, text="Audio Quality:")
        self.quality_label.pack(side="left", padx=5)
        
        self.quality_var = ctk.StringVar(value="320")
        self.quality_menu = ctk.CTkComboBox(self.options_frame, variable=self.quality_var, values=["320", "256", "128", "64"])
        self.quality_menu.pack(side="left", padx=10)
        self.kbps_label = ctk.CTkLabel(self.options_frame, text="kbps")
        self.kbps_label.pack(side="left")

        # Download Button
        self.download_button = ctk.CTkButton(self, text="Download", font=ctk.CTkFont(size=16, weight="bold"), height=40, width=200, command=self.start_download)
        self.download_button.pack(pady=25)

        # Status & Progress Section
        self.status_label = ctk.CTkLabel(self, text="Ready", text_color="gray")
        self.status_label.pack(pady=(10, 5))
        
        self.progress_bar = ctk.CTkProgressBar(self, mode="determinate")
        self.progress_bar.pack(pady=10, padx=40, fill="x")
        self.progress_bar.set(0)

    def progress_hook(self, d):
        # yt-dlp triggers this hook periodically during download
        if d['status'] == 'downloading':
            percent_str = d.get('_percent_str', '0.0%').strip()
            # Clean ANSI escape codes from percentage string
            try:
                # Remove common ANSI colors strings like \x1b[0;94m
                clean_percent = ''.join(c for c in percent_str if c.isdigit() or c == '.')
                if clean_percent:
                    percent = float(clean_percent) / 100.0
                    self.progress_bar.set(percent)
                
                speed = d.get('_speed_str', '').strip()
                # Use after to update GUI from thread safely
                self.after(0, lambda: self.status_label.configure(text=f"Downloading... {percent_str} (Speed: {speed})"))
            except Exception:
                self.after(0, lambda: self.status_label.configure(text=f"Downloading... {percent_str}"))

        elif d['status'] == 'finished':
            self.after(0, lambda: self.status_label.configure(text="Processing audio... Please wait."))
            self.after(0, lambda: self.progress_bar.set(1.0))
            
    def download_thread(self, url, quality):
        try:
            download_playlist(url, output_path="downloads", quality=quality, progress_hook=self.progress_hook)
            self.after(0, lambda: self.status_label.configure(text="Download completed successfully!", text_color="green"))
        except Exception as e:
            self.after(0, lambda: self.status_label.configure(text=f"Error: {e}", text_color="red"))
        finally:
            self.after(0, lambda: self.download_button.configure(state="normal"))
            self.after(0, lambda: self.progress_bar.set(0))
            
    def start_download(self):
        url = self.url_entry.get().strip()
        quality = self.quality_var.get()
        
        if not url:
            self.status_label.configure(text="Please enter a valid URL.", text_color="red")
            return
            
        self.status_label.configure(text="Starting download...", text_color="white")
        self.progress_bar.set(0)
        self.download_button.configure(state="disabled")
        
        # Start download in a separate thread to keep UI completely responsive
        thread = threading.Thread(target=self.download_thread, args=(url, quality))
        thread.daemon = True
        thread.start()

if __name__ == "__main__":
    app = DownloaderApp()
    app.mainloop()
