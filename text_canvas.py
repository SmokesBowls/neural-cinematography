"""
TextCanvas: A system that progressively fills a canvas with text until full,
then forces image-only context for language models.
"""

from PIL import Image, ImageDraw, ImageFont
from typing import Dict, List, Tuple, Optional
import io
import base64


class TextCanvas:
    """Manages the visual text canvas that progressively fills up."""
    
    def __init__(
        self, 
        width: int = 800, 
        height: int = 600,
        bg_color: str = 'white',
        text_color: str = 'black',
        font_size: int = 16,
        margin: int = 20
    ):
        self.width = width
        self.height = height
        self.canvas = Image.new('RGB', (width, height), bg_color)
        self.draw = ImageDraw.Draw(self.canvas)
        self.margin = margin
        self.text_color = text_color
        
        # Try to load a better font, fall back to default
        try:
            self.font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", font_size)
        except:
            self.font = ImageFont.load_default()
        
        # Get font metrics
        bbox = self.draw.textbbox((0, 0), "Ay", font=self.font)
        self.line_height = bbox[3] - bbox[1] + 4  # Add spacing
        
        # Positioning
        self.current_x = margin
        self.current_y = margin
        self.max_x = width - margin
        self.max_y = height - margin
        
    def get_text_width(self, text: str) -> int:
        """Calculate pixel width of text."""
        bbox = self.draw.textbbox((0, 0), text, font=self.font)
        return bbox[2] - bbox[0]
    
    def add_word(self, word: str) -> bool:
        """
        Add a single word to the canvas.
        Returns True if successful, False if canvas is full.
        """
        word_width = self.get_text_width(word + " ")
        
        # Check if word fits on current line
        if self.current_x + word_width > self.max_x:
            # Move to next line
            self.current_x = self.margin
            self.current_y += self.line_height
            
            # Check if we've run out of vertical space
            if self.current_y + self.line_height > self.max_y:
                return False
        
        # Draw the word
        self.draw.text((self.current_x, self.current_y), word + " ", 
                      fill=self.text_color, font=self.font)
        self.current_x += word_width
        
        return True
    
    def add_text(self, text: str) -> Dict[str, any]:
        """
        Add text to canvas, word by word.
        Returns status dict with success/failure info.
        """
        words = text.split()
        words_added = []
        
        for word in words:
            if self.add_word(word):
                words_added.append(word)
            else:
                return {
                    'success': False,
                    'words_added': len(words_added),
                    'words_failed': len(words) - len(words_added),
                    'message': 'Canvas full',
                    'partial_text': ' '.join(words_added)
                }
        
        return {
            'success': True,
            'words_added': len(words_added),
            'message': 'Text added successfully'
        }
    
    def get_utilization(self) -> float:
        """Calculate approximate canvas utilization (0.0 to 1.0)."""
        total_lines = (self.max_y - self.margin) // self.line_height
        current_line = (self.current_y - self.margin) // self.line_height
        line_progress = (self.current_x - self.margin) / (self.max_x - self.margin)
        
        return min(1.0, (current_line + line_progress) / total_lines)
    
    def to_base64(self) -> str:
        """Convert canvas to base64 string."""
        buffered = io.BytesIO()
        self.canvas.save(buffered, format="PNG")
        return base64.b64encode(buffered.getvalue()).decode()
    
    def save(self, filepath: str):
        """Save canvas to file."""
        self.canvas.save(filepath)


