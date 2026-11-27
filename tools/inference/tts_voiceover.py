#!/usr/bin/env python3
"""Generate the voiceover MP3 from script.txt with edge-tts.

One paragraph per line matches one storyboard sentence each. Read the script
word for word downstream - the engine time-aligns the picture to this audio.

Usage: python3 tools/inference/tts_voiceover.py script.txt voice.mp3 [rate]
"""
import asyncio, sys
import edge_tts

def main():
    script, out = sys.argv[1], sys.argv[2]
    rate = sys.argv[3] if len(sys.argv) > 3 else "+6%"
    text = open(script).read()
    lines = [ln for ln in text.splitlines() if not ln.lstrip().startswith("#")]
    text = "\n".join(lines)
    asyncio.run(edge_tts.Communicate(text, "en-US-AndrewNeural", rate=rate).save(out))
    print("wrote", out)

if __name__ == "__main__":
    main()
