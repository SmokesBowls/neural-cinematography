"""
Complete transition example - shows the exact moment when canvas fills
and forces image-only mode.
"""

import sys
sys.path.append('/home/claude')

from text_canvas import TextImageMaker

def show_full_transition():
    """Demonstrate a complete fill and transition to image-only mode."""
    
    print("=" * 70)
    print("FULL TRANSITION DEMONSTRATION")
    print("=" * 70)
    print("\nGoal: Fill canvas completely and show image-only mode activation\n")
    
    # Create smaller canvas to ensure we fill it
    maker = TextImageMaker(canvas_width=600, canvas_height=300)
    
    # Long conversation
    messages = [
        ("user", "Tell me about the solar system."),
        ("assistant", "The solar system consists of the Sun and everything that orbits it, including eight planets, dwarf planets, asteroids, and comets."),
        ("user", "What's the largest planet?"),
        ("assistant", "Jupiter is the largest planet in our solar system. It's a gas giant with a mass more than twice that of all other planets combined."),
        ("user", "Tell me about Mars."),
        ("assistant", "Mars is the fourth planet from the Sun, known as the Red Planet due to iron oxide on its surface. It has two small moons, Phobos and Deimos."),
        ("user", "Does Mars have water?"),
        ("assistant", "Yes! Mars has water ice at its polar caps and underground. Scientists have found evidence of ancient water flows and possible subsurface liquid water today."),
        ("user", "What about Venus?"),
        ("assistant", "Venus is the second planet and the hottest in our solar system despite not being closest to the Sun. Its thick atmosphere creates a runaway greenhouse effect."),
        ("user", "Is Venus similar to Earth?"),
        ("assistant", "Venus is similar in size and mass to Earth, which is why it's called Earth's twin. However, its surface conditions are extremely hostile with temperatures around 462°C."),
        ("user", "Tell me about Saturn's rings."),
        ("assistant", "Saturn's rings are made of billions of chunks of ice and rock, ranging from grain-sized to house-sized. They're remarkably thin, only about 10 meters thick in some places."),
        ("user", "Why does Saturn have rings?"),
        ("assistant", "Saturn's rings likely formed from the debris of comets, asteroids, or shattered moons that broke apart. The planet's gravity keeps the particles in orbit."),
    ]
    
    conversation_log = []
    
    for i, (role, content) in enumerate(messages, 1):
        result = maker.add_message(role, content)
        
        # Build progress bar
        utilization = result.get('utilization', 0)
        bar_length = 50
        filled = int(bar_length * utilization)
        bar = '█' * filled + '░' * (bar_length - filled)
        
        print(f"\nMessage {i:2d}: [{role[:4].upper()}] {content[:45]}...")
        print(f"Canvas: [{bar}] {utilization*100:.1f}%")
        
        conversation_log.append({
            'message_num': i,
            'role': role,
            'content': content,
            'utilization': utilization,
            'canvas_full': result['canvas_full']
        })
        
        if result['canvas_full']:
            print("\n" + "!" * 70)
            print("🎨 CANVAS FULL - TRANSITION TO IMAGE-ONLY MODE ACTIVATED! 🎨")
            print("!" * 70)
            
            # Save the canvas at transition point
            filename = "./full_transition.png"
            maker.save_canvas(filename)
            print(f"\n✅ Transition canvas saved: {filename}")
            
            # Show what happens next
            print("\n" + "─" * 70)
            print("SYSTEM STATE AFTER TRANSITION:")
            print("─" * 70)
            print(f"Messages on canvas: {i}")
            print(f"Last message that fit: Message {i}")
            print(f"Canvas utilization: {utilization*100:.1f}%")
            print("\nContext available to LM:")
            print("  ❌ Text history: NOT AVAILABLE")
            print("  ✓  Image: AVAILABLE (must use vision/OCR)")
            
            # Simulate next interaction
            print("\n" + "─" * 70)
            print("SIMULATING NEXT USER MESSAGE:")
            print("─" * 70)
            print("User: 'Summarize our conversation so far.'")
            print("\nLM Must:")
            print("  1. Receive the image (not text)")
            print("  2. Use vision to read: [USER] and [ASSISTANT] messages")
            print("  3. Parse all visible conversation from the image")
            print("  4. Generate summary based ONLY on readable image content")
            print("\nLM Cannot:")
            print("  ❌ Access original text strings")
            print("  ❌ Reference conversation_history array")
            print("  ❌ Use any text-based context window")
            print("\n" + "─" * 70)
            
            break
    
    # Create a visual showing the transition moment
    from PIL import Image, ImageDraw, ImageFont
    
    # Create annotation overlay
    img = maker.canvas.canvas.copy()
    draw = ImageDraw.Draw(img)
    
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 20)
    except:
        font = ImageFont.load_default()
    
    # Add red border to indicate "full" state
    width, height = img.size
    draw.rectangle([0, 0, width-1, height-1], outline='red', width=5)
    
    # Add label
    draw.rectangle([5, 5, 300, 40], fill='red')
    draw.text((10, 10), "CANVAS FULL - IMAGE MODE", fill='white', font=font)
    
    img.save("./annotated_transition.png")
    print("\n✅ Annotated transition image: annotated_transition.png")
    
    # Show statistics
    print("\n" + "=" * 70)
    print("STATISTICS")
    print("=" * 70)
    print(f"Total messages processed: {len(conversation_log)}")
    print(f"Messages that fit on canvas: {i}")
    print(f"Final canvas utilization: {utilization*100:.1f}%")
    print(f"Transition occurred at message: {i}")
    
    total_words = sum(len(msg['content'].split()) for msg in conversation_log if not msg['canvas_full'])
    print(f"Total words rendered: ~{total_words}")
    
    return maker, conversation_log


if __name__ == "__main__":
    maker, log = show_full_transition()
    
    print("\n" + "🎨" * 35)
    print("DEMONSTRATION COMPLETE!")
    print("🎨" * 35 + "\n")
