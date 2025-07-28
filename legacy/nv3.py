from litellm import completion
import os

os.environ['NVIDIA_NIM_API_KEY'] = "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"
response = completion(
    model="nvidia_nim/meta/llama3-70b-instruct",
    messages=[
        {
            "role": "user",
            "content": "What's the weather like in Boston today in Fahrenheit?",
        }
    ],
    stream=True,
    temperature=0.2,        # optional
    top_p=0.9,              # optional
    frequency_penalty=0.1,  # optional
    presence_penalty=0.1,   # optional
    max_tokens=1000,          # optional
    stop=["\n\n"],          # optional
)

text_part = ""
for chunk in response:
    token = chunk.choices[0].delta.content
    if token:
        text_part += token

print(text_part)

