# Realistic Shadow Generator

A Python CLI tool that generates realistic drop shadows for image compositing.

## Features

- 🎯 **Directional lighting control** - Adjust light angle (0-360°) and elevation (0-90°)
- 🖤 **Contact shadow** - Sharp, dark shadows near the contact point that fade with distance  
- 🌫️ **Soft falloff** - Blur increases with shadow distance for realism
- ✂️ **Silhouette-accurate** - Shadows match the exact shape of the subject
- 🌊 **Depth warping (bonus)** - Shadow bending on uneven surfaces using depth maps

## Installation

1. Clone or download this repository
2. Create a virtual environment:
   ```bash
   python -m venv .venv
   .venv\Scripts\activate  # On Windows
   source .venv/bin/activate  # On macOS/Linux
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

### Basic usage:
```bash
python shadow-gen.py --foreground subject.png --background scene.png
```

### With custom lighting:
```bash
python shadow-gen.py \
  --foreground subject.png \
  --background scene.png \
  --angle 45 \
  --elevation 60 \
  --output ./results
```

### With depth map (bonus mode):
```bash
python shadow-gen.py \
  --foreground subject.png \
  --background scene.png \
  --depth depth_map.png \
  --output ./results
```

### With automatic background removal:
```bash
python shadow-gen.py \
  --foreground subject.png \
  --background scene.png \
  --remove-bg
```

## Arguments

| Argument | Description | Default |
|----------|-------------|---------|
| `--foreground` | Subject image (PNG with transparency) | Required |
| `--background` | Background image | Required |
| `--depth` | Depth map for advanced shadow warping | Optional |
| `--angle` | Light direction in degrees (0-360) | 45 |
| `--elevation` | Light height in degrees (0-90) | 60 |
| `--output` | Output directory | `./output` |
| `--remove-bg` | Auto-remove background from foreground using AI | Off |

## Output

Generates 3 files in the output directory:
- `composite.png` - Final composite with shadow
- `shadow_only.png` - Debug: shadow mask alone
- `mask_debug.png` - Debug: subject silhouette mask

## Examples

Test with the included sample images:
```bash
python shadow-gen.py \
  --foreground Shadow-Files/foreground.png \
  --background Shadow-Files/background.png \
  --output ./output
```

## How it works

1. **Mask Extraction** - Extracts the subject silhouette from transparency
2. **Shadow Projection** - Projects the shadow based on light angle and elevation
3. **Distance Transform** - Calculates distance from every pixel to the subject
4. **Contact Shadow** - Creates a sharp, dark shadow near contact points
5. **Soft Falloff** - Applies blur and opacity falloff based on distance
6. **Depth Warping (optional)** - Warps shadow based on depth map for surface details
7. **Compositing** - Blends shadow onto background and places subject on top

## Requirements

- Python 3.8+
- Pillow (image processing)
- NumPy (numerical arrays)
- SciPy (distance transforms, Gaussian filtering)
- OpenCV (optional, for advanced image handling)
- rembg (optional, for AI background removal)

## License

MIT
