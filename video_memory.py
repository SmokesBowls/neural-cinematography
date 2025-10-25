"""
VideoMemory - Store AI conversations as MP4 files with semantic search
Combines TextCanvas rendering + H.265 compression + frame-based retrieval
"""
import json
import subprocess
from pathlib import Path
from datetime import datetime
from PIL import Image, ImageDraw, ImageFont
import hashlib

class VideoMemory:
    """Convert conversation threads into searchable MP4 files"""
    
    def __init__(self, conversation_id, output_dir="./conversations"):
        self.conversation_id = conversation_id
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        
        self.video_path = self.output_dir / f"{conversation_id}.mp4"
        self.index_path = self.output_dir / f"{conversation_id}_index.json"
        self.frames_dir = self.output_dir / f"{conversation_id}_frames"
        self.frames_dir.mkdir(exist_ok=True)
        
        self.messages = []
        self.frame_index = []
        
        # Canvas settings
        self.width = 800
        self.height = 600
        self.font_size = 16
        self.margin = 20
        
        self._load_index()
    
    def add_message(self, role, content):
        """Add a message and render it to a frame"""
        timestamp = datetime.now().isoformat()
        message_id = len(self.messages)
        
        # Create message entry
        message = {
            "id": message_id,
            "role": role,
            "content": content,
            "timestamp": timestamp,
            "frame": message_id
        }
        self.messages.append(message)
        
        # Render frame
        frame_path = self._render_frame(message)
        
        # Update index
        self.frame_index.append({
            "frame": message_id,
            "role": role,
            "preview": content[:100],
            "timestamp": timestamp,
            "frame_path": str(frame_path)
        })
        
        return message_id
    
    def _render_frame(self, message):
        """Render a single message to an image frame"""
        img = Image.new('RGB', (self.width, self.height), 'white')
        draw = ImageDraw.Draw(img)
        
        try:
            font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", self.font_size)
        except:
            font = ImageFont.load_default()
        
        # Header
        role_text = f"[{message['role'].upper()}]"
        draw.text((self.margin, self.margin), role_text, fill='blue', font=font)
        
        # Message content (word-wrapped)
        y = self.margin + 30
        words = message['content'].split()
        line = ""
        
        for word in words:
            test_line = line + word + " "
            bbox = draw.textbbox((0, 0), test_line, font=font)
            if bbox[2] < self.width - 2*self.margin:
                line = test_line
            else:
                draw.text((self.margin, y), line, fill='black', font=font)
                y += self.font_size + 5
                line = word + " "
                if y > self.height - self.margin - 50:
                    break
        
        if line:
            draw.text((self.margin, y), line, fill='black', font=font)
        
        # Footer with metadata
        footer = f"Frame: {message['id']} | Time: {message['timestamp'][:19]}"
        draw.text((self.margin, self.height - self.margin - 20), footer, fill='gray', font=font)
        
        # Save frame
        frame_path = self.frames_dir / f"frame_{message['id']:04d}.png"
        img.save(frame_path)
        return frame_path
    
    def encode_video(self, fps=1, codec='libx265', crf=28):
        """Encode all frames into MP4 with H.265 compression"""
        if not self.messages:
            print("No messages to encode")
            return False
        
        # FFmpeg command for H.265 encoding
        cmd = [
            'ffmpeg', '-y',
            '-framerate', str(fps),
            '-i', str(self.frames_dir / 'frame_%04d.png'),
            '-c:v', codec,
            '-crf', str(crf),
            '-pix_fmt', 'yuv420p',
            '-preset', 'slow',
            str(self.video_path)
        ]
        
        try:
            result = subprocess.run(cmd, capture_output=True, text=True)
            if result.returncode == 0:
                print(f"✅ Video encoded: {self.video_path}")
                print(f"   Frames: {len(self.messages)}")
                print(f"   Size: {self.video_path.stat().st_size / 1024:.1f} KB")
                self._save_index()
                return True
            else:
                print(f"❌ FFmpeg error: {result.stderr}")
                return False
        except FileNotFoundError:
            print("❌ FFmpeg not found. Install with: sudo apt install ffmpeg")
            return False
    
    def search(self, query):
        """Simple keyword search through conversation"""
        results = []
        query_lower = query.lower()
        
        for idx, entry in enumerate(self.frame_index):
            if query_lower in entry['preview'].lower():
                results.append({
                    "frame": entry['frame'],
                    "role": entry['role'],
                    "preview": entry['preview'],
                    "timestamp": entry['timestamp']
                })
        
        return results
    
    def get_frame_image(self, frame_number):
        """Extract a specific frame as PIL Image"""
        frame_path = self.frames_dir / f"frame_{frame_number:04d}.png"
        if frame_path.exists():
            return Image.open(frame_path)
        return None
    
    def _save_index(self):
        """Save the frame index to JSON"""
        data = {
            "conversation_id": self.conversation_id,
            "created": datetime.now().isoformat(),
            "total_frames": len(self.messages),
            "video_path": str(self.video_path),
            "frames": self.frame_index
        }
        with open(self.index_path, 'w') as f:
            json.dump(data, f, indent=2)
    
    def _load_index(self):
        """Load existing index if available"""
        if self.index_path.exists():
            with open(self.index_path, 'r') as f:
                data = json.load(f)
                self.frame_index = data.get('frames', [])
                self.messages = [{"id": f["frame"]} for f in self.frame_index]

# Demo usage
if __name__ == "__main__":
    # Create a conversation
    conv = VideoMemory("solar_system_chat")
    
    # Add messages
    conv.add_message("USER", "Tell me about the solar system.")
    conv.add_message("ASSISTANT", "The solar system consists of the Sun and everything that orbits it, including eight planets, dwarf planets, moons, asteroids, and comets. It formed about 4.6 billion years ago.")
    conv.add_message("USER", "What's the largest planet?")
    conv.add_message("ASSISTANT", "Jupiter is the largest planet in our solar system. It's a gas giant with a mass more than twice that of all other planets combined!")
    conv.add_message("USER", "Tell me about Mars.")
    conv.add_message("ASSISTANT", "Mars is the fourth planet from the Sun, known as the Red Planet due to iron oxide on its surface. It has two small moons, Phobos and Deimos, and evidence suggests it once had liquid water.")
    
    # Encode to video
    print("\n" + "="*70)
    print("ENCODING CONVERSATION TO MP4")
    print("="*70)
    conv.encode_video(fps=1)
    
    # Search
    print("\n" + "="*70)
    print("SEARCHING CONVERSATION")
    print("="*70)
    results = conv.search("Mars")
    print(f"\nSearch results for 'Mars': {len(results)} matches")
    for r in results:
        print(f"  Frame {r['frame']}: [{r['role']}] {r['preview'][:60]}...")
    
    print("\n" + "="*70)
    print("CONVERSATION SAVED AS MP4!")
    print("="*70)
    print(f"📹 Video: {conv.video_path}")
    print(f"📋 Index: {conv.index_path}")
    print(f"🎬 Frames: {len(conv.messages)}")
