# TextCanvas System - Complete Implementation

## Overview

The **TextCanvas System** is a novel approach to LM context management that progressively renders conversation text onto an image canvas. Once the canvas fills up, the system transitions to an "image-only" mode where the language model must use vision/OCR capabilities to read the conversation history from the image.

## 🎯 Core Concept

```
Phase 1: TEXT MODE          Phase 2: IMAGE MODE
┌──────────────────┐        ┌──────────────────┐
│ LM receives:     │   →    │ LM receives:     │
│ ✓ Text history   │        │ ✓ Image only     │
│ ✓ Full context   │        │ ✗ No text        │
│                  │        │ Must use vision! │
└──────────────────┘        └──────────────────┘
```

This creates an interesting constraint that tests:
- Vision and OCR capabilities
- Context maintenance across modalities
- Robustness to lossy context transitions

## 📁 Files Included

### Core Implementation
- **`text_canvas.py`** - Main implementation with three classes:
  - `TextCanvas`: Manages the visual canvas and text rendering
  - `TextImageMaker`: Orchestrates the text-to-image transition
  - `CanvasPresets`: Predefined canvas configurations

### Demonstrations
- **`demo_suite.py`** - Comprehensive demo showing:
  - Progressive fill visualization
  - Size comparison across different canvas dimensions
  - LM integration concepts
  - Before/after comparison visuals
  
- **`full_transition_demo.py`** - Shows exact transition moment when canvas fills

### Generated Examples

#### Transition Examples
- **`full_transition.png`** - Complete conversation that fills entire canvas
- **`annotated_transition.png`** - Same image with visual indicators showing "full" state

#### Size Comparisons
- **`demo2_tweet.png`** - Small canvas (600x200) for tweet-length conversations
- **`demo2_paragraph.png`** - Medium canvas (700x400) for paragraph-length
- **`demo2_page.png`** - Large canvas (800x1000) for page-length content

#### Concept Visuals
- **`demo4_comparison.png`** - Side-by-side comparison of text mode vs image mode

#### Integration Guide
- **`system_prompt.txt`** - Complete system prompt for LM integration

## 🚀 Quick Start

### Basic Usage

```python
from text_canvas import TextImageMaker

# Create a canvas system
maker = TextImageMaker(canvas_width=600, canvas_height=400)

# Add messages
result = maker.add_message("user", "Hello! How are you?")
print(f"Canvas: {result['utilization']*100:.1f}% full")

result = maker.add_message("assistant", "I'm doing great, thanks!")

# Keep adding until full...
if result['canvas_full']:
    # Now in image-only mode!
    context = maker.get_context_for_model()
    # context['type'] == 'image_only'
    # context['image'] contains the canvas
```

### Using Presets

```python
from text_canvas import TextImageMaker, CanvasPresets

# Use predefined sizes
maker = TextImageMaker(**CanvasPresets.tweet_size())
maker = TextImageMaker(**CanvasPresets.paragraph())
maker = TextImageMaker(**CanvasPresets.page())
```

## 🎨 Key Features

### 1. Progressive Fill Tracking
- Real-time utilization monitoring (0.0 to 1.0)
- Automatic line wrapping and overflow detection
- Word-by-word rendering for natural text flow

### 2. Smooth Transition
- Configurable threshold (default: 95%)
- Clear status reporting
- Maintains conversation history metadata

### 3. Multiple Canvas Sizes
- Tweet: 600x200 (~15 words)
- Paragraph: 700x400 (~180 words)
- Page: 800x1000 (~630 words)
- Widescreen: 1200x600 (custom)

### 4. OCR-Friendly Rendering
- Monospace font (DejaVu Sans Mono)
- High contrast (black on white)
- Consistent spacing and line height

## 💡 Use Cases

### 1. Testing Vision Capabilities
Force LMs to use OCR/vision by providing only images of text rather than the text itself.

### 2. Context Window Management
Compress conversation history into a single image, potentially saving tokens.

