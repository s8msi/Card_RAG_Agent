from google import genai

client = genai.Client()

response = client.interactions.create(
    model = "gemini-2.5-flash",
    input = "Say hello in exactly five words."
)

print(response.output_text)