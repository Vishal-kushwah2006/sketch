# 🎨 Sketch Studio – Photo to Sketch Converter

**Sketch Studio** is a modern Python-based desktop application that transforms ordinary photographs into beautiful, realistic pencil sketches and artistic drawings.

Built with Python, OpenCV, CustomTkinter, and Pillow, the application provides multiple sketch styles, customizable editing controls, and a modern user interface for creating artistic images effortlessly.

---

## ✨ Features

### 📸 Image Upload
- Upload images directly from your computer.
- Supports JPG, JPEG, PNG, and WEBP formats.
- Preview uploaded photographs.
- Easy image selection and management.

### ✏️ Multiple Sketch Styles
Transform photographs into different artistic styles:

- Classic Pencil Sketch
- Realistic Graphite Sketch
- Fine-Line Pencil Drawing
- Dark Pencil Sketch
- Light Pencil Sketch
- Charcoal Drawing
- Artistic Hand-Drawn Sketch
- Black & White Sketch

### 🎛️ Advanced Editing Controls
Customize your sketches using:
- Sketch Intensity
- Brightness Adjustment
- Contrast Adjustment
- Detail Enhancement
- Smoothness Control
- Edge Detection Adjustment

### 🔍 Image Comparison
- Compare original and converted images.
- Before-and-after preview.
- Zoom-in and zoom-out functionality.
- Full-screen image preview.

### 💾 Export & Download
- Export sketches in PNG format.
- Save images in JPG format.
- Preserve image resolution.
- Choose your preferred destination folder.

### 🌙 Modern User Interface
- Premium dark-themed interface.
- Modern buttons and rounded components.
- Professional typography.
- Interactive navigation.
- Smooth transitions and user-friendly controls.

---

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core Programming Language |
| CustomTkinter | Modern Desktop Interface |
| OpenCV | Image Processing |
| Pillow (PIL) | Image Handling |
| NumPy | Image Manipulation |
| PyInstaller | Windows Executable Creation |

---

## 📂 Project Structure

```text
sketch_studio/
│
├── main.py
├── requirements.txt
├── README.md
│
└── sketch/
    ├── __init__.py
    ├── app.py
    ├── widgets.py
    └── processing.py
```

### File Description

- `main.py` – Application entry point.
- `app.py` – Main application window, pages, and export functionality.
- `widgets.py` – UI components and before-and-after image viewer.
- `processing.py` – Image processing and sketch generation engine.
- `requirements.txt` – Required Python libraries.
- `README.md` – Project documentation.

---

## ⚙️ Installation & Setup

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

### 2. Navigate to the Project Directory

```bash
cd sketch_studio
```

### 3. Create a Virtual Environment

```bash
python -m venv .venv
```

### 4. Activate the Virtual Environment

**Windows:**

```bash
.venv\Scripts\activate
```

**macOS/Linux:**

```bash
source .venv/bin/activate
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

---

## ▶️ Run the Application

Execute the following command:

```bash
python main.py
```

The Sketch Studio desktop application will launch.

---

## 🖥️ Build Windows Executable (.exe)

You can convert the Python application into a standalone Windows executable using PyInstaller.

### Install PyInstaller

```bash
pip install pyinstaller
```

### Generate Executable

```bash
pyinstaller --noconfirm --windowed --onefile --name SketchStudio --collect-all customtkinter --collect-all tkinterdnd2 main.py
```

After successful compilation, find your executable inside:

```text
dist/
└── SketchStudio.exe
```

---

## 🧠 How It Works

Sketch Studio uses computer vision techniques to transform photographs into pencil sketches.

The image processing workflow includes:

1. **Grayscale Conversion:** Converts the original photograph into grayscale.
2. **Image Inversion:** Creates an inverted version of the grayscale image.
3. **Gaussian Blur:** Applies smoothing to the inverted image.
4. **Color Dodge Blending:** Combines the grayscale and blurred images to generate a pencil-sketch effect.
5. **Edge Detection:** Identifies important edges and details.
6. **Contrast Enhancement:** Improves the final sketch appearance.

These techniques help produce artistic sketch effects from ordinary photographs.

---

## 🎯 Project Objectives

- Explore Python-based computer vision.
- Understand image processing using OpenCV.
- Develop a modern desktop application.
- Implement different artistic image transformations.
- Improve Python programming and GUI development skills.
- Build a practical image-processing project.

---

## 🚀 Future Improvements

Potential future enhancements include:

- AI-powered sketch generation.
- Realistic portrait sketch conversion.
- Additional artistic filters.
- Batch image conversion.
- Custom sketch presets.
- Advanced image editing tools.
- Improved image comparison features.
- Cloud-based image processing.

---

## 👨‍💻 Developer

**Developed by: Vishal Kushwah**

Python Developer | Cybersecurity Enthusiast | AI/ML Learner

---

## 📜 License

This project is developed for educational and personal development purposes.

---

⭐ If you find this project interesting, consider giving the repository a star!