### 3. Visual Context Experiments
Study how models handle lossy context transitions and multimodal information.

### 4. Educational Tools
Demonstrate the difference between text and vision processing in LMs.

## 🔧 Advanced Configuration

```python
maker = TextImageMaker(
    canvas_width=800,
    canvas_height=600,
    transition_threshold=0.90  # Trigger at 90% full
)

# Access raw canvas for custom manipulation
canvas = maker.canvas
canvas.canvas  # PIL Image object
canvas.draw    # PIL ImageDraw object
```

## 📊 Canvas Statistics

The system provides detailed utilization metrics:

```python
result = maker.add_message("user", "Hello!")

print(result['utilization'])      # 0.05 (5%)
print(result['canvas_full'])      # False
print(result['remaining_space'])  # "95.0%"
```

## 🎓 LM Integration Guide

### System Prompt Structure

See `system_prompt.txt` for the complete prompt. Key points:

1. **Phase Awareness**: LM knows about text mode vs image mode
2. **Context Handling**: Different behavior in each phase
3. **Transition Acknowledgment**: LM explicitly recognizes the switch
4. **Natural Conversation**: Don't over-explain the constraint

### Example Integration

```python
def chat_with_canvas(maker, user_message):
    # Add user message
    result = maker.add_message("user", user_message)
    
    # Get appropriate context for LM
    context = maker.get_context_for_model()
    
    if context['type'] == 'text':
        # Normal text-based conversation
        prompt = f"History: {context['history']}\nUser: {user_message}"
    else:
        # Image-only mode
        prompt = f"{context['instruction']}\n[IMAGE PROVIDED]\nUser: {user_message}"
    
    # Send to LM with image if in image mode
    response = call_lm(prompt, image=context.get('image'))
    
    # Add assistant response
    maker.add_message("assistant", response)
    
    return response
```

## 🧪 Running the Demos

### Full Demo Suite
```bash
python demo_suite.py
```
Generates all example images and statistics.

### Transition Demo Only
```bash
python full_transition_demo.py
```
Shows the exact moment of transition with detailed analysis.

## 📈 Performance Characteristics

- **Canvas Fill Rate**: ~90 words = 100% on 600x300 canvas
- **Rendering Speed**: Instant (< 10ms per message)
- **Image Size**: ~40-200KB depending on canvas size and content
- **Font**: Monospace for consistent character counting

## 🔍 Implementation Details

### Text Wrapping Algorithm
1. Split text into words
2. Calculate pixel width of each word
3. Check if word fits on current line
4. If not, move to next line
5. Check if vertical space available
6. Return success/failure status

### Utilization Calculation
```
utilization = (current_line + line_progress) / total_lines
```

Where:
- `current_line`: Lines fully filled
- `line_progress`: Horizontal progress on current line (0-1)
- `total_lines`: Maximum lines that fit on canvas

## 🎯 Future Enhancements

Potential improvements to explore:

1. **Multi-page Support**: Create multiple canvases for long conversations
2. **Color Coding**: Different colors for user vs assistant
3. **Timestamp Overlay**: Add timestamps to each message
4. **Compression Options**: Smaller fonts, tighter spacing for more capacity
5. **Rich Text**: Support for markdown, code blocks, emphasis
6. **OCR Verification**: Built-in testing to verify readability
7. **Canvas Snapshots**: Save intermediate states at key points
8. **Hybrid Mode**: Partial text + image during transition

## 📝 License & Credits

This is a conceptual framework/demonstration. Feel free to adapt and extend!

## 🤝 Contributing Ideas

This system could be enhanced in many ways:
- Different rendering styles (serif fonts, colored backgrounds)
- Conversation summarization when canvas fills
- Progressive detail reduction (older messages get smaller)
- Interactive canvas (clickable elements)
- Multi-modal mixing (images + text on canvas)

---

**Built with**: Python, PIL/Pillow  
**Tested with**: Python 3.10+  
**Dependencies**: Pillow (PIL)

For questions or suggestions, consider this a starting point for exploration!
