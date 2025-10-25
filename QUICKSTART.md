# 🚀 TextCanvas Quick Start Guide

## What is This?

A system that progressively renders text conversations onto an image canvas. Once full, the language model must read the conversation from the image using vision/OCR instead of receiving text directly.

## 30-Second Demo

```python
from text_canvas import TextImageMaker

# Create canvas
maker = TextImageMaker(canvas_width=600, canvas_height=400)

# Add messages
maker.add_message("user", "What's quantum computing?")
maker.add_message("assistant", "Quantum computing uses qubits...")

# Keep adding until full
result = maker.add_message("user", "Tell me more")

if result['canvas_full']:
    # Now in image-only mode!
    maker.save_canvas("conversation.png")
```

## Files to Start With

### 1. Core Implementation
- **`text_canvas.py`** - Main code (3 classes: TextCanvas, TextImageMaker, CanvasPresets)

### 2. See It In Action
- **`00_OVERVIEW.png`** - Visual overview of all examples
- **`full_transition.png`** - Example of a complete canvas
- **`integration_example.py`** - How to use with an LM API

### 3. Documentation
- **`README.md`** - Complete documentation
- **`system_prompt.txt`** - System prompt for LM integration

## Key Concepts

### Phase 1: Text Mode
```
Canvas: [██░░░░░] 25% full
✓ LM receives text
✓ Normal conversation
```

### Phase 2: Image Mode (Canvas Full)
```
Canvas: [██████████] 100% full
✓ LM receives only image
✗ No text access
→ Must use vision/OCR
```

## Example Sizes

| Preset | Dimensions | Capacity | Use Case |
|--------|-----------|----------|----------|
| Tweet | 600×200 | ~15 words | Short exchanges |
| Paragraph | 700×400 | ~180 words | Medium conversations |
| Page | 800×1000 | ~630 words | Long discussions |

## Running Demos

```bash
# See everything
python demo_suite.py

# Just see the transition
python full_transition_demo.py

# Integration example
python integration_example.py
```

## Integration Pattern

```python
# 1. Setup
maker = TextImageMaker(canvas_width=600, canvas_height=400)
context = maker.get_context_for_model()

# 2. Check mode
if context['type'] == 'text':
    # Send text to LM
    response = call_lm(text_history)
else:
    # Send image to LM
    response = call_lm_with_vision(context['image'])

# 3. Add response
maker.add_message("assistant", response)
```

## Why Is This Cool?

1. **Tests vision capabilities** - Forces LMs to actually use OCR
2. **Novel constraint** - Different from normal text-only conversations
3. **Research tool** - Study how models handle lossy transitions
4. **Educational** - Shows difference between text and vision processing

## What to Try

- [ ] Create your own canvas size
- [ ] Experiment with different fonts
- [ ] Add color coding for user vs assistant
- [ ] Test with actual LM API
- [ ] Measure OCR accuracy
- [ ] Add timestamps or other metadata

## Common Patterns

### Auto-save at transition
```python
result = maker.add_message("user", message)
if result['canvas_full']:
    maker.save_canvas(f"transition_{timestamp}.png")
```

### Utilization monitoring
```python
result = maker.add_message("user", message)
print(f"Canvas: {result['utilization']*100:.1f}% full")
```

### Presets
```python
from text_canvas import CanvasPresets

maker = TextImageMaker(**CanvasPresets.tweet_size())
maker = TextImageMaker(**CanvasPresets.paragraph())
maker = TextImageMaker(**CanvasPresets.page())
```

## Next Steps

1. Read `README.md` for full documentation
2. Look at `00_OVERVIEW.png` to see all examples
3. Run `integration_example.py` to see LM integration
4. Modify `text_canvas.py` to add features
5. Create your own conversation and watch it transition!

## Questions?

- See `README.md` for detailed explanations
- Look at `system_prompt.txt` for LM instructions
- Check example images to see results
- Experiment with the code!

---

**Key Insight**: This system makes the implicit (LM processing text) explicit (LM must visibly read from image), creating an interesting constraint for testing and research.

🎨 Happy experimenting!
