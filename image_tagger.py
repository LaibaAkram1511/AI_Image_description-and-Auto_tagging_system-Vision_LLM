import os
import json
import base64
import re
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# Use a vision-capable Groq model
MODEL = "meta-llama/llama-4-scout-17b-16e-instruct"


def encode_image(image_path):
    with open(image_path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")


def extract_json(text):
    try:
        match = re.search(r"\{.*\}", text, re.DOTALL)
        if match:
            return json.loads(match.group())
    except:
        pass
    return None


def analyze_image(image_path):
    try:
        base64_image = encode_image(image_path)

        prompt = """
Analyze this advertising image.

Return ONLY a JSON object with this structure:

{
  "alt_text": "",
  "tags": [],
  "brand_safety_score": 1,
  "use_cases": []
}
"""

        response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": prompt,
                        },
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpeg;base64,{base64_image}"
                            },
                        },
                    ],
                }
            ],
            temperature=0.2,
        )

        content = response.choices[0].message.content
        return extract_json(content)

    except Exception as e:
        print(e)
        return None


def main():
    image_folder = "./test_images"
    output_file = "tags_output.json"

    results = []

    if not os.path.exists(image_folder):
        print("test_images folder not found.")
        return

    print("Processing Images...\n")

    for filename in os.listdir(image_folder):

        if filename.lower().endswith((".jpg", ".jpeg", ".png")):

            print("Analyzing:", filename)

            result = analyze_image(os.path.join(image_folder, filename))

            if result:
                result["filename"] = filename
                results.append(result)
                print("Done")
            else:
                print("Failed")

    with open(output_file, "w") as f:
        json.dump(results, f, indent=4)

    print(f"\nFinished. {len(results)} images processed.")


if __name__ == "__main__":
    main()