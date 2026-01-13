"""
Realistic Shadow Generator - Python Implementation
Author: Jamal Dolah
Date: 2026-01-11

Requirements:
- pip install pillow numpy scipy rembg opencv-python
"""

import numpy as np
from PIL import Image, ImageFilter, ImageDraw
import cv2
from scipy.ndimage import distance_transform_edt, gaussian_filter
import argparse
import os

class ShadowGenerator:
    def __init__(self, foreground_path, background_path, depth_map_path=None):
        """Initialize shadow generator with image paths"""
        self.foreground = Image.open(foreground_path).convert('RGBA')
        self.background = Image.open(background_path).convert('RGB')
        self.depth_map = None
        
        if depth_map_path and os.path.exists(depth_map_path):
            self.depth_map = Image.open(depth_map_path).convert('L')
            print("✓ Depth map loaded - bonus mode enabled")
        
        # Resize foreground to fit background if needed
        if self.foreground.size[0] > self.background.size[0] or \
           self.foreground.size[1] > self.background.size[1]:
            self.foreground.thumbnail(
                (self.background.size[0] // 2, self.background.size[1] // 2),
                Image.Resampling.LANCZOS
            )
    
    def remove_background(self):
        """Remove background from foreground image using rembg"""
        try:
            from rembg import remove
            img_array = np.array(self.foreground)
            output = remove(img_array) 
            self.foreground = Image.fromarray(output)
            print("✓ Background removed from foreground")
        except ImportError:
            print("⚠ rembg not installed, assuming foreground has transparency")
    
    def extract_mask(self):
        """Extract alpha mask from foreground"""
        if self.foreground.mode != 'RGBA':
            # Create mask from non-white pixels
            arr = np.array(self.foreground.convert('RGB'))
            mask = np.any(arr < 250, axis=2).astype(np.uint8) * 255
        else:
            mask = np.array(self.foreground.split()[3])
        
        return Image.fromarray(mask)
    
    def generate_shadow(self, light_angle=45, light_elevation=60, 
                       contact_intensity=0.9, shadow_length=200):
        """
        Generate realistic shadow with contact and soft falloff
        
        Args:
            light_angle: 0-360 degrees (0=right, 90=down, 180=left, 270=up)
            light_elevation: 0-90 degrees (0=horizontal, 90=overhead)
            contact_intensity: Darkness at contact point (0-1)
            shadow_length: Maximum shadow length in pixels
        """
        # Get subject mask
        mask = self.extract_mask()
        mask_array = np.array(mask).astype(float) / 255.0
        
        # Calculate shadow offset based on light direction
        angle_rad = np.radians(light_angle)
        elevation_rad = np.radians(light_elevation)
        
        # Shadow gets longer when light is lower
        length_factor = shadow_length * np.cos(elevation_rad)
        offset_x = int(length_factor * np.cos(angle_rad))
        offset_y = int(length_factor * np.sin(angle_rad))
        
        # Create shadow base by shifting mask
        shadow_base = np.zeros_like(mask_array)
        h, w = mask_array.shape
        
        # Apply offset to create shadow
        for y in range(h):
            for x in range(w):
                new_x = x + offset_x
                new_y = y + offset_y
                if 0 <= new_x < w and 0 <= new_y < h:
                    shadow_base[new_y, new_x] = max(
                        shadow_base[new_y, new_x], 
                        mask_array[y, x]
                    )
        
        # Generate distance-based falloff
        # Distance from subject
        distance_map = distance_transform_edt(1 - mask_array)
        
        # Contact shadow: very dark and sharp near subject
        contact_shadow = np.exp(-distance_map / 20) * contact_intensity
        
        # Soft shadow: blur increases with distance
        soft_shadow = shadow_base.copy()
        
        # Apply variable blur based on distance
        blur_kernel_size = 5
        soft_shadow = gaussian_filter(soft_shadow, sigma=blur_kernel_size)
        
        # Distance-based opacity falloff
        max_distance = 150
        falloff = np.clip(1 - (distance_map / max_distance), 0, 1)
        soft_shadow *= falloff
        
        # Combine contact and soft shadows
        final_shadow = np.maximum(contact_shadow, soft_shadow * 0.6)
        
        # Apply depth map warping if available (BONUS)
        if self.depth_map is not None:
            final_shadow = self._apply_depth_warping(final_shadow, offset_x, offset_y)
        
        # Ensure shadow doesn't appear over subject
        final_shadow = final_shadow * (1 - mask_array)
        
        return final_shadow, mask_array
    
    def _apply_depth_warping(self, shadow, offset_x, offset_y):
        """Apply depth-based shadow warping (BONUS feature)"""
        if self.depth_map is None:
            return shadow
        
        # Resize depth map to match shadow
        depth_resized = self.depth_map.resize(
            (shadow.shape[1], shadow.shape[0]),
            Image.Resampling.LANCZOS
        )
        depth_array = np.array(depth_resized).astype(float) / 255.0
        
        # Warp shadow based on depth (simplified displacement)
        h, w = shadow.shape
        warped = np.zeros_like(shadow)
        
        for y in range(h):
            for x in range(w):
                # Displacement proportional to depth
                depth_factor = depth_array[y, x]
                disp_x = int(offset_x * depth_factor * 0.3)
                disp_y = int(offset_y * depth_factor * 0.3)
                
                src_x = x - disp_x
                src_y = y - disp_y
                
                if 0 <= src_x < w and 0 <= src_y < h:
                    warped[y, x] = shadow[src_y, src_x]
        
        return warped
    
    def composite(self, light_angle=45, light_elevation=60, fg_position=None):
        """
        Create final composite with shadow
        
        Args:
            light_angle: Light direction in degrees
            light_elevation: Light elevation in degrees
            fg_position: (x, y) position for foreground, or None for center
        """
        # Generate shadow
        shadow_array, mask_array = self.generate_shadow(light_angle, light_elevation)
        
        # Create composite
        composite = self.background.copy()
        
        # Position foreground
        if fg_position is None:
            # Center the foreground
            fg_x = (composite.width - self.foreground.width) // 2
            fg_y = (composite.height - self.foreground.height) // 2
        else:
            fg_x, fg_y = fg_position
        
        # Resize shadow to match foreground size
        shadow_img = Image.fromarray((shadow_array * 255).astype(np.uint8))
        
        # Create full-size shadow canvas
        full_shadow = Image.new('L', composite.size, 0)
        full_shadow.paste(shadow_img, (fg_x, fg_y))
        
        # Apply shadow to background
        composite_array = np.array(composite).astype(float)
        shadow_full = np.array(full_shadow).astype(float) / 255.0
        
        # Darken background where shadow is
        for c in range(3):
            composite_array[:, :, c] *= (1 - shadow_full * 0.7)
        
        composite = Image.fromarray(composite_array.astype(np.uint8))
        
        # Paste foreground on top
        composite.paste(self.foreground, (fg_x, fg_y), self.foreground)
        
        # Generate debug images
        mask_debug = Image.fromarray((mask_array * 255).astype(np.uint8))
        shadow_only = Image.fromarray((shadow_array * 255).astype(np.uint8))
        
        return composite, shadow_only, mask_debug


def main():
    parser = argparse.ArgumentParser(description='Realistic Shadow Generator')
    parser.add_argument('--foreground', required=True, help='Foreground image path')
    parser.add_argument('--background', required=True, help='Background image path')
    parser.add_argument('--depth', help='Depth map path (optional, for bonus mode)')
    parser.add_argument('--angle', type=float, default=45, help='Light angle (0-360)')
    parser.add_argument('--elevation', type=float, default=60, help='Light elevation (0-90)')
    parser.add_argument('--output', default='output', help='Output directory')
    parser.add_argument('--remove-bg', action='store_true', help='Remove foreground background')
    
    args = parser.parse_args()
    
    # Create output directory
    os.makedirs(args.output, exist_ok=True)
    
    # Initialize generator
    print("Initializing Shadow Generator...")
    generator = ShadowGenerator(args.foreground, args.background, args.depth)
    
    # Remove background if requested
    if args.remove_bg:
        generator.remove_background()
    
    # Generate composite
    print(f"Generating shadow (angle={args.angle}°, elevation={args.elevation}°)...")
    composite, shadow_only, mask_debug = generator.composite(
        light_angle=args.angle,
        light_elevation=args.elevation
    )
    
    # Save outputs
    composite.save(os.path.join(args.output, 'composite.png'))
    shadow_only.save(os.path.join(args.output, 'shadow_only.png'))
    mask_debug.save(os.path.join(args.output, 'mask_debug.png'))
    
    print(f"✓ Done! Files saved to {args.output}/")
    print("  - composite.png")
    print("  - shadow_only.png")
    print("  - mask_debug.png")


if __name__ == '__main__':
    main()