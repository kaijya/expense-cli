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

def parse_query(natural_language_query):
    prompt = f"""Parse the following natural language query about expenses into a structured format.

Available expense fields:
- date (string, YYYY-MM-DD format)
- amount (float)
- category (string)
- description (string)
- payment_method (string)
- vendor (string)
- business_expense (boolean)

Query: "{natural_language_query}"

Return JSON with this structure:
{{
  "action": "query" | "update" | "delete" | "aggregate",
  "filters": {{
    "field_name": {{"operator": "equals|contains|greater_than|less_than|between", "value": "value or [min, max] for between"}},
    ...
  }},
  "updates": {{  // only for "update" action
    "field_name": "new_value",
    ...
  }},
  "aggregation": {{  // only for "aggregate" action
    "operation": "sum|count|average|min|max",
    "field": "field_name to aggregate (required for sum/average/min/max, optional for count)"
  }},
  "title": "human-readable description of the query"
}}

Examples:
- "Show all business expenses" -> {{"action": "query", "filters": {{"business_expense": {{"operator": "equals", "value": true}}}}, "title": "Business Expenses"}}
- "Get expenses over $100" -> {{"action": "query", "filters": {{"amount": {{"operator": "greater_than", "value": 100}}}}, "title": "Expenses Over $100"}}
- "Show Uber expenses" -> {{"action": "query", "filters": {{"vendor": {{"operator": "contains", "value": "uber"}}}}, "title": "Uber Expenses"}}
- "Update all Starbucks to business expenses" -> {{"action": "update", "filters": {{"vendor": {{"operator": "contains", "value": "starbucks"}}}}, "updates": {{"business_expense": true}}, "title": "Set Starbucks as Business Expenses"}}
- "Add up all business expenses" -> {{"action": "aggregate", "filters": {{"business_expense": {{"operator": "equals", "value": true}}}}, "aggregation": {{"operation": "sum", "field": "amount"}}, "title": "Total Business Expenses"}}
- "How many Uber expenses" -> {{"action": "aggregate", "filters": {{"vendor": {{"operator": "contains", "value": "uber"}}}}, "aggregation": {{"operation": "count"}}, "title": "Count of Uber Expenses"}}
- "Average food expense" -> {{"action": "aggregate", "filters": {{"category": {{"operator": "equals", "value": "food"}}}}, "aggregation": {{"operation": "average", "field": "amount"}}, "title": "Average Food Expense"}}

Return ONLY valid JSON, no additional text."""

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "You are a helpful assistant that parses natural language queries about expenses into structured JSON. Always return valid JSON only."},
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

        if 'action' not in parsed:
            raise ValueError("Missing required field: action")

        if parsed['action'] not in ['query', 'update', 'delete', 'aggregate']:
            raise ValueError(f"Invalid action: {parsed['action']}")

        if 'filters' not in parsed:
            parsed['filters'] = {}

        if 'title' not in parsed:
            parsed['title'] = "Query Results"

        return parsed
    except json.JSONDecodeError as e:
        raise ValueError(f"Invalid JSON response from LLM: {e}")
