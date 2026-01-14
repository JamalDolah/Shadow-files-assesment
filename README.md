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

## Setup: Extract Cutouts

Before compositing, extract subject cutouts from source images:

```bash
python extract_cutouts.py
```

This creates 4 clean cutouts in the `cutouts/` directory:
- `kid.png` - Subject with transparent background
- `kid_background.png` - Background without subject
- `car.png` - Alternative subject with transparency
- `city_background.png` - Alternative background

Use these cutouts for compositing to ensure subjects don't appear in both output images.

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

Test with extracted cutouts to create realistic subject swaps:

**Kid in cityscape with directional shadow:**
```bash
python shadow-gen.py \
  --foreground cutouts/kid.png \
  --background cutouts/city_background.png \
  --angle 45 \
  --elevation 60 \
  --output output_kid_in_city
```

**Car in studio with side lighting:**
```bash
python shadow-gen.py \
  --foreground cutouts/car.png \
  --background cutouts/kid_background.png \
  --angle 270 \
  --elevation 30 \
  --output output_car_in_studio
```

**Experiment with different light directions:**
```bash
# Light from left (long shadow to right)
python shadow-gen.py --foreground cutouts/kid.png --background cutouts/city_background.png --angle 0 --elevation 45 --output output_kid_rightlight

# Low angle light (very long shadow)
python shadow-gen.py --foreground cutouts/car.png --background cutouts/kid_background.png --angle 135 --elevation 20 --output output_car_longshade
```

## How it works

1. **Cutout Extraction** - `extract_cutouts.py` uses rembg to separate subjects from backgrounds
2. **Mask Extraction** - Extracts the subject silhouette from transparency
3. **Shadow Projection** - Projects the shadow based on light angle and elevation
4. **Distance Transform** - Calculates distance from every pixel to the subject
5. **Contact Shadow** - Creates a sharp, dark shadow near contact points
6. **Soft Falloff** - Applies blur and opacity falloff based on distance
7. **Depth Warping (optional)** - Warps shadow based on depth map for surface details
8. **Compositing** - Blends shadow onto background and places subject on top

## Requirements

- Python 3.8+
- Pillow (image processing)
- NumPy (numerical arrays)
- SciPy (distance transforms, Gaussian filtering)
- OpenCV (optional, for advanced image handling)
- rembg (optional, for AI background removal)

## License

MIT
