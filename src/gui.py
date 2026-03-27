"""GUI for PDF Compressor"""
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import threading
import os
from pathlib import Path
from pdf_compressor import compress_pdf


class PDFCompressorGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("PDF Compressor")
        self.root.geometry("650x700")
        self.root.resizable(True, True)
        
        # Selected file path
        self.selected_file = tk.StringVar()
        self.compression_value = tk.IntVar(value=50)
        self.is_compressing = False
        
        # Create UI
        self.create_widgets()
        
    def create_widgets(self):
        """Create GUI widgets"""
        # Title
        title_label = ttk.Label(self.root, text="PDF Compressor", font=("Arial", 18, "bold"))
        title_label.pack(pady=20)
        
        # File selection section
        file_frame = ttk.LabelFrame(self.root, text="Select PDF File", padding=10)
        file_frame.pack(fill="x", padx=20, pady=10)
        
        file_label = ttk.Label(file_frame, text="No file selected", foreground="gray")
        file_label.pack(side="left", fill="x", expand=True)
        self.file_label = file_label
        
        browse_btn = ttk.Button(file_frame, text="Browse", command=self.select_file)
        browse_btn.pack(side="right", padx=5)
        
        # Compression percentage section
        compression_frame = ttk.LabelFrame(self.root, text="Compression Level", padding=10)
        compression_frame.pack(fill="x", padx=20, pady=10)
        
        # Slider
        slider_frame = ttk.Frame(compression_frame)
        slider_frame.pack(fill="x", pady=10)
        
        ttk.Label(slider_frame, text="100%").pack(side="left")
        
        slider = ttk.Scale(
            slider_frame,
            from_=10,
            to=100,
            orient="horizontal",
            variable=self.compression_value,
            command=self.update_compression_label
        )
        slider.pack(side="left", fill="x", expand=True, padx=5)
        
        ttk.Label(slider_frame, text="10%").pack(side="left")
        
        # Value display
        value_frame = ttk.Frame(compression_frame)
        value_frame.pack(fill="x", pady=5)
        
        ttk.Label(value_frame, text="Target size:").pack(side="left")
        self.compression_label = ttk.Label(value_frame, text="50%", foreground="blue", font=("Arial", 12, "bold"))
        self.compression_label.pack(side="left", padx=5)
        
        # Info text
        info_text = "Lower percentage = smaller file size (quality may decrease)"
        info_label = ttk.Label(compression_frame, text=info_text, foreground="gray", font=("Arial", 9))
        info_label.pack(pady=5)
        
        # Compression button
        button_frame = ttk.Frame(self.root)
        button_frame.pack(pady=20)
        
        self.compress_btn = ttk.Button(button_frame, text="Compress PDF", command=self.compress_pdf_thread)
        self.compress_btn.pack()
        
        # Progress bar
        self.progress = ttk.Progressbar(self.root, mode="indeterminate")
        self.progress.pack(fill="x", padx=20, pady=10)
        
        # Status/Result text
        result_frame = ttk.LabelFrame(self.root, text="Result / Logs", padding=10)
        result_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Use grid layout for better text widget with scrollbar
        result_frame.grid_rowconfigure(0, weight=1)
        result_frame.grid_columnconfigure(0, weight=1)
        
        self.result_text = tk.Text(result_frame, height=12, width=60, state="disabled", wrap="word", bg="white", fg="black")
        self.result_text.grid(row=0, column=0, sticky="nsew")
        
        # Scrollbar for result text
        scrollbar = ttk.Scrollbar(result_frame, orient="vertical", command=self.result_text.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.result_text.config(yscrollcommand=scrollbar.set)
        
    def update_compression_label(self, value):
        """Update compression label as slider changes"""
        self.compression_label.config(text=f"{int(float(value))}%")
        
    def select_file(self):
        """Select a PDF file"""
        file_path = filedialog.askopenfilename(
            title="Select PDF file",
            filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")]
        )
        
        if file_path:
            self.selected_file.set(file_path)
            filename = os.path.basename(file_path)
            self.file_label.config(text=filename, foreground="black")
            self.update_result_text("", clear=True)
            
    def compress_pdf_thread(self):
        """Run compression in a separate thread"""
        if not self.selected_file.get():
            messagebox.showwarning("Warning", "Please select a PDF file first")
            return
            
        # Start compression in background thread
        thread = threading.Thread(target=self.compress_pdf)
        thread.daemon = True
        thread.start()
        
    def compress_pdf(self):
        """Compress the selected PDF"""
        try:
            self.is_compressing = True
            self.compress_btn.config(state="disabled")
            self.progress.start()
            self.update_result_text("Compressing PDF...", clear=True)
            
            input_path = self.selected_file.get()
            compression_pct = self.compression_value.get()
            
            # Generate output path
            input_file = Path(input_path)
            output_path = input_file.parent / f"{input_file.stem}_compressed.pdf"
            
            # Perform compression
            success, message = compress_pdf(input_path, str(output_path), compression_pct)
            
            self.progress.stop()
            
            if success:
                self.update_result_text(message)
                messagebox.showinfo("Success", f"Compressed PDF saved to:\n{output_path}")
            else:
                self.update_result_text(message)
                messagebox.showerror("Error", message)
                
        except Exception as e:
            self.progress.stop()
            error_msg = f"Error: {str(e)}"
            self.update_result_text(error_msg)
            messagebox.showerror("Error", error_msg)
            
        finally:
            self.is_compressing = False
            self.compress_btn.config(state="normal")
            
    def update_result_text(self, text, clear=False):
        """Update result text area"""
        self.result_text.config(state="normal")
        if clear:
            self.result_text.delete("1.0", "end")
        self.result_text.insert("end", text)
        self.result_text.config(state="disabled")
        self.result_text.see("end")


def main():
    root = tk.Tk()
    app = PDFCompressorGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
