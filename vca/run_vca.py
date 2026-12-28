import argparse
import json
import os
from pathlib import Path

from .data import load_egoschema, load_lvbench


def run(args):
    from decord import VideoReader

    from .agent import explore
    from .backends import make_backend
    from .scoring import correct

    loader = load_egoschema if args.dataset == "EgoSchema" else load_lvbench
    generate = make_backend(args.model)
    args.log_path.mkdir(parents=True, exist_ok=True)
    path = args.log_path / (args.log_file or f"{args.dataset}.jsonl")
    total = right = rounds = 0
    with path.open("a") as log:
        for uid, video_path, question, target in loader(args.data_root):
            answer, steps = explore(VideoReader(str(video_path)), question, generate, args)
            ok = correct(answer, target, args.dataset)
            row = {
                "id": uid,
                "model": args.model,
                "answer": answer,
                "target": target,
                "correct": ok,
                "rounds": steps,
            }
            print(json.dumps(row), file=log, flush=True)
            total += 1
            right += ok
            rounds += steps
            print(
                f"[vca] {right}/{total} correct ({right / total:.2%}), "
                f"{rounds / total:.2f} rounds",
                flush=True,
            )
    if not total:
        raise ValueError("No questions found")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset", choices=["EgoSchema", "LVBench"], default="EgoSchema")
    parser.add_argument("--data_root", type=Path, default=os.getenv("VCA_DATA_ROOT"))
    parser.add_argument("--model", default="gpt-4o")
    parser.add_argument("--num_frames", type=int, default=4)
    parser.add_argument("--buffer_size", type=int, default=8)
    parser.add_argument("--max_rounds", type=int, default=10)
    parser.add_argument("--log_path", type=Path, default=Path("vca_out"))
    parser.add_argument("--log_file")
    args = parser.parse_args()
    if args.data_root is None:
        parser.error("Set --data_root or VCA_DATA_ROOT")
    if args.num_frames < 3 or args.buffer_size < args.num_frames or args.max_rounds < 0:
        parser.error("Expected 3 <= num_frames <= buffer_size and max_rounds >= 0")
    run(args)


if __name__ == "__main__":
    main()
