from PIL import Image, ImageDraw, ImageFont
import os

def generate_images(
    base_image_path,
    output_dir,
    text,
    font_path,
    font_size,
    color,
    x,
    y,
    count
):
    base_img = Image.open(base_image_path).convert("RGB")
    os.makedirs(output_dir, exist_ok=True)

    for i in range(1, count + 1):
        img = base_img.copy()
        draw = ImageDraw.Draw(img)
        font = ImageFont.truetype(font_path, font_size)

        draw.text((x, y), text, fill=color, font=font)

        filename = f"img_{i:03}.jpg"
        img.save(os.path.join(output_dir, filename), quality=95)
