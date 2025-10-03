import os
import json
from datetime import datetime
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def parse_expense(natural_language_input):
    prompt = f"""Parse the following expense description into JSON format with these fields:
- date (YYYY-MM-DD format, use today's date if not specified: {datetime.now().strftime('%Y-%m-%d')})
- amount (float, just the number)
- category (string, e.g., food, transport, entertainment, utilities, etc.)
- description (string, brief description of the expense)
- payment_method (string, e.g., cash, credit, debit, etc. if mentioned, otherwise null)
- vendor (string, the store, restaurant, or business name if mentioned, otherwise null)
- business_expense (boolean, true if this is a business expense, false otherwise)

Expense: "{natural_language_input}"

Return ONLY valid JSON, no additional text."""

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "You are a helpful assistant that parses expense descriptions into structured JSON. Always return valid JSON only."},
            {"role": "user", "content": prompt}
        ],
        temperature=0
    )

    result = response.choices[0].message.content.strip()

    if result.startswith("```json"):
        result = result[7:]
    if result.startswith("```"):
        result = result[3:]
    if result.endswith("```"):
        result = result[:-3:]

    result = result.strip()

    try:
        parsed = json.loads(result)

        required_fields = ['date', 'amount']
        for field in required_fields:
            if field not in parsed:
                raise ValueError(f"Missing required field: {field}")

        if not isinstance(parsed['amount'], (int, float)):
            raise ValueError("Amount must be a number")

        if 'business_expense' not in parsed:
            parsed['business_expense'] = False

        return parsed
    except json.JSONDecodeError as e:
        raise ValueError(f"Invalid JSON response from LLM: {e}")
