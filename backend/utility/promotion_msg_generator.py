import openai


def generate_promo(order_data):
    # Example: "User orders Margherita Pizza every Friday"
    prompt = f"Create a marketing message under 10 words with emojis for a customer who orders {order_data}."

    response = openai.chat.completions.create(
        model="gpt-5.4-nano",
        messages=[
            {
                "role": "system",
                "content": "You are a witty marketing assistant for a restaurant. Max 10 words. Use emojis.",
            },
            {"role": "user", "content": prompt},
        ],
        max_tokens=25,
        temperature=0.7,
    )
    return response.choices[0].message.content


# Output: "Pizza night? 🍕 Your favorite Margherita is waiting! 🎁"
