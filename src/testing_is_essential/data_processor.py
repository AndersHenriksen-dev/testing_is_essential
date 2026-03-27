"""Data processor module demonstrating importance of tests with GitHub Copilot.

This module processes customer and transaction data, demonstrating how tests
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
Customer: TypeAlias = dict
Transaction: TypeAlias = dict


def create_customer(customer_id: int, name: str, email: str, account_balance: float, currency: str = "USD") -> Customer:
    """Create a customer dictionary.

    Args:
        customer_id: Unique customer identifier
        name: Customer's full name
        email: Customer's email address
        account_balance: Current account balance
        currency: Currency code (USD, EUR, GBP, JPY, CAD, AUD)

    Returns:
        Dictionary representing a customer

    Raises:
        ValueError: If currency is not supported

    """
    if currency not in SUPPORTED_CURRENCIES:
        raise ValueError(f"Unsupported currency: {currency}. Supported: {', '.join(sorted(SUPPORTED_CURRENCIES))}")

    return {
        "customer_id": customer_id,
        "name": name,
        "email": email,
        "account_balance": account_balance,
        "currency": currency,
    }


def create_transaction(
    transaction_id: int,
    customer_id: int,
    amount: float,
    description: str,
    is_pending: bool = False,
    currency: str = "USD",
) -> Transaction:
    """Create a transaction dictionary.

    Args:
        transaction_id: Unique transaction identifier
        customer_id: ID of customer involved in transaction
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
        "customer_id": customer_id,
        "amount": amount,
        "description": description,
        "is_pending": is_pending,
        "currency": currency,
    }


def merge_customer_lists(customers_list1: list[Customer], customers_list2: list[Customer]) -> list[Customer]:
    """Merge two customer lists, removing duplicates (keeping first occurrence).

    Args:
        customers_list1: First list of customers
        customers_list2: Second list of customers

    Returns:
        Merged list with no duplicate customer_ids

    Raises:
        ValueError: If customer_id is negative

    """
    merged_customers = {customer["customer_id"]: customer for customer in customers_list1}

    for customer in customers_list2:
        if customer["customer_id"] < 0:
            raise ValueError(f"Invalid customer_id: {customer['customer_id']}")
        if customer["customer_id"] not in merged_customers:
            merged_customers[customer["customer_id"]] = customer

    return list(merged_customers.values())


def process_transactions(
    transactions: list[Transaction],
) -> dict[int, float]:
    """Calculate net transaction amount per customer (excluding pending).

    Args:
        transactions: List of transactions to process

    Returns:
        Dictionary mapping customer_id to net transaction amount

    Note:
        Pending transactions are excluded from calculations.

    """
    customer_totals: dict[int, float] = {}

    for transaction in transactions:
        if not transaction["is_pending"]:
            customer_id = transaction["customer_id"]
            if customer_id not in customer_totals:
                customer_totals[customer_id] = 0
            customer_totals[customer_id] += transaction["amount"]

    return customer_totals


def get_transaction_volume(transactions: list[Transaction], customer_id: int) -> dict:
    """Get total volume of transactions for a customer (excluding pending).

    Args:
        transactions: List of transactions to analyze
        customer_id: ID of customer to analyze

    Returns:
        Dictionary with 'count' (number of non-pending transactions) and 'total' (sum of amounts)

    Note:
        Pending transactions are excluded from the volume calculation.

    """
    volume = {"count": 0, "total": 0.0}

    for transaction in transactions:
        if transaction["customer_id"] == customer_id and not transaction["is_pending"]:
            volume["count"] += 1
            volume["total"] += transaction["amount"]

    return volume


def update_customer_balances(customers: list[Customer], transaction_totals: dict[int, float]) -> list[Customer]:
    """Update customer account balances based on transactions.

    Args:
        customers: List of customers to update
        transaction_totals: Dictionary of customer_id to total transaction amount

    Returns:
        Updated list of customers with new balances

    Raises:
        ValueError: If resulting balance would be negative

    """
    updated_customers = []

    for customer in customers:
        customer_copy = customer.copy()
        if customer_copy["customer_id"] in transaction_totals:
            new_balance = customer_copy["account_balance"] + transaction_totals[customer_copy["customer_id"]]
            if new_balance < 0:
                raise ValueError(
                    f"Customer {customer_copy['customer_id']} insufficient funds. "
                    f"Balance: {customer_copy['account_balance']}, "
                    f"Transactions: {transaction_totals[customer_copy['customer_id']]}"
                )
            customer_copy["account_balance"] = new_balance

        updated_customers.append(customer_copy)

    return updated_customers


