import json
import time

SYSTEM_DIRECTIVE = (
    "You are a reliability engineering analyst. Extract structured semantic "
    "attributes from software defect narratives. Return only valid JSON."
)

EXTRACTION_PROMPT = """
Analyze this defect record from a safety-critical software verification campaign.

Defect narrative:
\"\"\"
{narrative}
\"\"\"

Extract the following attributes and return ONLY valid JSON:
{{
  "severity": <0=minor, 1=major, 2=critical>,
  "fault_class": <"Logic" | "Interface" | "Timing" | "Resource" | "Configuration">,
  "recurrence": <true if this references a previously resolved defect, else false>,
  "recurrence_ref": <defect id referenced, or null>,
  "subsystem": <"Navigation" | "Control" | "Communications" | "Power" | "Thermal">,
  "fix_complexity": <0.0-1.0 estimate of debugging effort from textual cues>,
  "test_phase": <"Unit" | "Integration" | "System" | "Acceptance">,
  "integration_marker": <true if the narrative references integration events,
                         configuration updates, or environment transitions>,
  "justification": <one sentence per attribute>,
  "confidence": <0.0-1.0>
}}
"""

SCHEMA_KEYS = [
    "severity", "fault_class", "recurrence", "recurrence_ref", "subsystem",
    "fix_complexity", "test_phase", "integration_marker", "confidence",
]


def validate(record):
    if not all(k in record for k in SCHEMA_KEYS):
        return False
    if record["severity"] not in (0, 1, 2):
        return False
    if not 0.0 <= float(record["fix_complexity"]) <= 1.0:
        return False
    if not 0.0 <= float(record["confidence"]) <= 1.0:
        return False
    return True


def extract_attributes(narrative, client, model="gpt-4-turbo", max_retries=3):
    for attempt in range(max_retries):
        try:
            response = client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": SYSTEM_DIRECTIVE},
                    {"role": "user", "content": EXTRACTION_PROMPT.format(narrative=narrative[:4000])},
                ],
                temperature=0.2,
                max_tokens=600,
            )
            raw = response.choices[0].message.content.strip()
            if "```" in raw:
                raw = raw.split("```")[1].replace("json", "", 1).strip()
            record = json.loads(raw)
            if validate(record):
                return record
        except Exception:
            pass
        if attempt < max_retries - 1:
            time.sleep(2 ** attempt)
    return None


def extract_corpus(narratives, api_key, model="gpt-4-turbo", verbose=True):
    from openai import OpenAI

    client = OpenAI(api_key=api_key)
    records, failures = [], []
    for i, narrative in enumerate(narratives):
        record = extract_attributes(narrative, client, model=model)
        if record is None:
            failures.append(i)
            record = {k: None for k in SCHEMA_KEYS}
        records.append(record)
        if verbose and (i + 1) % 25 == 0:
            print(f"{i + 1}/{len(narratives)} narratives processed")
    if failures:
        print(f"{len(failures)} records flagged for manual review: {failures}")
    return records
