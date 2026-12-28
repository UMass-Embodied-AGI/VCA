import json
from urllib.parse import parse_qs, urlparse


def load_egoschema(root):
    answers = json.loads((root / "subset_answers.json").read_text())
    for item in json.loads((root / "questions.json").read_text()):
        uid = item["q_uid"]
        if uid in answers:
            options = [f"Option {i}: {item[f'option {i}']}" for i in range(5)]
            question = "\n".join([item["question"], *options])
            yield uid, root / "subset_videos" / f"{uid}.mp4", question, answers[uid]


def load_lvbench(root):
    names = {}
    for path in (root / "scripts").glob("*.json"):
        item = json.loads(path.read_text())
        url = urlparse(item["url"])
        key = parse_qs(url.query).get("v", [url.path.rsplit("/", 1)[-1]])[0]
        names[key] = item["key"]

    with (root / "data/video_info.meta.jsonl").open() as f:
        for line in f:
            if not line.strip():
                continue
            video = json.loads(line)
            path = root / f"{names.get(video['key'], video['key'])}.mp4"
            for qa in video["qa"]:
                yield qa["uid"], path, qa["question"], qa["answer"]
