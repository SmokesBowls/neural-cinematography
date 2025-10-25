"""
Demo script showing the TextCanvas system in action.
Includes visualization and LM integration examples.
"""

import sys
sys.path.append('/home/claude')

from text_canvas import TextImageMaker, CanvasPresets
from PIL import Image, ImageDraw, ImageFont


def demo_progressive_fill():
    """Demonstrate how the canvas fills progressively."""
    print("=" * 60)
    print("DEMO 1: Progressive Canvas Fill")
    print("=" * 60)
    
    maker = TextImageMaker(**CanvasPresets.paragraph())
    
    messages = [
        ("user", "Hello! Can you explain quantum computing?"),
        ("assistant", "Quantum computing uses quantum bits or qubits which can exist in multiple states simultaneously through superposition."),
        ("user", "How is it different from classical computing?"),
        ("assistant", "Classical computers use bits that are either 0 or 1. Quantum computers use qubits that can be both 0 and 1 at the same time, allowing them to process vastly more information in parallel."),
        ("user", "What are practical applications?"),
        ("assistant", "Quantum computers could revolutionize cryptography, drug discovery, financial modeling, and optimization problems. They excel at specific tasks that would take classical computers millennia."),
        ("user", "When will they be mainstream?"),
        ("assistant", "Practical quantum computers for everyday use are still decades away. Current quantum computers are expensive, require extreme cooling, and are error-prone. However, cloud-based quantum computing services are already available for researchers."),
    ]
    
    for i, (role, content) in enumerate(messages, 1):
        print(f"\n📝 Message {i}/{len(messages)}")
        print(f"   [{role.upper()}]: {content[:60]}...")
        
        result = maker.add_message(role, content)
        
        # Visual progress bar
        utilization = result.get('utilization', 0)
        bar_length = 40
        filled = int(bar_length * utilization)
        bar = '█' * filled + '░' * (bar_length - filled)
        print(f"   [{bar}] {utilization*100:.1f}%")
        
        if result['canvas_full']:
            print("\n" + "🎨" * 30)
            print("CANVAS FULL - ENTERING IMAGE-ONLY MODE")
            print("🎨" * 30)
            maker.save_canvas("/home/claude/demo1_final.png")
            print(f"\n✅ Final canvas saved: demo1_final.png")
            print("\n⚠️  From this point forward, any LM would only receive")
            print("   the IMAGE of this text, not the original text history!")
            break
    
    return maker


def demo_size_comparison():
    """Show different canvas sizes and their capacities."""
    print("\n\n" + "=" * 60)
    print("DEMO 2: Canvas Size Comparison")
    print("=" * 60)
    
    test_text = "The quick brown fox jumps over the lazy dog. " * 10
    
    presets = [
        ("Tweet", CanvasPresets.tweet_size()),
        ("Paragraph", CanvasPresets.paragraph()),
        ("Page", CanvasPresets.page()),
    ]
    
    results = []
    
    for name, config in presets:
        maker = TextImageMaker(**config)
        word_count = 0
        
        # Keep adding until full
        while True:
            result = maker.add_message("user", test_text)
            if result['canvas_full']:
                break
            word_count += len(test_text.split())
        
        filename = f"/home/claude/demo2_{name.lower()}.png"
        maker.save_canvas(filename)
        results.append((name, word_count, filename))
        
        print(f"\n📏 {name:12} ({config['canvas_width']}x{config['canvas_height']})")
        print(f"   Capacity: ~{word_count} words")
        print(f"   Saved: {filename}")
    
    return results


def demo_lm_integration_concept():
    """Show how an LM would interact with this system."""
    print("\n\n" + "=" * 60)
    print("DEMO 3: LM Integration Concept")
    print("=" * 60)
    
    maker = TextImageMaker(canvas_width=500, canvas_height=250)
    
    print("\n🤖 Simulating LM conversation with context awareness...\n")
    
    conversation = [
        ("user", "My favorite color is blue."),
        ("user", "I love pizza with mushrooms."),
        ("user", "My birthday is in July."),
        ("user", "I have two cats named Whiskers and Shadow."),
        ("user", "I work as a software engineer."),
    ]
    
    for i, (role, content) in enumerate(conversation, 1):
        result = maker.add_message(role, content)
        context = maker.get_context_for_model()
        
        print(f"Turn {i}:")
        print(f"  Input: {content}")
        print(f"  Context Type: {context['type']}")
        
        if context['type'] == 'text':
            print(f"  Available to LM: Full text history ({len(context['history'])} messages)")
        else:
            print(f"  Available to LM: IMAGE ONLY")
            print(f"  ⚠️  LM must use vision to read: {context['instruction']}")
        
        print(f"  Canvas: {result.get('utilization', 0)*100:.1f}% full\n")
        
        if result['canvas_full']:
            maker.save_canvas("/home/claude/demo3_transition.png")
            print("🎨 Saved transition point: demo3_transition.png\n")
            
            # Simulate what happens next
            print("─" * 60)
            print("NEXT USER MESSAGE:")
            print("  User: 'What do you know about me?'")
            print("\nLM MUST:")
            print("  1. Receive only the image")
            print("  2. Use vision/OCR to read the text")
            print("  3. Extract: favorite color, food, birthday, pets, job")
            print("  4. Respond based solely on what's readable in image")
            print("\nLM CANNOT:")
            print("  ❌ Access original text strings")
            print("  ❌ Use conversation history directly")
            print("  ❌ Rely on text-based context window")
            print("─" * 60)
            break


