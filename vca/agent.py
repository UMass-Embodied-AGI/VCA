from collections import defaultdict
from statistics import mean

import numpy as np

from . import prompts
from .backends import encode_frame
from .scoring import choose_segment, parse_rewards


def user_message(prompt, frames):
    return {"role": "user", "content": [*frames, {"type": "text", "text": prompt}]}


def messages(history, memory):
    result = []
    ordered = [memory[i] for i in sorted(memory)]
    for turn, (prompt, answer) in enumerate(history):
        frames = [frame for step, frame in ordered if step == turn]
        result.append(user_message(prompt, frames))
        if answer is not None:
            result.append({"role": "assistant", "content": answer})
    return result


def explore(video, question, generate, args):
    length = len(video)
    if not length:
        raise ValueError("Empty video")
    start, end = 0, length - 1
    scores = {}
    relevance = defaultdict(list)
    history = []
    memory = {}

    for turn in range(args.max_rounds + 1):
        indices = np.linspace(start, end, min(args.num_frames, end - start + 1), dtype=int).tolist()
        frames = [encode_frame(frame) for frame in video.get_batch(indices).asnumpy()]
        segments = [(a, b) for a, b in zip(indices, indices[1:]) if b > a + 1]

        if segments:
            prompt = prompts.reward_prompt(question, length, indices, segments, scores)
            rewards = parse_rewards(generate([user_message(prompt, frames)]), len(segments))
            for segment, reward in zip(segments, rewards):
                scores[segment] = reward
                for index in segment:
                    relevance[index].append(reward["score"])
        scores.pop((start, end), None)
        scores = dict(sorted(scores.items()))

        for index, frame in zip(indices, frames):
            memory[index] = (turn, frame)
        older = [index for index in memory if index not in indices]
        older.sort(key=lambda i: mean(relevance[i]) if relevance[i] else 0, reverse=True)
        for index in older[args.buffer_size - len(indices) :]:
            del memory[index]

        remaining = args.max_rounds - turn
        prompt = prompts.agent_prompt(
            question, args.dataset, length, indices, scores, remaining, turn == 0
        )
        history.append((prompt, None))
        answer = generate(messages(history, memory))
        if not remaining or not scores:
            return answer, turn
        chosen = choose_segment(answer, scores)
        if chosen is None:
            return answer, turn
        history[-1] = (prompt, answer)
        start, end = chosen
