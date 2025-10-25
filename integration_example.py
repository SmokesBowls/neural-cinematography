"""
PRACTICAL INTEGRATION EXAMPLE
==============================

This shows how to integrate the TextCanvas system with a real LM.
Demonstrates the full conversation flow including the transition.
"""

import sys
sys.path.append('/home/claude')

from text_canvas import TextImageMaker
import base64


class TextCanvasLMIntegration:
    """
    Wrapper that manages LM conversations with TextCanvas context.
    """
    
    def __init__(self, canvas_width=600, canvas_height=400):
        self.maker = TextImageMaker(canvas_width, canvas_height)
        self.system_prompt = self._create_system_prompt()
        
    def _create_system_prompt(self):
        """Generate the system prompt for the LM."""
        return """You are participating in a unique conversation system:

PHASE 1 - TEXT MODE: You receive normal text history. Each message is being rendered onto a visual canvas.

PHASE 2 - IMAGE MODE: When the canvas fills, you receive ONLY an image of the conversation. You must use your vision capabilities to read the text from the image.

IMPORTANT:
- In image mode, you CANNOT access original text
- You must read everything from the image using OCR/vision
- Maintain natural conversation flow
- Acknowledge the transition naturally if it occurs

Track the canvas utilization percentage provided in the metadata."""

    def chat(self, user_message, mock_lm_response=None):
        """
        Process a user message and get LM response.
        
        Args:
            user_message: The user's input
            mock_lm_response: For demo, provide mock LM response
            
        Returns:
            dict with response and metadata
        """
        # Add user message to canvas
        result = self.maker.add_message("user", user_message)
        
        # Prepare context for LM
        context = self.maker.get_context_for_model()
        
        # Build the prompt based on mode
        if context['type'] == 'text':
            # Text mode - send text history
            messages = [
                {"role": "system", "content": self.system_prompt},
            ]
            
            for msg in context['history']:
                messages.append({
                    "role": msg['role'],
                    "content": msg['content']
                })
            
            messages.append({
                "role": "user", 
                "content": user_message
            })
            
            metadata = {
                "mode": "text",
                "canvas_utilization": context['canvas_utilization'],
                "messages_count": len(context['history'])
            }
            
        else:
            # Image mode - send only image
            messages = [
                {"role": "system", "content": self.system_prompt},
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "image",
                            "source": {
                                "type": "base64",
                                "data": context['image']  # In real system, this would be the image
                            }
                        },
                        {
                            "type": "text",
                            "text": f"[Previous conversation shown in image above]\n\nUser: {user_message}"
                        }
                    ]
                }
            ]
            
            metadata = {
                "mode": "image_only",
                "canvas_utilization": 1.0,
                "instruction": context['instruction']
            }
        
        # In a real system, you'd call the LM API here:
        # response = call_anthropic_api(messages)
        
        # For demo, use mock response
        if mock_lm_response is None:
            if metadata['mode'] == 'image_only':
                assistant_response = "[LM would read from image and respond here]"
            else:
                assistant_response = f"I understand. (Canvas {metadata['canvas_utilization']*100:.1f}% full)"
        else:
            assistant_response = mock_lm_response
        
        # Add assistant response to canvas
        self.maker.add_message("assistant", assistant_response)
        
        return {
            "response": assistant_response,
            "metadata": metadata,
            "canvas_full": result['canvas_full']
        }
    
    def get_canvas_image(self):
        """Get the current canvas as an image."""
        return self.maker.canvas.canvas
    
    def save_canvas(self, filepath):
        """Save the current canvas."""
        self.maker.save_canvas(filepath)


