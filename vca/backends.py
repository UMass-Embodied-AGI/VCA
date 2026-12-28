import base64
import io
import os

from PIL import Image


def encode_frame(frame):
    buffer = io.BytesIO()
    Image.fromarray(frame).save(buffer, format="PNG")
    data = base64.b64encode(buffer.getvalue()).decode("ascii")
    return {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{data}"}}


def make_backend(model):
    from openai import AzureOpenAI, OpenAI

    client = (
        AzureOpenAI(max_retries=4) if os.getenv("AZURE_OPENAI_ENDPOINT") else OpenAI(max_retries=4)
    )

    def generate(messages):
        response = client.chat.completions.create(
            model=model, messages=messages, temperature=0.5, top_p=0.95, max_tokens=16384
        )
        text = response.choices[0].message.content
        if not text:
            raise ValueError("Empty model response")
        return text.strip()

    return generate
