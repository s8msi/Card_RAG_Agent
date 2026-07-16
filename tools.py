import json
import os

ACCOUNTS_FILE = os.path.join(os.path.dirname(__file__), "mock_accounts.json")

with open(ACCOUNTS_FILE, "r", encoding = "utf-8") as f:
    ACCOUNTS = json.load(f)

def check_account_balance(account_id: str) -> dict:
    account = ACCOUNTS.get(account_id)
    if not account:
        return{"error": f"No account found with ID {account_id}"}
    return {
        "account_id": account_id,
        "current_balance": account["current_balance"],
        "credit_limit": account["credit_limit"],
        "available_credit": account["available_credit"],
        "minimum_payment": account["minimum_payment"],
        "payment_due_date": account["payment_due_date"]
    }

def get_recent_transactions(account_id: str, limit: int = 5) -> dict:
    account = ACCOUNTS.get(account_id)
    if not account:
        return{"error": f"No account found with ID {account_id}"}
    transactions = account["recent_transactions"][:limit]
    return {
        "account_id": account_id,
        "transaction_count": len(transactions),
        "transactions": transactions
    }

AVAILABLE_TOOLS = {
    "check_account_balance": check_account_balance,
    "get_recent_transactions": get_recent_transactions
}

if __name__ == "__main__":
    print(check_account_balance("ACC1001"))
    print(get_recent_transactions("ACC1001", limit = 3))