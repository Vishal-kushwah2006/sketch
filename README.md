# Sketch Studio

## Structure
    sketch_studio/
    ├── main.py              start here
    ├── requirements.txt
    ├── README.md
    └── sketch/
        ├── __init__.py
        ├── app.py           window, pages, export
        ├── widgets.py       before/after viewer
        └── processing.py    sketch engine

## Install (Python 3.10+)
    cd sketch_studio
    python -m venv .venv
    .venv\Scripts\activate          (macOS/Linux: source .venv/bin/activate)
    pip install -r requirements.txt

Linux may also need: sudo apt install python3-tk

## Run
    python main.py

## Build a Windows .exe (run on Windows)
    pip install pyinstaller
    pyinstaller --noconfirm --windowed --onefile --name SketchStudio --collect-all customtkinter --collect-all tkinterdnd2 main.py

The result is dist\SketchStudio.exe.
