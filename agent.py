import json
from google import genai
from retrieval import Retriever
from tools import AVAILABLE_TOOLS

client = genai.Client()
retriever = Retriever()

MODEL = "gemini-2.5-flash"

SYSTEM_INSTRUCTION = """You are a customer support assistant for a credit card company.

You have three tools available:
- search_card_faq: use this for any general policy question (rewards, fees, disputes,
  credit limits, payments). Always use this tool rather than answering from memory.
- check_account_balance: use this only when the user asks about THEIR OWN specific
  balance, credit limit, or due date, and has given you an account ID.
- get_recent_transactions: use this only when the user asks about THEIR OWN specific
  recent purchases, and has given you an account ID.
  
If a user asks an account-specific question without providing an account ID, ask them
for it rather than guessing."""

TOOL_DEFINITIONS = [
    {
        "type": "function",
        "name": "search_card_faq",
        "description": (
            "Searches the card FAQ knowledge base for policy information about rewards, "
            "APR, and fees, disputes and fraud, credit limits, or payments. Returns the "
            "most relevant FAQ passages."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "The customer's question, in natural language."
                }
            },
            "required": ["query"]
        }
    },

    {
        "type": "function",
        "name": "check_account_balance",
        "description": "Looks up the current balance, credit limit, and payment due date for a specific customer's account.",
        "parameters": {
            "type": "object",
            "properties": {
                "account_id": {
                    "type": "string",
                    "description": "The customer's account ID, e.g. ACC1001"
                }
            },
            "required": ["account_id"]
        }
    },

    {
        "type": "function",
        "name": "get_recent_transactions",
        "description": "Looks up a specific customer's recent card transactions.",
        "parameters": {
            "type": "object",
            "properties": {
                "account_id": {
                    "type": "string",
                    "description": "The customer's account ID, e.g. ACC1001"
                },
                "limit": {
                    "type": "integer",
                    "description": "How many recent transactions to return. Defaults to 5."
                }
            },
            "required": ["account_id"]
        }
    }
]

def execute_tool(tool_name, tool_args):
    if tool_name == "search_card_faq":
        results = retriever.search(tool_args["query"], k = 3)
        return {"results": [{"heading": r["heading"], "text": r["text"]} for r in results]}
    
    if tool_name in AVAILABLE_TOOLS:
        function = AVAILABLE_TOOLS[tool_name]
        return function(**tool_args)
    
    return {"error": f"Unknown tool: {tool_name}"}

def run_agent(user_message, previous_interaction_id = None, verbose = True):
    if previous_interaction_id:
        interaction = client.interactions.create(
            model = MODEL,
            input = user_message,
            tools = TOOL_DEFINITIONS,
            system_instruction = SYSTEM_INSTRUCTION,
        )
    else:
        interaction = client.interactions.create(
            model = MODEL,
            input = user_message,
            tools = TOOL_DEFINITIONS,
            system_instruction = SYSTEM_INSTRUCTION,
        )

    for _ in range(5):
        function_call_steps = [s for s in interaction.steps if s.type == "function_call"]

        if not function_call_steps:
            return interaction.output_text, interaction.id

        results_input = []
        for step in function_call_steps:
            if verbose:
                print(f" [agent is calling tool: {step.name}({step.arguments})]")
            result = execute_tool(step.name, step.arguments)
            results_input.append({
                "type": "function_result",
                "name": step.name,
                "call_id": step.id,
                "result": [{"type": "text", "text": json.dumps(result)}]
            })

        interaction = client.interactions.create(
            model = MODEL,
            input = results_input,
            tools = TOOL_DEFINITIONS,
            previous_interaction_id = interaction.id,
            system_instruction = SYSTEM_INSTRUCTION
        )

    return "I wasn't able to complete this with the allowed steps.", interaction.id

if __name__ == "__main__":
    print("Card support agent. Type 'quit' to exit.\n")
    last_id = None
    while True:
        user_input = input("You:")
        if user_input.strip().lower() == "quit":
            break
        answer, last_id = run_agent(user_input, previous_interaction_id = last_id)
        print(f"\nAgent: {answer}\n")