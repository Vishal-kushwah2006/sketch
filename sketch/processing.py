"""Sketch engine. Pure OpenCV/NumPy, no GUI code."""
from dataclasses import dataclass
import cv2
import numpy as np
from PIL import Image, ImageOps

EXTENSIONS = (".jpg", ".jpeg", ".png", ".webp")


@dataclass
class Settings:
    """Slider values, 0-100, where 50 is neutral."""
    intensity: float = 50
    brightness: float = 50
    contrast: float = 50
    detail: float = 50
    smoothness: float = 30
    edges: float = 50


def load_image(path):
    """Open a supported image, apply camera rotation, flatten transparency."""
    if not str(path).lower().endswith(EXTENSIONS):
        raise ValueError("Unsupported file. Choose a JPG, JPEG, PNG or WEBP image.")
    with Image.open(path) as src:
        rgba = ImageOps.exif_transpose(src).convert("RGBA")
    white = Image.new("RGBA", rgba.size, "white")
    return Image.alpha_composite(white, rgba).convert("RGB")


def _dodge(gray, sigma):
    """Colour dodge of the grayscale with its blurred negative."""
    blur = cv2.GaussianBlur(255 - gray, (0, 0), sigma)
    return cv2.divide(gray, 255 - blur, scale=256)


def _gamma(img, g):
    return (np.power(img / 255.0, g) * 255).astype(np.uint8)


def _multiply(a, b):
    return cv2.multiply(a, b, scale=1 / 255)


def _lines(gray, edges, k):
    """Soft dark contour lines on white."""
    high = 220 - edges * 1.6
    canny = cv2.Canny(cv2.GaussianBlur(gray, (0, 0), 1.2 * k), high * 0.4, high)
    return 255 - cv2.GaussianBlur(canny, (0, 0), 0.6 * k)


def _noise(shape, k):
    rng = np.random.default_rng(7)  # fixed seed: preview and export match
    small = rng.random((int(shape[0] / k) + 1, int(shape[1] / k) + 1)).astype(np.float32)
    return cv2.resize(small, (shape[1], shape[0]))


def _strokes(shape, k, flip=False):
    """Diagonal pencil strokes made by motion-blurring noise."""
    n = max(3, int(13 * k)) | 1
    kernel = np.eye(n, dtype=np.float32) / n
    if not flip:
        kernel = np.fliplr(kernel)
    s = cv2.filter2D(_noise(shape, k), -1, kernel)
    return cv2.normalize(s, None, 0, 1, cv2.NORM_MINMAX)


def convert(image, style, s=None):
    """Return a sketch of an RGB PIL image at its original resolution."""
    s = s or Settings()
    gray = cv2.cvtColor(np.asarray(image), cv2.COLOR_RGB2GRAY)
    k = max(max(gray.shape) / 1000, 0.4)  # scale effects with resolution

    if s.smoothness > 0:  # edge-preserving smoothing
        gray = cv2.bilateralFilter(gray, 7, s.smoothness, 3 * k)
    gray = cv2.createCLAHE(1.6, (8, 8)).apply(gray)
    soft = cv2.GaussianBlur(gray, (0, 0), 2 * k)
    gray = cv2.addWeighted(gray, 1 + s.detail / 60, soft, -s.detail / 60, 0)
    lines = _lines(gray, s.edges, k)
    paper = (238 + _noise(gray.shape, k) * 17).astype(np.uint8)

    if style == "Classic Pencil":
        out = _gamma(_dodge(gray, 9 * k), 1.6)
    elif style == "Realistic Graphite":
        tone = cv2.addWeighted(gray, 0.4, np.full_like(gray, 255), 0.6, 0)
        out = _multiply(_multiply(_gamma(_dodge(gray, 18 * k), 1.5), tone), paper)
    elif style == "Fine-Line":
        block = int(9 * k) * 2 + 3
        thin = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                     cv2.THRESH_BINARY, block, 13 - s.edges / 12)
        out = _multiply(cv2.GaussianBlur(thin, (0, 0), 0.6 * k), lines)
    elif style == "Dark Pencil":
        tone = cv2.addWeighted(gray, 0.6, np.full_like(gray, 255), 0.4, 0)
        out = _multiply(_gamma(_dodge(gray, 14 * k), 2.4), tone)
    elif style == "Light Pencil":
        out = cv2.addWeighted(_dodge(gray, 6 * k), 0.8, np.full_like(gray, 255), 0.2, 0)
    elif style == "Charcoal":
        grain = 0.65 + _strokes(gray.shape, k) * 0.7
        shade = np.clip((255 - _gamma(gray, 0.9).astype(np.float32)) * grain, 0, 255)
        out = _multiply(255 - shade.astype(np.uint8), _gamma(_dodge(gray, 25 * k), 2))
        out = _multiply(out, paper)
    elif style == "Artistic Hand-Drawn":
        out = _gamma(_dodge(gray, 11 * k), 1.4).astype(np.float32)
        for flip, level in ((False, 165), (True, 90)):  # cross-hatch shadows
            mask = np.clip((level - soft.astype(np.float32)) / 60, 0, 1)
            out *= 1 - mask * _strokes(gray.shape, k, flip) * 0.75
        out = _multiply(out.astype(np.uint8), lines)
    elif style == "Black and White":
        block = int(20 * k) * 2 + 3
        ink = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                    cv2.THRESH_BINARY, block, 8)
        out = cv2.addWeighted(ink, 0.7, gray, 0.3, 0)
    else:
        raise ValueError(f"Unknown style: {style}")

    if style not in ("Fine-Line", "Black and White"):
        weight = s.edges / 200
        out = cv2.addWeighted(out, 1 - weight, _multiply(out, lines), weight, 0)
    out = _gamma(out, 0.4 + s.intensity / 83)
    alpha = 0.5 + s.contrast / 100
    beta = 128 * (1 - alpha) + (s.brightness - 50) * 1.6
    return Image.fromarray(cv2.convertScaleAbs(out, alpha=alpha, beta=beta)).convert("RGB")


STYLES = ["Classic Pencil", "Realistic Graphite", "Fine-Line", "Dark Pencil",
          "Light Pencil", "Charcoal", "Artistic Hand-Drawn", "Black and White"]
