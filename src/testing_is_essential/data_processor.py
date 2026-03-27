"""Data processor module demonstrating importance of tests with GitHub Copilot.

This module processes user and transaction data, demonstrating how tests
catch bugs that Copilot-generated code might introduce.
"""

from typing import TypeAlias

# Type aliases for clarity
User: TypeAlias = dict
Transaction: TypeAlias = dict


def create_user(user_id: int, name: str, email: str, account_balance: float) -> User:
    """Create a user dictionary.

    Args:
        user_id: Unique user identifier
        name: User's full name
        email: User's email address
        account_balance: Current account balance

    Returns:
        Dictionary representing a user

    """
    return {
        "user_id": user_id,
        "name": name,
        "email": email,
        "account_balance": account_balance,
    }


def create_transaction(
    transaction_id: int,
    user_id: int,
    amount: float,
    description: str,
    is_pending: bool = False,
) -> Transaction:
    """Create a transaction dictionary.

    Args:
        transaction_id: Unique transaction identifier
        user_id: ID of user involved in transaction
        amount: Transaction amount (positive or negative)
        description: Transaction description
        is_pending: Whether transaction is still pending

    Returns:
        Dictionary representing a transaction

    """
    return {
        "transaction_id": transaction_id,
        "user_id": user_id,
        "amount": amount,
        "description": description,
        "is_pending": is_pending,
    }


def merge_user_lists(users_list1: list[User], users_list2: list[User]) -> list[User]:
    """Merge two user lists, removing duplicates (keeping first occurrence).

    Args:
        users_list1: First list of users
        users_list2: Second list of users

    Returns:
        Merged list with no duplicate user_ids

    Raises:
        ValueError: If user_id is negative

    """
    merged_users = {user["user_id"]: user for user in users_list1}

    for user in users_list2:
        if user["user_id"] < 0:
            raise ValueError(f"Invalid user_id: {user['user_id']}")
        if user["user_id"] not in merged_users:
            merged_users[user["user_id"]] = user

    return list(merged_users.values())


def process_transactions(
    transactions: list[Transaction],
) -> dict[int, float]:
    """Calculate net transaction amount per user (excluding pending).

    Args:
        transactions: List of transactions to process

    Returns:
        Dictionary mapping user_id to net transaction amount

    Note:
        Pending transactions are excluded from calculations.

    """
    user_totals: dict[int, float] = {}

    for transaction in transactions:
        if not transaction["is_pending"]:
            user_id = transaction["user_id"]
            if user_id not in user_totals:
                user_totals[user_id] = 0
            user_totals[user_id] += transaction["amount"]

    return user_totals


def update_user_balances(users: list[User], transaction_totals: dict[int, float]) -> list[User]:
    """Update user account balances based on transactions.

    Args:
        users: List of users to update
        transaction_totals: Dictionary of user_id to total transaction amount

    Returns:
        Updated list of users with new balances

    Raises:
        ValueError: If resulting balance would be negative

    """
    updated_users = []

    for user in users:
        user_copy = user.copy()
        if user_copy["user_id"] in transaction_totals:
            new_balance = user_copy["account_balance"] + transaction_totals[user_copy["user_id"]]
            if new_balance < 0:
                raise ValueError(
                    f"User {user_copy['user_id']} insufficient funds. "
                    f"Balance: {user_copy['account_balance']}, "
                    f"Transactions: {transaction_totals[user_copy['user_id']]}"
                )
            user_copy["account_balance"] = new_balance

        updated_users.append(user_copy)

    return updated_users


def generate_user_report(users: list[User]) -> dict:
    """Generate a summary report of all users.

    Args:
        users: List of users

    Returns:
        Dictionary containing report statistics

    """
    if not users:
        return {
            "total_users": 0,
            "total_balance": 0.0,
            "average_balance": 0.0,
            "highest_balance_user": None,
            "lowest_balance_user": None,
        }

    balances = [user["account_balance"] for user in users]
    total_balance = sum(balances)

    highest_user = max(users, key=lambda u: u["account_balance"])
    lowest_user = min(users, key=lambda u: u["account_balance"])

    return {
        "total_users": len(users),
        "total_balance": total_balance,
        "average_balance": total_balance / len(users),
        "highest_balance_user": {
            "name": highest_user["name"],
            "balance": highest_user["account_balance"],
        },
        "lowest_balance_user": {
            "name": lowest_user["name"],
            "balance": lowest_user["account_balance"],
        },
    }


def filter_active_users(users: list[User], min_balance: float = 0.0) -> list[User]:
    """Filter users with balance above minimum threshold.

    Args:
        users: List of users to filter
        min_balance: Minimum balance threshold

    Returns:
        List of users with balance >= min_balance

    """
    return [user for user in users if user["account_balance"] >= min_balance]


def get_user_by_email(users: list[User], email: str) -> User | None:
    """Find a user by email address.

    Args:
        users: List of users to search
        email: Email address to search for

    Returns:
        User dictionary if found, None otherwise

    """
    for user in users:
        if user["email"].lower() == email.lower():
            return user
    return None