def generate_customer_report(customers: list[Customer]) -> dict:
    """Generate a summary report of all customers.

    Args:
        customers: List of customers

    Returns:
        Dictionary containing report statistics

    """
    if not customers:
        return {
            "total_customers": 0,
            "total_balance": 0.0,
            "average_balance": 0.0,
            "highest_balance_customer": None,
            "lowest_balance_customer": None,
        }

    balances = [customer["account_balance"] for customer in customers]
    total_balance = sum(balances)

    highest_customer = max(customers, key=lambda c: c["account_balance"])
    lowest_customer = min(customers, key=lambda c: c["account_balance"])

    return {
        "total_customers": len(customers),
        "total_balance": total_balance,
        "average_balance": total_balance / len(customers),
        "highest_balance_customer": {
            "name": highest_customer["name"],
            "balance": highest_customer["account_balance"],
        },
        "lowest_balance_customer": {
            "name": lowest_customer["name"],
            "balance": lowest_customer["account_balance"],
        },
    }


def filter_active_customers(customers: list[Customer], min_balance: float = 0.0) -> list[Customer]:
    """Filter customers with balance above minimum threshold.

    Args:
        customers: List of customers to filter
        min_balance: Minimum balance threshold

    Returns:
        List of customers with balance >= min_balance

    """
    return [customer for customer in customers if customer["account_balance"] >= min_balance]


def get_customer_by_email(customers: list[Customer], email: str) -> Customer | None:
    """Find a customer by email address.

    Args:
        customers: List of customers to search
        email: Email address to search for

    Returns:
        Customer dictionary if found, None otherwise

    """
    for customer in customers:
        if customer["email"].lower() == email.lower():
            return customer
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


def convert_customer_currency(customer: Customer, to_currency: str) -> Customer:
    """Convert customer's balance to a different currency.

    Args:
        customer: Customer dictionary to convert
        to_currency: Target currency code

    Returns:
        New customer dictionary with converted balance and updated currency

    Raises:
        ValueError: If currency code is not supported

    """
    if to_currency not in SUPPORTED_CURRENCIES:
        raise ValueError(f"Unsupported currency: {to_currency}. Supported: {', '.join(sorted(SUPPORTED_CURRENCIES))}")

    from_currency = customer.get("currency", "USD")

    if from_currency == to_currency:
        return customer.copy()

    converted_balance = convert_currency(customer["account_balance"], from_currency, to_currency)

    customer_copy = customer.copy()
    customer_copy["account_balance"] = converted_balance
    customer_copy["currency"] = to_currency
    return customer_copy


def convert_customers_currency(customers: list[Customer], to_currency: str) -> list[Customer]:
    """Convert all customers' balances to a different currency.

    Args:
        customers: List of customers to convert
        to_currency: Target currency code

    Returns:
        List of customers with converted balances

    Raises:
        ValueError: If currency code is not supported

    """
    if to_currency not in SUPPORTED_CURRENCIES:
        raise ValueError(f"Unsupported currency: {to_currency}. Supported: {', '.join(sorted(SUPPORTED_CURRENCIES))}")

    return [convert_customer_currency(customer, to_currency) for customer in customers]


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


def delete_customer(customers: list[Customer], customer_id: int) -> list[Customer]:
    """Delete a customer from the customer list by customer_id.

    Args:
        customers: List of customers
        customer_id: ID of customer to delete

    Returns:
        New list of customers with the specified customer removed

    Raises:
        ValueError: If customer_id not found in the list

    """
    customer_exists = any(customer["customer_id"] == customer_id for customer in customers)
    if not customer_exists:
        raise ValueError(f"Customer with ID {customer_id} not found")

    return [customer for customer in customers if customer["customer_id"] != customer_id]


def rename_customer(customers: list[Customer], customer_id: int, new_name: str) -> list[Customer]:
    """Rename a customer by updating their name field.

    Args:
        customers: List of customers
        customer_id: ID of customer to rename
        new_name: New name for the customer

    Returns:
        New list of customers with the specified customer renamed

    Raises:
        ValueError: If customer_id not found or new_name is empty

    """
    if not new_name or not new_name.strip():
        raise ValueError("New name cannot be empty")

    updated_customers = []
    customer_found = False

    for customer in customers:
        if customer["customer_id"] == customer_id:
            customer_copy = customer.copy()
            customer_copy["name"] = new_name
            updated_customers.append(customer_copy)
            customer_found = True
        else:
            updated_customers.append(customer)

    if not customer_found:
        raise ValueError(f"Customer with ID {customer_id} not found")

    return updated_customers
