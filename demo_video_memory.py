"""
Quick demo: Turn a conversation into an MP4 file
"""
from video_memory import VideoMemory

print("""
╔══════════════════════════════════════════════════════════════════╗
║                 VIDEO MEMORY DEMONSTRATION                        ║
║          Conversations → MP4 → Semantic Search                   ║
╚══════════════════════════════════════════════════════════════════╝
""")

# Create conversation about space
print("Creating conversation about space exploration...")
space = VideoMemory("space_exploration")

messages = [
    ("USER", "Tell me about SpaceX."),
    ("ASSISTANT", "SpaceX, founded by Elon Musk in 2002, revolutionized space travel with reusable rockets. Their Falcon 9 and Starship vehicles have dramatically reduced launch costs."),
    ("USER", "What about the Mars mission?"),
    ("ASSISTANT", "SpaceX aims to establish a self-sustaining city on Mars. The Starship is designed to carry up to 100 people and cargo to Mars, with the goal of making humanity multi-planetary."),
    ("USER", "How does Starship work?"),
    ("ASSISTANT", "Starship is a fully reusable spacecraft with two stages: the Super Heavy booster and the Starship upper stage. Both return to Earth and land vertically for reuse."),
]

for role, content in messages:
    space.add_message(role, content)
    print(f"  Added: [{role}] {content[:50]}...")

# Encode to video
print("\n📹 Encoding to MP4 with H.265...")
space.encode_video(fps=1, crf=28)

# Search examples
print("\n🔍 Search Examples:")
for query in ["Mars", "SpaceX", "reusable"]:
    results = space.search(query)
    print(f"\n  '{query}': {len(results)} results")
    for r in results:
        print(f"    → Frame {r['frame']}: {r['preview'][:60]}...")

print("\n" + "="*70)
print("✅ COMPLETE!")
print("="*70)
print(f"Your conversation is now stored as: {space.video_path}")
print(f"Total storage: {space.video_path.stat().st_size / 1024:.1f} KB")
print("\nYou can:")
print("  • Open the MP4 in any video player")
print("  • Search it with the index")
print("  • Feed frames to an LLM as vision tokens")
print("  • Share the file (it's portable!)")
