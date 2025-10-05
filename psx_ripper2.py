import tkinter as tk
from tkinter import filedialog, messagebox, ttk

import os
import struct
import threading

from tkinter import ttk

from tkinter import *
from tkinter.ttk import *

class SOUNDSPSXRipper:
    def __init__(self, root):
        self.root = root
        self.root.title("Chef's Luv Shack PS1 SOUNDS.PSX Ripper")
        self.root.geometry("500x300")
        self.root.resizable(True, True)
        
        self.sounds_file_path = tk.StringVar()
        self.output_dir = tk.StringVar()
        self.progress = tk.DoubleVar()
        self.status_text = tk.StringVar(value="Ready rip VAG files")
        
        self.setup_ui()

        style = ttk.Style()
        style.theme_use('clam')
        
    def setup_ui(self):
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        
        ttk.Label(main_frame, text="File:").grid(row=0, column=0, sticky=tk.W, pady=5)
        ttk.Entry(main_frame, textvariable=self.sounds_file_path, width=50).grid(row=0, column=1, sticky=(tk.W, tk.E), pady=5, padx=(5, 0))
        ttk.Button(main_frame, text="Browse", command=self.browse_sounds_file).grid(row=0, column=2, pady=5, padx=(5, 0))
        
        ttk.Label(main_frame, text="Output Directory:").grid(row=1, column=0, sticky=tk.W, pady=5)
        ttk.Entry(main_frame, textvariable=self.output_dir, width=50).grid(row=1, column=1, sticky=(tk.W, tk.E), pady=5, padx=(5, 0))
        ttk.Button(main_frame, text="Browse", command=self.browse_output_dir).grid(row=1, column=2, pady=5, padx=(5, 0))
        
        self.extract_button = ttk.Button(main_frame, text="Extract VAG Files", command=self.start_extraction)
        self.extract_button.grid(row=2, column=0, columnspan=3, pady=20)
        
        ttk.Label(main_frame, text="Progress:").grid(row=3, column=0, sticky=tk.W, pady=5)
        self.progress_bar = ttk.Progressbar(main_frame, variable=self.progress, maximum=100)
        self.progress_bar.grid(row=3, column=1, columnspan=2, sticky=(tk.W, tk.E), pady=5, padx=(5, 0))
        
        ttk.Label(main_frame, text="Status:").grid(row=4, column=0, sticky=tk.W, pady=5)
        ttk.Label(main_frame, textvariable=self.status_text).grid(row=4, column=1, columnspan=2, sticky=tk.W, pady=5, padx=(5, 0))
        
        ttk.Label(main_frame, text="Log:").grid(row=5, column=0, sticky=(tk.W, tk.N), pady=5)
        self.log_text = tk.Text(main_frame, height=8, width=60)
        self.log_text.grid(row=6, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)
        
        scrollbar = ttk.Scrollbar(main_frame, orient=tk.VERTICAL, command=self.log_text.yview)
        scrollbar.grid(row=6, column=3, sticky=(tk.N, tk.S), pady=5)
        self.log_text.configure(yscrollcommand=scrollbar.set)
        
        main_frame.rowconfigure(6, weight=1)
        
    def browse_sounds_file(self):
        filename = filedialog.askopenfilename(
            title="Select PSX file",
            filetypes=[("PSX Files", "*.psx"), ("All files", "*.*")]
        )
        if filename:
            self.sounds_file_path.set(filename)
            output_dir = os.path.join(os.path.dirname(filename), "extracted_vag_files")
            self.output_dir.set(output_dir)
            self.log(f"Selected PSX file: {filename}")
            
    def browse_output_dir(self):
        directory = filedialog.askdirectory(title="Select output directory")
        if directory:
            self.output_dir.set(directory)
            self.log(f"Selected output directory: {directory}")
            
    def log(self, message):
        self.log_text.insert(tk.END, message + "\n")
        self.log_text.see(tk.END)
        self.root.update_idletasks()
        
    def start_extraction(self):
        if not self.sounds_file_path.get():
            messagebox.showerror("Error", "Please select a PSX file")
            return
            
        if not self.output_dir.get():
            messagebox.showerror("Error", "Please select an output directory")
            return
            
        self.extract_button.config(state="disabled")
        
        thread = threading.Thread(target=self.extract_vag_files)
        thread.daemon = True
        thread.start()
        
    def extract_vag_files(self):
        try:
            sounds_path = self.sounds_file_path.get()
            output_path = self.output_dir.get()
            
            os.makedirs(output_path, exist_ok=True)
            
            self.status_text.set("Reading PSX file...")
            self.log("Starting extraction process...")
            
            with open(sounds_path, 'rb') as f:
                data = f.read()
                
            vag_files_found = 0
            position = 0
            file_size = len(data)
            
            self.log("Scan VAGp headers...")
            
            while position < file_size - 4:
                if data[position:position + 4] == b'VAGp':
                    vag_start = position
                    
                    next_vag_pos = self.find_next_vag_header(data, position + 4)
                    vag_end = next_vag_pos if next_vag_pos != -1 else file_size
                    
                    vag_data = data[vag_start:vag_end]
                    
                    if self.is_valid_vag_data(vag_data):
                        filename = self.extract_vag_filename(vag_data, vag_files_found)
                        output_file = os.path.join(output_path, filename)
                        
                        with open(output_file, 'wb') as vag_file:
                            vag_file.write(vag_data)
                            
                        vag_files_found += 1
                        self.log(f"Extracted: {filename} (size: {len(vag_data)} bytes)")
                        
                        progress_percent = (position / file_size) * 100
                        self.progress.set(progress_percent)
                        
                    position = vag_end
                else:
                    position += 1
                    
                if position % 10000 == 0:
                    progress_percent = (position / file_size) * 100
                    self.progress.set(progress_percent)
                    self.status_text.set(f"Scan... Found {vag_files_found} VAG files")
                    
            self.progress.set(100)
            self.status_text.set(f"Extraction complete. Found {vag_files_found} VAG files")
            self.log(f"Extraction completed. Total VAG files extracted: {vag_files_found}")
            
            messagebox.showinfo("Success", f"Extraction complete.\nFound {vag_files_found} VAG files")
            
        except Exception as e:
            error_msg = f"Error during extraction: {str(e)}"
            self.log(error_msg)
            messagebox.showerror("Error", error_msg)
        finally:
            self.extract_button.config(state="normal")
            self.progress.set(0)
            
    def find_next_vag_header(self, data, start_pos):
        file_size = len(data)
        position = start_pos
        
        while position < file_size - 4:
            if data[position:position + 4] == b'VAGp':
                return position
            position += 1
            
        return -1
        
    def is_valid_vag_data(self, data):
        if len(data) < 64:
            return False
            
        if data[0:4] != b'VAGp':
            return False
            
        return True

    def extract_vag_filename(self, vag_data, index):
        try:
            if len(vag_data) >= 48:
                name_bytes = vag_data[32:48]
                name = name_bytes.split(b'\x00')[0].decode('ascii', errors='ignore').strip()
                
                if name and all(c.isalnum() or c in '_- ' for c in name):
                    filename = f"{name}.vag"
                else:
                    filename = f"sound_{index:04d}.vag"
            else:
                filename = f"sound_{index:04d}.vag"
                
        except:
            filename = f"sound_{index:04d}.vag"
            
        invalid_chars = '<>:"/\\|?*'
        for char in invalid_chars:
            filename = filename.replace(char, '_')
            
        return filename

def main():
    root = tk.Tk()
    app = SOUNDSPSXRipper(root)
    root.mainloop()

if __name__ == "__main__":
    main()