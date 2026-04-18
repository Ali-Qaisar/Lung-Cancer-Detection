"""
Lung Cancer Detection - GUI Testing
Select images using a graphical interface
"""
import os
import json
import numpy as np
import tkinter as tk
from tkinter import filedialog, messagebox
from tkinter import ttk
from tensorflow import keras
from PIL import Image, ImageTk

IMG_SIZE = 380

class LungCancerDetectorGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Lung Cancer Detection System")
        
        # Make window responsive
        self.root.geometry("1000x800")
        self.root.minsize(800, 600)
        self.root.configure(bg='#f0f0f0')
        
        # Configure grid weights for responsiveness
        self.root.grid_rowconfigure(0, weight=1)
        self.root.grid_columnconfigure(0, weight=1)
        
        self.model = None
        self.class_names = None
        self.current_image_path = None
        
        # Load model
        self.load_model()
        
        # Create GUI
        self.create_widgets()
        
        # Bind resize event
        self.root.bind('<Configure>', self.on_resize)
    
    def load_model(self):
        """Load trained model and class labels"""
        if not os.path.exists('lung_cancer_model.keras'):
            messagebox.showerror("Error", "Model file not found!\n\nPlease train the model first by running:\npython train.py")
            self.root.destroy()
            return
        
        if not os.path.exists('class_labels.json'):
            messagebox.showerror("Error", "Class labels file not found!\n\nPlease train the model first by running:\npython train.py")
            self.root.destroy()
            return
        
        try:
            self.model = keras.models.load_model('lung_cancer_model.keras')
            
            with open('class_labels.json', 'r') as f:
                class_indices = json.load(f)
            
            # Reverse mapping (index -> class name)
            self.class_names = {int(k): v for k, v in class_indices.items()}
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load model:\n{e}")
            self.root.destroy()
    
    def create_widgets(self):
        """Create GUI widgets"""
        # Main container with grid
        main_container = tk.Frame(self.root, bg='#f0f0f0')
        main_container.grid(row=0, column=0, sticky='nsew')
        main_container.grid_rowconfigure(1, weight=1)
        main_container.grid_columnconfigure(0, weight=1)
        
        # Title
        title_frame = tk.Frame(main_container, bg='#2c3e50', height=70)
        title_frame.grid(row=0, column=0, sticky='ew')
        title_frame.grid_propagate(False)
        
        title_label = tk.Label(
            title_frame,
            text="🫁 Lung Cancer Detection System",
            font=('Arial', 20, 'bold'),
            bg='#2c3e50',
            fg='white'
        )
        title_label.pack(expand=True)
        
        # Content area with two columns
        content_frame = tk.Frame(main_container, bg='#f0f0f0')
        content_frame.grid(row=1, column=0, sticky='nsew', padx=15, pady=15)
        content_frame.grid_rowconfigure(0, weight=1)
        content_frame.grid_columnconfigure(0, weight=1)
        content_frame.grid_columnconfigure(1, weight=1)
        
        # Left panel - Image
        left_panel = tk.Frame(content_frame, bg='#f0f0f0')
        left_panel.grid(row=0, column=0, sticky='nsew', padx=(0, 7))
        left_panel.grid_rowconfigure(0, weight=1)
        left_panel.grid_columnconfigure(0, weight=1)
        
        # Image display frame
        image_frame = tk.LabelFrame(
            left_panel,
            text="Selected Image",
            font=('Arial', 11, 'bold'),
            bg='white',
            padx=10,
            pady=10
        )
        image_frame.grid(row=0, column=0, sticky='nsew', pady=(0, 10))
        image_frame.grid_rowconfigure(0, weight=1)
        image_frame.grid_columnconfigure(0, weight=1)
        
        self.image_label = tk.Label(
            image_frame,
            text="No image selected\n\nClick 'Browse Image' or\n'Select from Test Cases'",
            font=('Arial', 11),
            bg='white',
            fg='gray'
        )
        self.image_label.grid(row=0, column=0, sticky='nsew')
        
        # Buttons frame
        button_frame = tk.Frame(left_panel, bg='#f0f0f0')
        button_frame.grid(row=1, column=0, sticky='ew')
        button_frame.grid_columnconfigure(0, weight=1)
        button_frame.grid_columnconfigure(1, weight=1)
        button_frame.grid_columnconfigure(2, weight=1)
        
        # Browse button
        self.browse_btn = tk.Button(
            button_frame,
            text="📁 Browse",
            command=self.browse_image,
            font=('Arial', 11, 'bold'),
            bg='#3498db',
            fg='white',
            padx=15,
            pady=12,
            cursor='hand2',
            relief='flat',
            borderwidth=0
        )
        self.browse_btn.grid(row=0, column=0, sticky='ew', padx=(0, 5))
        
        # Quick select from test cases
        self.test_cases_btn = tk.Button(
            button_frame,
            text="🔬 Test Cases",
            command=self.browse_test_cases,
            font=('Arial', 11, 'bold'),
            bg='#9b59b6',
            fg='white',
            padx=15,
            pady=12,
            cursor='hand2',
            relief='flat',
            borderwidth=0
        )
        self.test_cases_btn.grid(row=0, column=1, sticky='ew', padx=5)
        
        # Analyze button
        self.analyze_btn = tk.Button(
            button_frame,
            text="🔍 Analyze",
            command=self.analyze_image,
            font=('Arial', 11, 'bold'),
            bg='#27ae60',
            fg='white',
            padx=15,
            pady=12,
            cursor='hand2',
            relief='flat',
            state='disabled',
            borderwidth=0
        )
        self.analyze_btn.grid(row=0, column=2, sticky='ew', padx=(5, 0))
        
        # Right panel - Results
        right_panel = tk.Frame(content_frame, bg='#f0f0f0')
        right_panel.grid(row=0, column=1, sticky='nsew', padx=(7, 0))
        right_panel.grid_rowconfigure(0, weight=1)
        right_panel.grid_columnconfigure(0, weight=1)
        
        # Results frame with scrollbar
        results_container = tk.Frame(right_panel, bg='#f0f0f0')
        results_container.grid(row=0, column=0, sticky='nsew')
        results_container.grid_rowconfigure(0, weight=1)
        results_container.grid_columnconfigure(0, weight=1)
        
        self.results_frame = tk.LabelFrame(
            results_container,
            text="Analysis Results",
            font=('Arial', 11, 'bold'),
            bg='white',
            padx=15,
            pady=15
        )
        self.results_frame.grid(row=0, column=0, sticky='nsew')
        self.results_frame.grid_rowconfigure(0, weight=1)
        self.results_frame.grid_columnconfigure(0, weight=1)
        
        # Scrollable text widget for results
        results_scroll = tk.Scrollbar(self.results_frame)
        results_scroll.grid(row=0, column=1, sticky='ns')
        
        self.results_text = tk.Text(
            self.results_frame,
            font=('Courier', 10),
            bg='white',
            fg='gray',
            wrap='word',
            yscrollcommand=results_scroll.set,
            relief='flat',
            padx=10,
            pady=10
        )
        self.results_text.grid(row=0, column=0, sticky='nsew')
        results_scroll.config(command=self.results_text.yview)
        
        # Initial message
        self.results_text.insert('1.0', "No analysis performed yet\n\nSelect an image and click 'Analyze' to begin")
        self.results_text.config(state='disabled')
    
    def browse_image(self):
        """Browse for any image file"""
        file_path = filedialog.askopenfilename(
            title="Select an Image",
            filetypes=[
                ("Image files", "*.jpg *.jpeg *.png *.bmp *.gif"),
                ("All files", "*.*")
            ]
        )
        
        if file_path:
            self.load_image(file_path)
    
    def browse_test_cases(self):
        """Browse test cases folder"""
        test_cases_dir = "Sample/Test cases"
        
        if not os.path.exists(test_cases_dir):
            messagebox.showerror("Error", f"Test cases folder not found at:\n{test_cases_dir}")
            return
        
        file_path = filedialog.askopenfilename(
            title="Select Test Case Image",
            initialdir=test_cases_dir,
            filetypes=[
                ("Image files", "*.jpg *.jpeg *.png *.bmp *.gif"),
                ("All files", "*.*")
            ]
        )
        
        if file_path:
            self.load_image(file_path)
    
    def load_image(self, file_path):
        """Load and display selected image"""
        try:
            self.current_image_path = file_path
            
            # Load and resize image for display (responsive)
            img = Image.open(file_path)
            
            # Calculate size based on window
            max_width = max(300, self.root.winfo_width() // 2 - 100)
            max_height = max(300, self.root.winfo_height() - 250)
            
            img.thumbnail((max_width, max_height), Image.Resampling.LANCZOS)
            photo = ImageTk.PhotoImage(img)
            
            # Update image label
            self.image_label.configure(image=photo, text="")
            self.image_label.image = photo  # Keep a reference
            
            # Enable analyze button
            self.analyze_btn.configure(state='normal', bg='#27ae60')
            
            # Clear previous results
            self.results_text.config(state='normal')
            self.results_text.delete('1.0', 'end')
            self.results_text.insert('1.0', f"Image loaded: {os.path.basename(file_path)}\n\nClick 'Analyze' to detect lung cancer")
            self.results_text.tag_add("center", "1.0", "end")
            self.results_text.tag_config("center", foreground='black')
            self.results_text.config(state='disabled')
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load image:\n{e}")
    
    def analyze_image(self):
        """Analyze the selected image"""
        if not self.current_image_path:
            messagebox.showwarning("Warning", "Please select an image first")
            return
        
        try:
            # Show processing message
            self.results_text.config(state='normal')
            self.results_text.delete('1.0', 'end')
            self.results_text.insert('1.0', "🔄 Analyzing image, please wait...")
            self.results_text.tag_add("processing", "1.0", "end")
            self.results_text.tag_config("processing", foreground='#3498db', font=('Arial', 11, 'bold'))
            self.results_text.config(state='disabled')
            self.root.update()
            
            # Disable analyze button during processing
            self.analyze_btn.configure(state='disabled', bg='#95a5a6')
            
            # Preprocess image
            img = Image.open(self.current_image_path).convert('RGB')
            img = img.resize((IMG_SIZE, IMG_SIZE))
            img_array = np.array(img) / 255.0
            img_array = np.expand_dims(img_array, axis=0)
            
            # Predict
            predictions = self.model.predict(img_array, verbose=0)
            predicted_class_idx = np.argmax(predictions[0])
            confidence = predictions[0][predicted_class_idx] * 100
            
            # Get class name
            predicted_class = self.class_names[predicted_class_idx]
            
            # All probabilities
            all_probs = {self.class_names[i]: float(predictions[0][i] * 100) 
                         for i in range(len(predictions[0]))}
            
            # Display results
            self.display_results(predicted_class, confidence, all_probs)
            
            # Re-enable analyze button
            self.analyze_btn.configure(state='normal', bg='#27ae60')
            
        except Exception as e:
            messagebox.showerror("Error", f"Analysis failed:\n{e}")
            self.results_text.config(state='normal')
            self.results_text.delete('1.0', 'end')
            self.results_text.insert('1.0', "❌ Analysis failed")
            self.results_text.tag_add("error", "1.0", "end")
            self.results_text.tag_config("error", foreground='red')
            self.results_text.config(state='disabled')
            self.analyze_btn.configure(state='normal', bg='#27ae60')
    
    def display_results(self, prediction, confidence, all_probs):
        """Display analysis results"""
        # Clean up class name
        display_class = prediction.replace(' cases', '').upper()
        
        # Determine color based on prediction
        if 'malignant' in prediction.lower():
            color = '#e74c3c'  # Red
            icon = '⚠️'
        elif 'bengin' in prediction.lower():
            color = '#f39c12'  # Orange
            icon = '⚠️'
        else:
            color = '#27ae60'  # Green
            icon = '✓'
        
        # Get recommendation
        recommendation = self.get_recommendation(prediction, confidence)
        
        # Build results text
        results_text = f"{icon} PREDICTION: {display_class}\n\n"
        results_text += f"📊 Confidence: {confidence:.2f}%\n\n"
        results_text += "📈 Detailed Probabilities:\n"
        
        for class_name, prob in sorted(all_probs.items(), key=lambda x: x[1], reverse=True):
            clean_name = class_name.replace(' cases', '')
            bar_length = int(prob / 5)
            bar = '█' * bar_length
            results_text += f"   {clean_name:12s}: {prob:6.2f}% {bar}\n"
        
        results_text += f"\n💡 Recommendation:\n   {recommendation}\n"
        
        if confidence < 60:
            results_text += f"\n⚠️ Note: Low confidence ({confidence:.1f}%)\n   Consider additional analysis"
        
        results_text += "\n" + "="*50
        results_text += "\n⚠️ MEDICAL DISCLAIMER:"
        results_text += "\nThis is an AI assistance tool. NOT a replacement"
        results_text += "\nfor professional medical diagnosis."
        results_text += "\nConsult qualified medical professionals."
        
        # Update results text widget
        self.results_text.config(state='normal')
        self.results_text.delete('1.0', 'end')
        self.results_text.insert('1.0', results_text)
        
        # Apply color to prediction line
        self.results_text.tag_add("prediction", "1.0", "1.end")
        self.results_text.tag_config("prediction", foreground=color, font=('Arial', 12, 'bold'))
        
        self.results_text.config(state='disabled')
    
    def on_resize(self, event):
        """Handle window resize event"""
        # Reload image if one is loaded to fit new size
        if self.current_image_path and hasattr(self.image_label, 'image'):
            try:
                img = Image.open(self.current_image_path)
                max_width = max(300, self.root.winfo_width() // 2 - 100)
                max_height = max(300, self.root.winfo_height() - 250)
                img.thumbnail((max_width, max_height), Image.Resampling.LANCZOS)
                photo = ImageTk.PhotoImage(img)
                self.image_label.configure(image=photo)
                self.image_label.image = photo
            except:
                pass
    
    def get_recommendation(self, prediction, confidence):
        """Get medical recommendation"""
        pred_lower = prediction.lower()
        
        if 'malignant' in pred_lower:
            if confidence >= 90:
                return "HIGH RISK: Immediate medical attention strongly recommended"
            elif confidence >= 70:
                return "MODERATE RISK: Further examination advised"
            else:
                return "POSSIBLE RISK: Additional tests recommended"
        elif 'bengin' in pred_lower:
            return "BENIGN: Non-cancerous. Regular monitoring recommended"
        else:
            return "NORMAL: No immediate concerns detected"

def main():
    root = tk.Tk()
    app = LungCancerDetectorGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()
