"""Data processor module demonstrating importance of tests with GitHub Copilot.

This module processes user and transaction data, demonstrating how tests
catch bugs that Copilot-generated code might introduce.
"""

from typing import TypeAlias

# Supported currencies
SUPPORTED_CURRENCIES = {"USD", "EUR", "GBP", "JPY", "CAD", "AUD"}

# Currency conversion rates (relative to USD)
# In real applications, these would come from a live API
EXCHANGE_RATES = {
    "USD": 1.0,
    "EUR": 0.92,
    "GBP": 0.79,
    "JPY": 149.50,
    "CAD": 1.36,
    "AUD": 1.54,
}

# Type aliases for clarity
User: TypeAlias = dict
Transaction: TypeAlias = dict


def create_user(user_id: int, name: str, email: str, account_balance: float, currency: str = "USD") -> User:
    """Create a user dictionary.

    Args:
        user_id: Unique user identifier
        name: User's full name
        email: User's email address
        account_balance: Current account balance
        currency: Currency code (USD, EUR, GBP, JPY, CAD, AUD)

    Returns:
        Dictionary representing a user

    Raises:
        ValueError: If currency is not supported

    """
    if currency not in SUPPORTED_CURRENCIES:
        raise ValueError(f"Unsupported currency: {currency}. Supported: {', '.join(sorted(SUPPORTED_CURRENCIES))}")

    return {
        "user_id": user_id,
        "name": name,
        "email": email,
        "account_balance": account_balance,
        "currency": currency,
    }


def create_transaction(
    transaction_id: int,
    user_id: int,
    amount: float,
    description: str,
    is_pending: bool = False,
    currency: str = "USD",
) -> Transaction:
    """Create a transaction dictionary.

    Args:
        transaction_id: Unique transaction identifier
        user_id: ID of user involved in transaction
        amount: Transaction amount (positive or negative)
        description: Transaction description
        is_pending: Whether transaction is still pending
        currency: Currency code (USD, EUR, GBP, JPY, CAD, AUD)

    Returns:
        Dictionary representing a transaction

    Raises:
        ValueError: If currency is not supported

    """
    if currency not in SUPPORTED_CURRENCIES:
        raise ValueError(f"Unsupported currency: {currency}. Supported: {', '.join(sorted(SUPPORTED_CURRENCIES))}")

    return {
        "transaction_id": transaction_id,
        "user_id": user_id,
        "amount": amount,
        "description": description,
        "is_pending": is_pending,
        "currency": currency,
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


def convert_currency(amount: float, from_currency: str, to_currency: str) -> float:
    """Convert amount from one currency to another.

    Args:
        amount: Amount to convert
        from_currency: Source currency code
        to_currency: Target currency code

    Returns:
        Converted amount rounded to 2 decimal places

    Raises:
        ValueError: If currency code is not supported

    """
    if from_currency not in EXCHANGE_RATES:
        raise ValueError(f"Unsupported currency: {from_currency}. Supported: {', '.join(sorted(SUPPORTED_CURRENCIES))}")
    if to_currency not in EXCHANGE_RATES:
        raise ValueError(f"Unsupported currency: {to_currency}. Supported: {', '.join(sorted(SUPPORTED_CURRENCIES))}")

    # Convert to USD first, then to target currency
    amount_in_usd = amount / EXCHANGE_RATES[from_currency]
    converted_amount = amount_in_usd * EXCHANGE_RATES[to_currency]

    return round(converted_amount, 2)


def convert_user_currency(user: User, to_currency: str) -> User:
    """Convert user's balance to a different currency.

    Args:
        user: User dictionary to convert
        to_currency: Target currency code

    Returns:
        New user dictionary with converted balance and updated currency

    Raises:
        ValueError: If currency code is not supported

    """
    if to_currency not in SUPPORTED_CURRENCIES:
        raise ValueError(f"Unsupported currency: {to_currency}. Supported: {', '.join(sorted(SUPPORTED_CURRENCIES))}")

    from_currency = user.get("currency", "USD")

    if from_currency == to_currency:
        return user.copy()

    converted_balance = convert_currency(user["account_balance"], from_currency, to_currency)

    user_copy = user.copy()
    user_copy["account_balance"] = converted_balance
    user_copy["currency"] = to_currency
    return user_copy


def convert_users_currency(users: list[User], to_currency: str) -> list[User]:
    """Convert all users' balances to a different currency.

    Args:
        users: List of users to convert
        to_currency: Target currency code

    Returns:
        List of users with converted balances

    Raises:
        ValueError: If currency code is not supported

    """
    if to_currency not in SUPPORTED_CURRENCIES:
        raise ValueError(f"Unsupported currency: {to_currency}. Supported: {', '.join(sorted(SUPPORTED_CURRENCIES))}")

    return [convert_user_currency(user, to_currency) for user in users]


def convert_transaction_currency(transaction: Transaction, to_currency: str) -> Transaction:
    """Convert transaction amount to a different currency.

    Args:
        transaction: Transaction dictionary to convert
        to_currency: Target currency code

    Returns:
        New transaction dictionary with converted amount and updated currency

    Raises:
        ValueError: If currency code is not supported

    """
    if to_currency not in SUPPORTED_CURRENCIES:
        raise ValueError(f"Unsupported currency: {to_currency}. Supported: {', '.join(sorted(SUPPORTED_CURRENCIES))}")

    from_currency = transaction.get("currency", "USD")

    if from_currency == to_currency:
        return transaction.copy()

    converted_amount = convert_currency(transaction["amount"], from_currency, to_currency)

    transaction_copy = transaction.copy()
    transaction_copy["amount"] = converted_amount
    transaction_copy["currency"] = to_currency
    return transaction_copy


def delete_user(users: list[User], user_id: int) -> list[User]:
    """Delete a user from the user list by user_id.

    Args:
        users: List of users
        user_id: ID of user to delete

    Returns:
        New list of users with the specified user removed

    Raises:
        ValueError: If user_id not found in the list

    """
    user_exists = any(user["user_id"] == user_id for user in users)
    if not user_exists:
        raise ValueError(f"User with ID {user_id} not found")

    return [user for user in users if user["user_id"] != user_id]


def rename_user(users: list[User], user_id: int, new_name: str) -> list[User]:
    """Rename a user by updating their name field.

    Args:
        users: List of users
        user_id: ID of user to rename
        new_name: New name for the user

    Returns:
        New list of users with the specified user renamed

    Raises:
        ValueError: If user_id not found or new_name is empty

    """
    if not new_name or not new_name.strip():
        raise ValueError("New name cannot be empty")

    updated_users = []
    user_found = False

    for user in users:
        if user["user_id"] == user_id:
            user_copy = user.copy()
            user_copy["name"] = new_name
            updated_users.append(user_copy)
            user_found = True
        else:
            updated_users.append(user)

    if not user_found:
        raise ValueError(f"User with ID {user_id} not found")

    return updated_users
