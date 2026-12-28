import re


def parse_rewards(text, count):
    text = text.replace("*", "").replace('"', "")
    pairs = re.findall(r"explanation\s*:\s*(.*?)\s*,?\s*score\s*:\s*(\d+)", text, re.I | re.S)
    if len(pairs) != count:
        raise ValueError(f"Expected {count} segment scores, received {len(pairs)}")
    return [{"score": int(score), "explanation": explanation} for explanation, score in pairs]


def choose_segment(text, scores):
    match = re.search(r"\bsegment\s*:\s*(\d+)", text, re.I)
    if not match:
        return None
    index = int(match[1])
    if index >= len(scores):
        raise ValueError(f"Unknown segment {index}")
    return list(scores)[index]


def correct(text, target, dataset):
    if re.search(r"\bsegment\s*:", text, re.I):
        return False
    if dataset == "EgoSchema":
        match = re.search(r"\boption\s*:?\s*([0-4])\b", text, re.I)
        if not match:
            match = re.fullmatch(r"\W*([0-4])\W*", text)
    else:
        match = re.match(r"^(?:answer\s*:?\s*)?\W*([A-D])\b", text, re.I)
        if not match:
            match = re.search(r"\(([A-D])\)", text, re.I)
    return bool(match and match[1].upper() == str(target).upper())
