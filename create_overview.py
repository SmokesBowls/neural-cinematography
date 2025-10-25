"""
Create a visual overview showing all the TextCanvas examples.
"""

from PIL import Image, ImageDraw, ImageFont

def create_overview():
    """Create a contact sheet of all examples."""
    
    # Load all images
    images_info = [
        ("Full Transition\n(100% filled)", "/mnt/user-data/outputs/full_transition.png"),
        ("Annotated\n(with markers)", "/mnt/user-data/outputs/annotated_transition.png"),
        ("Tweet Size\n(600x200)", "/mnt/user-data/outputs/demo2_tweet.png"),
        ("Paragraph Size\n(700x400)", "/mnt/user-data/outputs/demo2_paragraph.png"),
        ("Page Size\n(800x1000)", "/mnt/user-data/outputs/demo2_page.png"),
        ("Before/After\nComparison", "/mnt/user-data/outputs/demo4_comparison.png"),
    ]
    
    # Create overview canvas
    overview_width = 2400
    overview_height = 1600
    overview = Image.new('RGB', (overview_width, overview_height), 'white')
    draw = ImageDraw.Draw(overview)
    
    # Load fonts
    try:
        title_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 32)
        label_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 16)
    except:
        title_font = label_font = ImageFont.load_default()
    
    # Draw title
    title = "TextCanvas System - Visual Overview"
    draw.text((50, 30), title, fill='black', font=title_font)
    draw.text((50, 75), "Progressive text-to-image conversation system with automatic transition to image-only mode", 
              fill='gray', font=label_font)
    
    # Layout grid
    cols = 3
    rows = 2
    
    cell_width = (overview_width - 100) // cols
    cell_height = (overview_height - 150) // rows
    
    margin = 20
    start_y = 130
    
    for idx, (label, filepath) in enumerate(images_info):
        row = idx // cols
        col = idx % cols
        
        x = 50 + col * cell_width
        y = start_y + row * cell_height
        
        try:
            # Load and resize image
            img = Image.open(filepath)
            
            # Calculate scaling
            max_width = cell_width - 2 * margin
            max_height = cell_height - 60 - margin
            
            scale = min(max_width / img.width, max_height / img.height)
            new_width = int(img.width * scale)
            new_height = int(img.height * scale)
            
            img_resized = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
            
            # Center the image in the cell
            img_x = x + (cell_width - new_width) // 2
            img_y = y + 40
            
            # Draw border
            draw.rectangle([img_x-2, img_y-2, img_x+new_width+2, img_y+new_height+2], 
                          outline='lightgray', width=2)
            
            # Paste image
            overview.paste(img_resized, (img_x, img_y))
            
            # Draw label
            lines = label.split('\n')
            label_y = y + 5
            for line in lines:
                bbox = draw.textbbox((0, 0), line, font=label_font)
                text_width = bbox[2] - bbox[0]
                draw.text((x + (cell_width - text_width) // 2, label_y), 
                         line, fill='black', font=label_font)
                label_y += 22
            
        except Exception as e:
            # Draw placeholder if image fails
            draw.rectangle([x + margin, y + 40, 
                          x + cell_width - margin, 
                          y + cell_height - margin], 
                         outline='red', width=2)
            draw.text((x + margin + 10, y + 50), f"Error: {str(e)}", 
                     fill='red', font=label_font)
    
    # Add footer
    footer_y = overview_height - 50
    draw.text((50, footer_y), 
             "Key Feature: Once canvas is full, LM only receives the IMAGE (not text)", 
             fill='blue', font=label_font)
    draw.text((50, footer_y + 25), 
             "This tests vision/OCR capabilities in a conversational context", 
             fill='blue', font=label_font)
    
    overview.save("/mnt/user-data/outputs/00_OVERVIEW.png")
    print("✅ Created visual overview: 00_OVERVIEW.png")


if __name__ == "__main__":
    create_overview()
