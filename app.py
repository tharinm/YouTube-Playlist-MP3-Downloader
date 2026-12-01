import os
import tkinter as tk
from tkinter import filedialog
import customtkinter as ctk
import threading
from downloader import download_playlist, download_single_video


_DEFAULT_DOWNLOAD_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "downloads")


class DownloaderApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        # App Configuration
        self.title("YouTube Playlist MP3 Downloader")
        self.geometry("700x640")
        self.minsize(650, 600)
        ctk.set_appearance_mode("System")
        ctk.set_default_color_theme("blue")

        # Custom playlist track list & download target
        self.custom_tracks = []
        self.output_dir = _DEFAULT_DOWNLOAD_DIR
        self._is_downloading = False

        # Title Label
        self.title_label = ctk.CTkLabel(
            self, text="YouTube MP3 Downloader",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        self.title_label.pack(pady=(20, 10))

        # ── Tab View ──────────────────────────────────────────────
        self.tabview = ctk.CTkTabview(self, width=640, height=340)
        self.tabview.pack(pady=10, padx=20, fill="both", expand=True)

        self.tab_playlist = self.tabview.add("Playlist URL")
        self.tab_custom = self.tabview.add("Custom Playlist")

        self._build_playlist_tab()
        self._build_custom_tab()

        # ── Shared Bottom Section ─────────────────────────────────
        # Folder Name input
        self.folder_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.folder_frame.pack(pady=(5, 2), padx=30, fill="x")

        self.folder_label = ctk.CTkLabel(self.folder_frame, text="Folder Name:")
        self.folder_label.pack(side="left", padx=5)

        self.folder_entry = ctk.CTkEntry(
            self.folder_frame,
            placeholder_text="Optional folder name (e.g. My Favorites)"
        )
        self.folder_entry.pack(side="left", padx=(10, 0), fill="x", expand=True)
        self._attach_clipboard_menu(self.folder_entry)

        # Quality & Base Location selection
        self.options_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.options_frame.pack(pady=(4, 0), padx=30, fill="x")

        self.quality_label = ctk.CTkLabel(self.options_frame, text="Audio Quality:")
        self.quality_label.pack(side="left", padx=5)

        self.quality_var = ctk.StringVar(value="320")
        self.quality_menu = ctk.CTkComboBox(
            self.options_frame, variable=self.quality_var,
            values=["320", "256", "128", "64"], width=90
        )
        self.quality_menu.pack(side="left", padx=10)
        self.kbps_label = ctk.CTkLabel(self.options_frame, text="kbps")
        self.kbps_label.pack(side="left")

        self.browse_button = ctk.CTkButton(
            self.options_frame, text="Browse...", width=80, height=28,
            fg_color="gray", hover_color="#555555",
            command=self.choose_output_dir
        )
        self.browse_button.pack(side="right", padx=(6, 0))

        self.location_label = ctk.CTkLabel(
            self.options_frame, text="Save in: downloads",
            text_color="gray", font=ctk.CTkFont(size=12)
        )
        self.location_label.pack(side="right", padx=5)

        # Download Button
        self.download_button = ctk.CTkButton(
            self, text="Download", font=ctk.CTkFont(size=16, weight="bold"),
            height=40, width=220, command=self.start_download
        )
        self.download_button.pack(pady=(12, 5))

        # Status & Progress
        self.status_label = ctk.CTkLabel(self, text="Ready", text_color="gray")
        self.status_label.pack(pady=(5, 2))

        self.progress_bar = ctk.CTkProgressBar(self, mode="determinate")
        self.progress_bar.pack(pady=(2, 15), padx=40, fill="x")
        self.progress_bar.set(0)

        # Ensure window appears visible and in front on Windows after CTk init finishes
        self.after(500, self._bring_to_front)

    def _bring_to_front(self):
        self.deiconify()
        self.lift()
        self.attributes("-topmost", True)
        self.after(400, lambda: self.attributes("-topmost", False))
        self.focus_force()

    # ── Clipboard Helpers ─────────────────────────────────────────
    def _paste_into_entry(self, entry, replace_all=False):
        try:
            text = self.clipboard_get().strip()
        except tk.TclError:
            return "break"
        if not text:
            return "break"

        entry.focus_set()
        if replace_all:
            entry.delete(0, "end")
        else:
            try:
                if entry._entry.selection_present():
                    entry._entry.delete("sel.first", "sel.last")
            except tk.TclError:
                pass
        entry.insert("insert", text)
        return "break"

    def _attach_clipboard_menu(self, entry):
        menu = tk.Menu(self, tearoff=0)
        menu.add_command(label="Paste", command=lambda: self._paste_into_entry(entry))
        menu.add_command(
            label="Copy",
            command=lambda: entry._entry.event_generate("<<Copy>>")
        )
        menu.add_command(
            label="Cut",
            command=lambda: entry._entry.event_generate("<<Cut>>")
        )
        menu.add_separator()
        menu.add_command(label="Clear", command=lambda: entry.delete(0, "end"))

        def show_menu(event):
            entry.focus_set()
            menu.tk_popup(event.x_root, event.y_root)

        entry.bind("<Button-3>", show_menu)
        entry._entry.bind("<Button-3>", show_menu)
        # Handle Ctrl+V even when Caps Lock is enabled on Windows
        entry._entry.bind("<Control-V>", lambda e: self._paste_into_entry(entry))

    # ── Playlist URL Tab ──────────────────────────────────────────
    def _build_playlist_tab(self):
        tab = self.tab_playlist

        ctk.CTkLabel(
            tab, text="Paste a YouTube playlist URL to download all tracks:",
            font=ctk.CTkFont(size=13)
        ).pack(pady=(15, 8))

        self.url_frame = ctk.CTkFrame(tab, fg_color="transparent")
        self.url_frame.pack(pady=5, padx=20, fill="x")

        self.url_label = ctk.CTkLabel(self.url_frame, text="URL:")
        self.url_label.pack(side="left", padx=5)

        self.url_entry = ctk.CTkEntry(
            self.url_frame, placeholder_text="https://www.youtube.com/playlist?list=..."
        )
        self.url_entry.pack(side="left", padx=(10, 8), fill="x", expand=True)
        self._attach_clipboard_menu(self.url_entry)

        self.paste_playlist_btn = ctk.CTkButton(
            self.url_frame, text="Paste", width=65,
            fg_color="#3a7ebf", hover_color="#2b6399",
            command=lambda: self._paste_into_entry(self.url_entry, replace_all=True)
        )
        self.paste_playlist_btn.pack(side="left")

    # ── Custom Playlist Tab ───────────────────────────────────────
    def _build_custom_tab(self):
        tab = self.tab_custom

        ctk.CTkLabel(
            tab, text="Build your own playlist by adding individual video URLs:",
            font=ctk.CTkFont(size=13)
        ).pack(pady=(10, 5))

        # Add-URL row
        add_frame = ctk.CTkFrame(tab, fg_color="transparent")
        add_frame.pack(pady=5, padx=15, fill="x")

        self.single_url_entry = ctk.CTkEntry(
            add_frame, placeholder_text="https://www.youtube.com/watch?v=..."
        )
        self.single_url_entry.pack(side="left", padx=(0, 8), fill="x", expand=True)
        self.single_url_entry.bind("<Return>", lambda e: self.add_track())
        self._attach_clipboard_menu(self.single_url_entry)

        self.paste_single_btn = ctk.CTkButton(
            add_frame, text="Paste", width=65,
            fg_color="#3a7ebf", hover_color="#2b6399",
            command=lambda: self._paste_into_entry(self.single_url_entry, replace_all=True)
        )
        self.paste_single_btn.pack(side="left", padx=(0, 6))

        self.add_button = ctk.CTkButton(
            add_frame, text="+ Add", width=70, command=self.add_track
        )
        self.add_button.pack(side="left")

        # Track list with scrollbar
        self.track_list_frame = ctk.CTkScrollableFrame(
            tab, height=140, label_text="Tracks"
        )
        self.track_list_frame.pack(pady=5, padx=15, fill="both", expand=True)

        self.track_count_label = ctk.CTkLabel(
            tab, text="0 tracks added", text_color="gray",
            font=ctk.CTkFont(size=12)
        )
        self.track_count_label.pack(pady=(0, 2))

        # Action buttons row
        btn_frame = ctk.CTkFrame(tab, fg_color="transparent")
        btn_frame.pack(pady=(0, 5))

        self.clear_button = ctk.CTkButton(
            btn_frame, text="Clear All", width=90,
            fg_color="gray", hover_color="#555555",
            command=self.clear_tracks
        )
        self.clear_button.pack(side="left", padx=5)

    # ── Custom Playlist Actions ───────────────────────────────────
    def add_track(self):
        url = self.single_url_entry.get().strip()
        if not url:
            return

        self.custom_tracks.append(url)
        self.single_url_entry.delete(0, "end")
        self._refresh_track_list()

    def remove_track(self, index):
        if 0 <= index < len(self.custom_tracks):
            self.custom_tracks.pop(index)
            self._refresh_track_list()

    def clear_tracks(self):
        self.custom_tracks.clear()
        self._refresh_track_list()

    def _refresh_track_list(self):
        # Destroy existing children
        for widget in self.track_list_frame.winfo_children():
            widget.destroy()

        for i, url in enumerate(self.custom_tracks):
            row = ctk.CTkFrame(self.track_list_frame, fg_color="transparent")
            row.pack(fill="x", pady=1)

            # Track number
            ctk.CTkLabel(
                row, text=f"{i + 1}.", width=30,
                font=ctk.CTkFont(size=12, weight="bold")
            ).pack(side="left", padx=(5, 2))

            # Truncated URL display
            display_url = url if len(url) <= 55 else url[:52] + "..."
            ctk.CTkLabel(
                row, text=display_url, font=ctk.CTkFont(size=11),
                anchor="w"
            ).pack(side="left", fill="x", expand=True, padx=2)

            # Remove button
            idx = i  # capture loop variable
            ctk.CTkButton(
                row, text="✕", width=28, height=24,
                fg_color="#cc3333", hover_color="#aa2222",
                font=ctk.CTkFont(size=12),
                command=lambda idx=idx: self.remove_track(idx)
            ).pack(side="right", padx=5)

        count = len(self.custom_tracks)
        self.track_count_label.configure(
            text=f"{count} track{'s' if count != 1 else ''} added"
        )

    # ── Progress Hook ─────────────────────────────────────────────
    def progress_hook(self, d):
        if d['status'] == 'downloading':
            percent_str = d.get('_percent_str', '0.0%').strip()
            try:
                clean_percent = ''.join(c for c in percent_str if c.isdigit() or c == '.')
                if clean_percent:
                    percent = float(clean_percent) / 100.0
                    self.progress_bar.set(percent)

                speed = d.get('_speed_str', '').strip()
                self.after(0, lambda: self.status_label.configure(
                    text=f"Downloading... {percent_str} (Speed: {speed})"
                ))
            except Exception:
                self.after(0, lambda: self.status_label.configure(
                    text=f"Downloading... {percent_str}"
                ))

        elif d['status'] == 'finished':
            self.after(0, lambda: self.status_label.configure(
                text="Processing audio... Please wait."
            ))
            self.after(0, lambda: self.progress_bar.set(1.0))

    def choose_output_dir(self):
        selected = filedialog.askdirectory(
            initialdir=self.output_dir,
            title="Select Download Location"
        )
        if selected:
            self.output_dir = selected
            short = selected if len(selected) <= 28 else "..." + selected[-25:]
            self.location_label.configure(text=f"Save in: {short}")

    # ── Download Logic ────────────────────────────────────────────
    def _playlist_download_thread(self, url, quality, output_dir, folder_name):
        """Download a full YouTube playlist."""
        try:
            retcode = download_playlist(
                url, output_path=output_dir, quality=quality,
                folder_name=folder_name or None,
                progress_hook=self.progress_hook
            )
            if retcode:
                self.after(0, lambda: self.status_label.configure(
                    text="Finished, but some tracks failed. See console for details.",
                    text_color="orange"
                ))
            else:
                dest = os.path.join(output_dir, folder_name) if folder_name else output_dir
                self.after(0, lambda dest=dest: self.status_label.configure(
                    text=f"Download completed! Saved in: {dest}", text_color="green"
                ))
        except Exception as e:
            self.after(0, lambda: self.status_label.configure(
                text=f"Error: {e}", text_color="red"
            ))
        finally:
            self._finish_download()

    def _custom_download_thread(self, urls, quality, output_dir, folder_name):
        """Download individual tracks from the custom playlist."""
        total = len(urls)
        failed = []
        target_folder = folder_name or "Custom Playlist"

        for i, url in enumerate(urls, 1):
            self.after(0, lambda i=i, total=total: self.status_label.configure(
                text=f"Downloading track {i}/{total}...", text_color="white"
            ))
            self.after(0, lambda: self.progress_bar.set(0))

            try:
                download_single_video(
                    url, output_path=output_dir, quality=quality,
                    playlist_name=target_folder,
                    progress_hook=self.progress_hook
                )
            except Exception as e:
                failed.append((i, url, str(e)))

        # Final status
        dest = os.path.join(output_dir, target_folder)
        if failed:
            self.after(0, lambda: self.status_label.configure(
                text=f"Done with {len(failed)} error(s) out of {total} tracks.",
                text_color="orange"
            ))
        else:
            self.after(0, lambda dest=dest: self.status_label.configure(
                text=f"All {total} tracks saved in: {dest}",
                text_color="green"
            ))

        self._finish_download()

    def _finish_download(self):
        self._is_downloading = False
        self.after(0, lambda: self.download_button.configure(state="normal"))
        self.after(0, lambda: self.progress_bar.set(0))

    def start_download(self):
        if self._is_downloading:
            return

        quality = self.quality_var.get()
        folder_name = self.folder_entry.get().strip()
        output_dir = self.output_dir
        current_tab = self.tabview.get()

        if current_tab == "Playlist URL":
            url = self.url_entry.get().strip()
            if not url:
                self.status_label.configure(
                    text="Please enter a valid URL.", text_color="red"
                )
                return

            self._is_downloading = True
            self.status_label.configure(text="Starting download...", text_color="white")
            self.progress_bar.set(0)
            self.download_button.configure(state="disabled")

            thread = threading.Thread(
                target=self._playlist_download_thread,
                args=(url, quality, output_dir, folder_name)
            )
            thread.daemon = True
            thread.start()

        elif current_tab == "Custom Playlist":
            if not self.custom_tracks:
                self.status_label.configure(
                    text="Add at least one track URL first.", text_color="red"
                )
                return

            urls = list(self.custom_tracks)  # snapshot
            self._is_downloading = True
            self.status_label.configure(text="Starting download...", text_color="white")
            self.progress_bar.set(0)
            self.download_button.configure(state="disabled")

            thread = threading.Thread(
                target=self._custom_download_thread,
                args=(urls, quality, output_dir, folder_name)
            )
            thread.daemon = True
            thread.start()


if __name__ == "__main__":
    app = DownloaderApp()
    app.mainloop()