class TextImageMaker:
    """
    Main orchestrator for the text-to-image transition system.
    Manages state and determines when to switch from text to image mode.
    """
    
    def __init__(
        self, 
        canvas_width: int = 800,
        canvas_height: int = 600,
        transition_threshold: float = 0.95
    ):
        self.canvas = TextCanvas(width=canvas_width, height=canvas_height)
        self.is_canvas_full = False
        self.conversation_history = []
        self.transition_threshold = transition_threshold
        
    def add_message(self, role: str, content: str) -> Dict:
        """
        Add a message to the conversation and canvas.
        
        Args:
            role: 'user' or 'assistant'
            content: The message content
            
        Returns:
            Dict with status and appropriate context for next interaction
        """
        # Format message for canvas
        formatted = f"[{role.upper()}]: {content}"
        
        # Store in history
        self.conversation_history.append({
            'role': role,
            'content': content,
            'formatted': formatted
        })
        
        if self.is_canvas_full:
            # Already in image-only mode
            return {
                'mode': 'image_only',
                'canvas_full': True,
                'context_type': 'image',
                'image': self.canvas.canvas,
                'image_base64': self.canvas.to_base64(),
                'message': 'Canvas is full. Only image context available.'
            }
        
        # Try to add to canvas
        result = self.canvas.add_text(formatted)
        utilization = self.canvas.get_utilization()
        
        if not result['success'] or utilization >= self.transition_threshold:
            self.is_canvas_full = True
            return {
                'mode': 'transition_to_image',
                'canvas_full': True,
                'context_type': 'image',
                'image': self.canvas.canvas,
                'image_base64': self.canvas.to_base64(),
                'utilization': utilization,
                'message': 'Canvas full! Transitioning to image-only mode.',
                'words_on_canvas': result.get('words_added', 0)
            }
        
        return {
            'mode': 'text',
            'canvas_full': False,
            'context_type': 'text',
            'utilization': utilization,
            'message': f'Text added. Canvas {utilization*100:.1f}% full.',
            'remaining_space': f'{(1-utilization)*100:.1f}%'
        }
    
    def get_context_for_model(self) -> Dict:
        """
        Generate appropriate context for the language model.
        Before canvas full: return text history
        After canvas full: return only image
        """
        if self.is_canvas_full:
            return {
                'type': 'image_only',
                'image': self.canvas.canvas,
                'instruction': (
                    "The conversation history is now only available as an image. "
                    "You must read the text from the image to understand context. "
                    "Previous text-based history is not accessible."
                )
            }
        else:
            return {
                'type': 'text',
                'history': self.conversation_history,
                'canvas_utilization': self.canvas.get_utilization(),
                'preview_image': self.canvas.canvas
            }
    
    def save_canvas(self, filepath: str):
        """Save the current canvas state."""
        self.canvas.save(filepath)


class CanvasPresets:
    """Predefined canvas configurations for different use cases."""
    
    @staticmethod
    def tweet_size():
        """Small canvas for tweet-length conversations."""
        return {'canvas_width': 600, 'canvas_height': 200}
    
    @staticmethod
    def paragraph():
        """Medium canvas for paragraph-length text."""
        return {'canvas_width': 700, 'canvas_height': 400}
    
    @staticmethod
    def page():
        """Large canvas for page-length content."""
        return {'canvas_width': 800, 'canvas_height': 1000}
    
    @staticmethod
    def widescreen():
        """Widescreen format."""
        return {'canvas_width': 1200, 'canvas_height': 600}


if __name__ == "__main__":
    # Demo usage
    print("TextCanvas Demo - Progressive Fill Visualization\n")
    
    # Create a text-image maker
    maker = TextImageMaker(canvas_width=600, canvas_height=300)
    
    # Simulate a conversation
    conversations = [
        ("user", "What is the capital of France?"),
        ("assistant", "The capital of France is Paris, a beautiful city known for art, culture, and history."),
        ("user", "Tell me more about Paris."),
        ("assistant", "Paris is home to iconic landmarks like the Eiffel Tower, the Louvre Museum, and Notre-Dame Cathedral. It's often called the City of Light."),
        ("user", "What's the population?"),
        ("assistant", "The city of Paris has a population of about 2.2 million people, while the metropolitan area has over 12 million residents."),
    ]
    
    for i, (role, content) in enumerate(conversations, 1):
        print(f"\nMessage {i}: [{role}] {content[:50]}...")
        result = maker.add_message(role, content)
        print(f"Status: {result['mode']}")
        print(f"Canvas: {result.get('utilization', 0)*100:.1f}% full")
        
        if result['canvas_full']:
            print("\n🎨 CANVAS FULL! Switching to image-only mode.")
            print("From now on, the model would only see the image, not the text history.")
            break
    
    # Save the final canvas
    output_path = "/home/claude/demo_canvas.png"
    maker.save_canvas(output_path)
    print(f"\n✅ Canvas saved to: {output_path}")
