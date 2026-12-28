ANSWER = {
    "EgoSchema": "please give the answer in the format: {Option #}.",
    "LVBench": (
        "please select the best answer from the options provided and directly provide "
        "the letter representing your choice without giving any explanation."
    ),
}

HINT = (
    "Hint: Do not rush to provide an answer. Take time to verify details and gather sufficient "
    "information before concluding. Approach each question as a step toward building a "
    "comprehensive understanding, ensuring accuracy over speed."
)

REWARD_HINT = (
    "Hint: Since only the start and end frames of each segment are provided, first imagine the "
    "possible content within each segment based on these frames before making a decision. "
    "In your explanation, describe your reasoning process and any inferred details about the "
    "segment's content, using specific observations from the start and end frames as a basis "
    "for these inferences."
)


def agent_prompt(question, dataset, length, indices, scores, remaining, first):
    if first:
        intro = (
            f"You are a helpful assistant with access to a video that is {length} frames long "
            f"({length // 30} seconds).\nPlease answer the following question.\n\n{question}\n\n"
        )
    else:
        intro = (
            f"You selected Segment [{indices[0]}, {indices[-1]}] in the previous round, and here "
            f"are the representative frames sampled from this segment: Frame indices: {indices}. "
            f"\n\nRecall the question:\n{question}\n\n"
        )

    if not remaining or not scores:
        return intro + "Using all the information you have, " + ANSWER[dataset]

    segments = "".join(
        f"Segment {i}: [{start}, {end}] || Relevance Score: {reward['score']}%\n"
        for i, ((start, end), reward) in enumerate(scores.items())
    )
    if first:
        task = (
            "You are tasked with exploring the video to gather the information needed to answer "
            "a specific question with complete confidence. At each step, you may select one segment "
            "of the video to examine. Once you choose a segment, you will receive a set of "
            "representative frames sampled from that segment. Use each exploration step "
            "strategically to uncover key details, progressively refining your understanding of "
            "the video's content. Continue exploring as needed until you have acquired all the "
            "information necessary to confidently answer the question with 100% certainty.\n"
            f"To begin, you are provided with {len(indices)} uniformly sampled frames from the "
            f"video, with frame indices: {indices}. Using these frames, the video has been divided "
            f"into {len(scores)} distinct segments, each covering a specific interval. "
            f"The interval for each segment is detailed below.\n\n{segments}\n"
            "For each segment, an auxiliary video assistant has already evaluated the relevance "
            "score between these frames and the original question to assist you in your exploration. "
            "Focus on the segments most likely to contain key information for confidently answering "
            "the question.\nNow, proceed with your exploration, selecting the first segment you "
            "wish to explore. Please provide your choice in the following format:\n\n{segment: int}."
        )
    else:
        task = (
            "Now, based on these newly viewed frames, continue exploring the video to gather "
            f"further information. The full video is {length} frames long ({length // 30} seconds). "
            "The current segment information is provided below, along with relevance scores from "
            f"an auxiliary assistant to guide your next steps.\n\n{segments}\n"
            f"Remember, you have {remaining} remaining opportunities to explore the video to gather "
            "sufficient information. Review the relevance scores across segments and choose your "
            "next segment strategically to build a deeper understanding. Your goal remains to "
            "achieve a comprehensive view, enabling you to answer the question with complete "
            "confidence.\nPlease proceed by selecting the next segment to explore. "
            "Provide your choice in the following format:\n{segment: int}."
        )
    return f"{intro}{task}\n\n{HINT}\n\nIf you have enough information to answer this question, {ANSWER[dataset]}"


def reward_prompt(question, length, indices, segments, scores):
    duration = f"{length}-frame video ({length // 30} seconds in duration)"
    if scores:
        chosen = list(scores).index((indices[0], indices[-1]))
        previous = "".join(
            f"segment {i}: Frames [{start}, {end}]: "
            f"{{explanation: {reward['explanation']}, score: {reward['score']}}}\n"
            for i, ((start, end), reward) in enumerate(scores.items())
        )
        intro = (
            "You are acting as a reward model in a multi-round video question-answering process. "
            f"You have access to a {duration} segmented into frames, along with results from a "
            "previous round of evaluation. In this round, one specific segment has been further "
            f"divided to provide more detailed analysis. You are provided with new frames ({indices}) "
            "to assess these sub-segments in relation to the question. "
            f"The original goal question is shown below:\n{question}\n"
            f"In the last round, the video was divided into {len(scores)} segments, each segment "
            f"evaluated for its relevance to the goal question. Here are previous round results:\n\n"
            f"{previous}\nIn this round, Segment {chosen} ({indices[0]}, {indices[-1]}) has now "
            f"been further explored with {len(indices)} new uniformly sampled frames {indices}, "
            f"dividing it into {len(segments)} new sub-segments:\n\n"
        )
        task = (
            "Your task is to evaluate these new sub-segments for relevance to the original goal "
            "question based on provided frames, to assist in identifying the segment(s) that most "
            "effectively answer the question, while considering the context and results from the "
            "previous round.\n"
        )
        prefix = f"{chosen}."
    else:
        intro = (
            "You are acting as a reward model to guide the video question-answering process, "
            f"with access to a {duration}. You are provided with {len(indices)} uniformly sampled "
            f"frames from this video, at the following frame indices: {indices}, which divide the "
            f"video into {len(segments)} segments:\n\n"
        )
        task = (
            "\nYour task is to evaluate the relevance of each segment in answering the question "
            "below, to assist in identifying the segment(s) that most effectively answer the "
            f"question.\n\n{question}\n\n"
        )
        prefix = ""

    intervals = "".join(
        f"segment {prefix}{i}: Frames [{start}, {end}]\n" for i, (start, end) in enumerate(segments)
    )
    output = "\n".join(
        f"segment {prefix}{i}: {{explanation: str, score: int}}" for i in range(len(segments))
    )
    guidance = (
        ", ensuring consistency with the scores and explanations from previous segments."
        if scores
        else "."
    )
    return (
        f"{intro}{intervals}{task}"
        "First provide an explanation based on the specific details observed in each sub-segment, "
        "then assign a relevance score from 0% to 100%. "
        f"Focus on each segment's alignment with the question{guidance}\n\n"
        f"{REWARD_HINT}\n\nPlease give the answer in the format:\n\n{output}"
    )
