import anthropic
import json
import random
from datetime import date

TOPICS = [
    "creative burnout and how to recover",
    "imposter syndrome as an artist",
    "the comparison trap on social media",
    "dealing with rejection and building resilience",
    "financial stress as a creative",
    "setting healthy boundaries with your art",
    "artist loneliness and finding community",
    "the pressure to always be creating",
    "creative blocks and what they're telling you",
    "self-worth beyond your output",
    "the vulnerability of sharing your work",
    "rest as a radical act for creatives",
    "managing performance anxiety",
    "healing through your art",
    "when passion becomes pressure",
    "the emotional labour of being an artist",
    "finding your people as a musician",
    "dealing with unsolicited criticism",
    "the myth of overnight success",
    "protecting your creative energy",
    "learning to receive praise gracefully",
    "grief and creativity intertwined",
    "the loneliness of the late-night studio session",
    "when your art isn't enough to pay the bills",
    "the identity shift after a creative failure",
    "saying no to protect your yes",
    "creating without an audience watching",
]

_used_topics: list[str] = []


def pick_topic() -> str:
    global _used_topics
    available = [t for t in TOPICS if t not in _used_topics]
    if not available:
        _used_topics = []
        available = TOPICS[:]
    topic = random.choice(available)
    _used_topics.append(topic)
    return topic


def generate_carousel_content(topic: str | None = None) -> dict:
    if not topic:
        topic = pick_topic()

    client = anthropic.Anthropic()

    prompt = f"""You are creating Instagram carousel content for "Sound Bound Souls" — a community account supporting the mental health of artists and musicians of all kinds.

Today's topic: "{topic}"

Return ONLY valid JSON with this exact structure (no markdown, no explanation):
{{
    "topic": "{topic}",
    "hook": "A bold 1-2 line statement that stops the scroll. No hashtags. Under 85 characters. Make it feel like someone finally said what the artist has been feeling.",
    "slides": [
        {{"title": "3-6 word bold title", "body": "2-3 sentences of grounded insight or a practical tip. Under 130 characters total."}},
        {{"title": "3-6 word bold title", "body": "2-3 sentences. Under 130 characters total."}},
        {{"title": "3-6 word bold title", "body": "2-3 sentences. Under 130 characters total."}}
    ],
    "cta": "One action line (e.g. 'Save this for your next creative crash' or 'Share with an artist who needs this today'). Under 70 chars.",
    "caption": "A warm 100-150 character Instagram caption that feels human, not corporate. End with 4-6 hashtags: #soundboundsouls #artistmentalhealth and 2-4 more relevant ones."
}}

Tone rules:
- Speak directly to the artist, use "you"
- Warm but honest — not toxic positivity
- No clinical language
- Make them feel seen, not lectured
- Slides array must have exactly 3 items"""

    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1200,
        messages=[{"role": "user", "content": prompt}],
    )

    text = response.content[0].text.strip()
    start = text.find("{")
    end = text.rfind("}") + 1
    return json.loads(text[start:end])
