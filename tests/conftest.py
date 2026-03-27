"""Example data fixtures demonstrating realistic test scenarios."""

import pytest

from testing_is_essential.data_processor import create_transaction, create_user


@pytest.fixture
def sample_users_group_a() -> list[dict]:
    """First group of sample users (from database A)."""
    return [
        create_user(1, "Alice Johnson", "alice@example.com", 1000.0),
        create_user(2, "Bob Smith", "bob@example.com", 500.0),
        create_user(3, "Charlie Brown", "charlie@example.com", 750.0),
    ]


@pytest.fixture
def sample_users_group_b() -> list[dict]:
    """Second group of sample users (from database B) - some overlap with Group A."""
    return [
        create_user(2, "Bob UPDATED", "bob_new@example.com", 600.0),  # Duplicate ID
        create_user(4, "Diana Prince", "diana@example.com", 2000.0),
        create_user(5, "Eve Wilson", "eve@example.com", 300.0),
    ]


@pytest.fixture
def sample_transactions() -> list[dict]:
    """Sample transactions for testing."""
    return [
        create_transaction(101, 1, 100.0, "Deposit", is_pending=False),
        create_transaction(102, 1, -50.0, "Withdrawal", is_pending=False),
        create_transaction(103, 2, 200.0, "Transfer", is_pending=True),  # Pending
        create_transaction(104, 3, -150.0, "Payment", is_pending=False),
        create_transaction(105, 4, 500.0, "Deposit", is_pending=False),
        create_transaction(106, 1, -25.0, "Fee", is_pending=False),
    ]


@pytest.fixture
def merged_users(sample_users_group_a, sample_users_group_b) -> list[dict]:
    """Users after merging group A and B."""
    from testing_is_essential.data_processor import merge_user_lists

    return merge_user_lists(sample_users_group_a, sample_users_group_b)


@pytest.fixture
def transaction_totals(sample_transactions) -> dict[int, float]:
    """Transaction totals calculated from sample transactions."""
    from testing_is_essential.data_processor import process_transactions

    return process_transactions(sample_transactions)


@pytest.fixture
def sample_users_multi_currency() -> list[dict]:
    """Sample users with different currencies."""
    return [
        create_user(1, "Alice USD", "alice@example.com", 1000.0, "USD"),
        create_user(2, "Bob EUR", "bob@example.com", 500.0, "EUR"),
        create_user(3, "Charlie GBP", "charlie@example.com", 750.0, "GBP"),
        create_user(4, "Diana JPY", "diana@example.com", 100000.0, "JPY"),
    ]


@pytest.fixture
def sample_transactions_multi_currency() -> list[dict]:
    """Sample transactions with different currencies."""
    return [
        create_transaction(101, 1, 100.0, "Deposit USD", currency="USD"),
        create_transaction(102, 2, 50.0, "Deposit EUR", currency="EUR"),
        create_transaction(103, 3, 75.0, "Deposit GBP", currency="GBP"),
        create_transaction(104, 4, 10000.0, "Deposit JPY", currency="JPY"),
        create_transaction(105, 1, -25.0, "Fee USD", currency="USD"),
    ]
