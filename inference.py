from openai import OpenAI
import os
import json
import argparse

# ==============================
# REQUIRED ENV VARIABLES
# ==============================
API_BASE_URL = os.getenv("API_BASE_URL", "https://router.huggingface.co/v1")
MODEL_NAME = os.getenv("MODEL_NAME", "Qwen/Qwen2.5-72B-Instruct")
HF_TOKEN = os.getenv("HF_TOKEN")

# OPTIONAL VARIABLE
LOCAL_IMAGE_NAME = os.getenv("LOCAL_IMAGE_NAME")

print("START: Initializing inference")
print("STEP: Loading environment variables")

# ==============================
# OPENAI CLIENT
# ==============================
client = OpenAI(
    base_url=API_BASE_URL,
    api_key=HF_TOKEN
)

print("STEP: OpenAI client initialized")


def ask_llm(prompt: str):
    print("STEP: Sending request to model")

    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {"role": "system", "content": "You are an expert SQL assistant."},
            {"role": "user", "content": prompt}
        ],
        temperature=0,
        max_tokens=512
    )

    print("STEP: Response received")

    return response.choices[0].message.content


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--prompt", type=str, default="Generate SQL query")
    parser.add_argument("--output", type=str, default=None)
    args = parser.parse_args()

    result = ask_llm(args.prompt)

    print("END: Inference completed")

    if args.output:
        with open(args.output, "w") as f:
            json.dump({"result": result}, f)

    print(result)


if __name__ == "__main__":
    main()