def demo_integration():
    """Demonstrate the integration with a mock conversation."""
    print("=" * 70)
    print("TEXTCANVAS + LM INTEGRATION DEMO")
    print("=" * 70)
    print("\nThis simulates a real LM conversation with automatic context management.\n")
    
    # Create integration
    integration = TextCanvasLMIntegration(canvas_width=500, canvas_height=250)
    
    conversation = [
        ("What is machine learning?", 
         "Machine learning is a branch of AI where systems learn from data without explicit programming."),
        
        ("How does it differ from traditional programming?",
         "Traditional programming uses explicit rules, while ML learns patterns from examples and data."),
        
        ("What are neural networks?",
         "Neural networks are computing systems inspired by biological brains, with interconnected nodes processing information."),
        
        ("Can you explain deep learning?",
         "Deep learning uses neural networks with many layers to learn hierarchical representations of complex data."),
        
        ("What are some applications?",
         "Applications include image recognition, natural language processing, autonomous vehicles, and medical diagnosis."),
    ]
    
    print("Starting conversation...\n")
    
    for i, (user_msg, assistant_msg) in enumerate(conversation, 1):
        print(f"\n{'─' * 70}")
        print(f"Turn {i}")
        print(f"{'─' * 70}")
        print(f"👤 User: {user_msg}")
        
        result = integration.chat(user_msg, mock_lm_response=assistant_msg)
        
        print(f"🤖 Assistant: {result['response'][:60]}...")
        print(f"\n📊 Metadata:")
        print(f"   Mode: {result['metadata']['mode']}")
        print(f"   Canvas: {result['metadata']['canvas_utilization']*100:.1f}% full")
        
        if result['canvas_full']:
            print("\n" + "!" * 70)
            print("🎨 TRANSITION TO IMAGE-ONLY MODE!")
            print("!" * 70)
            print("\nFrom this point forward:")
            print("  • LM receives only the canvas image")
            print("  • Must use vision to read conversation history")
            print("  • No access to original text strings")
            
            integration.save_canvas("/mnt/user-data/outputs/integration_demo.png")
            print("\n✅ Saved canvas at transition: integration_demo.png")
            
            # Show what the next interaction would look like
            print("\n" + "─" * 70)
            print("NEXT TURN (if conversation continued):")
            print("─" * 70)
            print("👤 User: 'Summarize what we've discussed'")
            print("\n🔧 LM Receives:")
            print("   1. System prompt explaining image mode")
            print("   2. IMAGE: Canvas with all previous messages")
            print("   3. Current user message")
            print("\n🤖 LM Must:")
            print("   1. Use vision to read the image")
            print("   2. Parse [USER] and [ASSISTANT] messages")
            print("   3. Generate summary from visible content")
            print("   4. Respond naturally without mentioning the constraint")
            
            break
    
    print("\n" + "=" * 70)
    print("DEMO COMPLETE")
    print("=" * 70)


def show_api_example():
    """Show pseudo-code for real API integration."""
    print("\n\n" + "=" * 70)
    print("REAL API INTEGRATION EXAMPLE (Pseudo-code)")
    print("=" * 70)
    
    code = '''
# Example using Anthropic's Claude API

import anthropic
from text_canvas import TextImageMaker

def chat_with_canvas(user_message, maker, client):
    """Send message with appropriate context."""
    
    # Add to canvas
    result = maker.add_message("user", user_message)
    context = maker.get_context_for_model()
    
    if context['type'] == 'text':
        # Standard text conversation
        messages = []
        for msg in context['history']:
            messages.append({
                "role": msg['role'],
                "content": msg['content']
            })
        
        response = client.messages.create(
            model="claude-sonnet-4-5-20250929",
            max_tokens=1024,
            messages=messages
        )
        
    else:
        # Image-only mode
        image_data = context['image_base64']
        
        response = client.messages.create(
            model="claude-sonnet-4-5-20250929",
            max_tokens=1024,
            messages=[{
                "role": "user",
                "content": [
                    {
                        "type": "image",
                        "source": {
                            "type": "base64",
                            "media_type": "image/png",
                            "data": image_data,
                        }
                    },
                    {
                        "type": "text",
                        "text": user_message
                    }
                ]
            }]
        )
    
    assistant_msg = response.content[0].text
    maker.add_message("assistant", assistant_msg)
    
    return assistant_msg

# Usage
client = anthropic.Anthropic(api_key="your-key")
maker = TextImageMaker(canvas_width=600, canvas_height=400)

response = chat_with_canvas("Hello!", maker, client)
print(response)
'''
    
    print(code)
    print("\n✅ This shows how to integrate with a real API")
    print("   The key is switching between text and image modes seamlessly.")


if __name__ == "__main__":
    demo_integration()
    show_api_example()
    
    print("\n\n" + "🎨" * 35)
    print("For complete documentation, see README.md")
    print("🎨" * 35 + "\n")
