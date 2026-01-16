"""
Image generation engine with text overlay capabilities.
Handles batch image generation with various randomization options.
"""

from PIL import Image, ImageDraw, ImageFont
import os
import random
from datetime import datetime


def get_text_dimensions(text, font):
    """
    Get the bounding box dimensions of text.

    Args:
        text: Text string (supports multi-line)
        font: PIL ImageFont object

    Returns:
        tuple: (width, height) of text bounding box
    """
    img_temp = Image.new('RGB', (1, 1))
    draw_temp = ImageDraw.Draw(img_temp)
    bbox = draw_temp.textbbox((0, 0), text, font=font)
    return bbox[2] - bbox[0], bbox[3] - bbox[1]


def fit_text_to_image(text, font_path, base_font_size, img_width, img_height, padding=20):
    """
    Adjust font size to fit text within image dimensions.

    Args:
        text: Text string to fit
        font_path: Path to font file
        base_font_size: Starting font size
        img_width: Image width in pixels
        img_height: Image height in pixels
        padding: Padding around text in pixels

    Returns:
        tuple: (adjusted_font_size, font_object)
    """
    current_size = base_font_size

    while current_size > 8:
        try:
            font = ImageFont.truetype(font_path, current_size)
            text_width, text_height = get_text_dimensions(text, font)

            # Check if text fits within boundaries
            if text_width + padding < img_width and text_height + padding < img_height:
                return current_size, font

            current_size -= 2
        except Exception:
            current_size -= 2

    # Return minimum size as fallback
    return 8, ImageFont.truetype(font_path, 8)


def generate_images(
    base_image_path,
    output_dir,
    text,
    font_paths,
    min_font_size=20,
    max_font_size=80,
    colors=None,
    count=100,
    output_format="jpg",
    folder_prefix="",
    randomize_position=True,
    randomize_font=True,
    randomize_size=True,
    randomize_color=True,
    progress_callback=None
):
    """
    Generate images with text overlay and various randomization options.

    Args:
        base_image_path: Path to base image file
        output_dir: Output directory for generated images
        text: Text to overlay on images
        font_paths: List of font file paths to randomly select from
        min_font_size: Minimum font size (default: 20)
        max_font_size: Maximum font size (default: 80)
        colors: List of RGB tuples for text. If None and randomize_color=True, generates random colors
        count: Number of images to generate (default: 100)
        output_format: Output format - 'jpg', 'png', 'webp', 'bmp', 'tiff' (default: 'jpg')
        folder_prefix: Prefix for organizing output with date (default: '')
        randomize_position: If True, randomize text position (default: True)
        randomize_font: If True, randomly select fonts (default: True)
        randomize_size: If True, vary font size (default: True)
        randomize_color: If True and colors=None, generate random colors (default: True)
        progress_callback: Callback function(current, total) for progress updates (default: None)

    Raises:
        FileNotFoundError: If base image or fonts not found
        Exception: If image generation fails
    """
    # Load base image
    if not os.path.exists(base_image_path):
        raise FileNotFoundError(f"Base image not found: {base_image_path}")

    base_img = Image.open(base_image_path).convert("RGB")
    img_width, img_height = base_img.size

    # Create output directory with optional date organization
    if folder_prefix:
        date_str = datetime.now().strftime("%Y-%m-%d")
        organized_dir = os.path.join(output_dir, f"{folder_prefix}_{date_str}")
    else:
        organized_dir = output_dir

    os.makedirs(organized_dir, exist_ok=True)

    # Map format to file extension
    ext_map = {
        'jpg': 'jpg',
        'jpeg': 'jpg',
        'png': 'png',
        'webp': 'webp',
        'bmp': 'bmp',
        'tiff': 'tiff'
    }
    extension = ext_map.get(output_format.lower(), 'jpg')

    # Validate fonts list
    if not font_paths:
        raise ValueError("No font paths provided")

    if not isinstance(font_paths, list):
        font_paths = [font_paths]

    # Generate images
    for i in range(1, count + 1):
        try:
            # Create copy of base image
            img = base_img.copy()
            draw = ImageDraw.Draw(img)

            # Select font
            if randomize_font and font_paths:
                current_font_path = random.choice(font_paths)
            else:
                current_font_path = font_paths[0]

            # Validate font file exists
            if not os.path.exists(current_font_path):
                raise FileNotFoundError(f"Font file not found: {current_font_path}")

            # Select font size
            if randomize_size:
                desired_font_size = random.randint(min_font_size, max_font_size)
            else:
                desired_font_size = min_font_size

            # Fit text to image
            current_font_size, font = fit_text_to_image(
                text,
                current_font_path,
                desired_font_size,
                img_width,
                img_height
            )

            # Select color
            if randomize_color and colors is None:
                current_color = (
                    random.randint(0, 255),
                    random.randint(0, 255),
                    random.randint(0, 255)
                )
            elif colors:
                current_color = random.choice(colors)
            else:
                current_color = (0, 0, 0)  # Default black

            # Calculate text dimensions
            bbox = draw.textbbox((0, 0), text, font=font)
            text_width = bbox[2] - bbox[0]
            text_height = bbox[3] - bbox[1]

            # Determine text position
            if randomize_position:
                max_x = max(0, img_width - text_width - 10)
                max_y = max(0, img_height - text_height - 10)

                final_x = random.randint(0, max_x) if max_x > 0 else 0
                final_y = random.randint(0, max_y) if max_y > 0 else 0
            else:
                final_x = 0
                final_y = 0

            # Draw text on image
            draw.text((final_x, final_y), text, fill=current_color, font=font)

            # Save image
            filename = f"img_{i:03d}.{extension}"
            filepath = os.path.join(organized_dir, filename)

            if extension == 'jpg':
                img.save(filepath, quality=95)
            elif extension == 'webp':
                img.save(filepath, quality=95)
            elif extension == 'png':
                img.save(filepath, optimize=False)
            elif extension == 'bmp':
                img.save(filepath)
            elif extension == 'tiff':
                img.save(filepath)
            else:
                img.save(filepath)

            # Call progress callback
            if progress_callback:
                progress_callback(i, count)

        except Exception as e:
            raise Exception(f"Error generating image {i}: {str(e)}")

    return organized_dir