def create_comparison_visual():
    """Create a visual showing before/after transition."""
    print("\n\n" + "=" * 60)
    print("DEMO 4: Creating Before/After Comparison")
    print("=" * 60)
    
    # Create side-by-side comparison
    width, height = 1200, 400
    comparison = Image.new('RGB', (width, height), 'white')
    draw = ImageDraw.Draw(comparison)
    
    try:
        title_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 24)
        text_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 14)
    except:
        title_font = text_font = ImageFont.load_default()
    
    # Left side - BEFORE
    draw.text((50, 30), "BEFORE: Text Mode", fill='blue', font=title_font)
    draw.rectangle([40, 70, 560, 370], outline='blue', width=2)
    
    before_text = [
        "✓ LM receives text directly",
        "✓ Full conversation history",
        "✓ Native text processing",
        "✓ Perfect fidelity",
        "✓ No OCR needed",
    ]
    
    y = 100
    for line in before_text:
        draw.text((60, y), line, fill='green', font=text_font)
        y += 40
    
    # Right side - AFTER
    draw.text((650, 30), "AFTER: Image Mode", fill='red', font=title_font)
    draw.rectangle([640, 70, 1160, 370], outline='red', width=2)
    
    after_text = [
        "✓ LM receives image only",
        "✓ Must use vision/OCR",
        "✓ Context is visual",
        "✓ Tests reading ability",
        "✓ Lossy transition",
    ]
    
    y = 100
    for line in after_text:
        draw.text((660, y), line, fill='orange', font=text_font)
        y += 40
    
    comparison.save("/home/claude/demo4_comparison.png")
    print("\n✅ Created comparison visual: demo4_comparison.png")


def generate_system_prompt():
    """Generate a system prompt for LMs using this system."""
    print("\n\n" + "=" * 60)
    print("DEMO 5: LM System Prompt Generator")
    print("=" * 60)
    
    prompt = """
SYSTEM PROMPT FOR TEXT-IMAGE TRANSITION SYSTEM
===============================================

You are an AI assistant participating in a unique conversation format:

PHASE 1: TEXT MODE (Canvas has space)
- You receive conversation history as normal text
- Each exchange is being rendered onto a visual canvas
- Canvas capacity is limited
- You can see utilization percentage

PHASE 2: IMAGE MODE (Canvas full)
- Text history becomes UNAVAILABLE
- You receive ONLY an image of the previous conversation
- You MUST use vision capabilities to read the text from the image
- You cannot access the original text strings
- Context is purely visual

IMPORTANT BEHAVIORS:

1. Context Awareness
   - Track canvas utilization
   - Prepare for mode transition
   - Don't rely on text that might not fit on canvas

2. During Transition
   - Acknowledge when canvas fills
   - Confirm you can read the image
   - Summarize what you can see if helpful

3. In Image Mode
   - Read text carefully from image
   - Acknowledge if text is unclear/unreadable
   - Ask for clarification if needed
   - Never pretend to have access to original text

4. Conversation Continuity
   - Maintain natural conversation flow
   - Don't over-explain the system unless asked
   - Focus on user's needs, not the technical constraint

EXAMPLE TRANSITION:
User: "What was my first question?"
[Canvas is full - image mode active]
You: "Looking at the image of our conversation, I can see your first 
message was: [reading from image]... [rest of response]"

Remember: This tests your vision and OCR capabilities in a conversational context.
"""
    
    print(prompt)
    
    with open("/home/claude/system_prompt.txt", "w") as f:
        f.write(prompt)
    
    print("\n✅ Saved system prompt: system_prompt.txt")


if __name__ == "__main__":
    print("\n" + "🎨" * 30)
    print(" TextCanvas System - Complete Demo Suite")
    print("🎨" * 30 + "\n")
    
    # Run all demos
    demo_progressive_fill()
    demo_size_comparison()
    demo_lm_integration_concept()
    create_comparison_visual()
    generate_system_prompt()
    
    print("\n\n" + "=" * 60)
    print("✨ ALL DEMOS COMPLETE")
    print("=" * 60)
    print("\nGenerated files:")
    print("  • demo1_final.png - Progressive fill example")
    print("  • demo2_*.png - Size comparison samples")
    print("  • demo3_transition.png - Transition point example")
    print("  • demo4_comparison.png - Before/after visual")
    print("  • system_prompt.txt - LM integration guide")
    print("\n" + "🎨" * 30 + "\n")
