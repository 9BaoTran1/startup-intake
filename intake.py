"""Check and sort startup submissions. Nothing is ever deleted or rejected.

Run: python intake.py submissions.json
"""
import json
import re
import sys
from difflib import SequenceMatcher

REQUIRED = ["name", "email", "website", "stage", "description"]
STAGES = ["early", "growth", "scale-up"]  # the stages named on startup-selection.ch
SAME_TEXT = 0.8  # starting value, to be tuned on real submissions


def field(submission, key):
    """Read a field as clean text. Empty, null and absent all become ''."""
    return str(submission.get(key) or "").strip().lower()


def clean_name(name):
    """'alpencharge ag' becomes 'alpencharge'."""
    name = re.sub(r"\b(ag|gmbh|sa|sarl|ltd|inc)\b", "", name)
    return re.sub(r"[^\w]", "", name)


def clean_website(url):
    """'https://www.foo.ch/en' becomes 'foo.ch'."""
    url = re.sub(r"^https?://", "", url)
    return re.sub(r"^www\.", "", url).split("/")[0]


def shared_signals(a, b):
    """List what two submissions have in common: name, website, product."""
    signals = []
    name = clean_name(field(a, "name"))
    if name and name == clean_name(field(b, "name")):
        signals.append("name")
    website = clean_website(field(a, "website"))
    if website and website == clean_website(field(b, "website")):
        signals.append("website")
    text_a, text_b = field(a, "description"), field(b, "description")
    if text_a and text_b and SequenceMatcher(None, text_a, text_b).ratio() >= SAME_TEXT:
        signals.append("product")
    return signals


def check(new, earlier):
    """Return (status, reason, related_id) for one submission."""
    # Compare with every earlier submission and keep the closest one.
    closest, signals = None, []
    for old in earlier:
        found = shared_signals(new, old)
        if len(found) > len(signals):
            closest, signals = old, found

    # Rule 1: two or more signals -> duplicate. One signal -> a person decides.
    if len(signals) >= 2:
        return "duplicate", "Same " + ", ".join(signals), closest["id"]
    if len(signals) == 1:
        return "human_review", "Same " + signals[0] + " only", closest["id"]

    # Rule 2: something is missing -> keep it and ask.
    missing = [key for key in REQUIRED if not field(new, key)]
    if missing:
        return "needs_info", "Please send us: " + ", ".join(missing), None

    # Rule 3: a value we have no rule for -> a person decides.
    if field(new, "stage") not in STAGES:
        return "human_review", "Unknown stage: " + new["stage"], None
    return "ready", "Complete, ready for human assessment", None


def process(submissions):
    results = []
    for i, new in enumerate(submissions):
        status, reason, related = check(new, submissions[:i])
        results.append({**new, "status": status, "reason": reason, "related_to": related})
    return results


if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as f:
        print(json.dumps(process(json.load(f)), indent=2, ensure_ascii=False))
