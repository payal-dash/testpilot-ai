import json
from openai import OpenAI
from app.config import GROQ_API_KEY

client = OpenAI(
    api_key=GROQ_API_KEY,
    base_url="https://api.groq.com/openai/v1",
)

MODEL = "openai/gpt-oss-120b"

def analyze_requirements(text: str) -> dict:
    """Send requirement text to Groq and return structured analysis."""
    system_prompt = (
        "You are a senior QA analyst. Analyze the given requirement text. "
        "Return ONLY valid JSON (no markdown fences) with this exact shape:\n"
        "{\n"
        '  "requirements": [{"id": "R1", "text": "...", "type": "functional|non-functional"}],\n'
        '  "ambiguities": [{"requirement_id": "R1", "issue": "...", "question": "..."}],\n'
        '  "summary": "one short paragraph"\n'
        "}\n"
        "Be concise and practical. If no ambiguities, return an empty list."
    )

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": text},
        ],
        temperature=0.2,
    )

    content = response.choices[0].message.content.strip()

    # Strip markdown fences if the model adds them
    if content.startswith("```"):
        content = content.split("```")[1]
        if content.startswith("json"):
            content = content[4:]
        content = content.strip()

    try:
        return json.loads(content)
    except json.JSONDecodeError:
        return {
            "requirements": [],
            "ambiguities": [],
            "summary": "AI response could not be parsed as JSON.",
            "raw": content,
        }