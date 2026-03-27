"""Unit tests for data_processor module - demonstrating why tests matter with Copilot.

These tests catch subtle bugs that might be introduced by AI-generated code.
Without tests, these bugs could go unnoticed until they cause problems in production.
"""

import pytest

from testing_is_essential.data_processor import (
    create_transaction,
    create_user,
    filter_active_users,
    generate_user_report,
    get_user_by_email,
    merge_user_lists,
    process_transactions,
    update_user_balances,
)


class TestMergeUserLists:
    """Tests for merge_user_lists function."""

    def test_merge_two_non_overlapping_lists(self, sample_users_group_a, sample_users_group_b):
        """Test merging two user lists with no overlapping IDs."""
        result = merge_user_lists(sample_users_group_a[:2], sample_users_group_b[1:])
        assert len(result) == 4, "Should have 4 unique users"

    def test_merge_keeps_first_occurrence_on_duplicate(self, sample_users_group_a, sample_users_group_b):
        """Test that duplicate user IDs keep the first occurrence - CRITICAL TEST.

        Without this test, Copilot might generate code that overwrites with the second user,
        causing data loss.
        """
        result = merge_user_lists(sample_users_group_a, sample_users_group_b)
        # User ID 2 appears in both, should keep Alice's version (group_a)
        bob = next(u for u in result if u["user_id"] == 2)
        assert bob["name"] == "Bob Smith", "Should keep first occurrence's data"
        assert bob["email"] == "bob@example.com", "Should keep first occurrence's email"
        assert bob["account_balance"] == 500.0, "Should keep first occurrence's balance"

    def test_merge_empty_list_with_users(self, sample_users_group_a):
        """Test merging with empty list."""
        result = merge_user_lists([], sample_users_group_a)
        assert len(result) == len(sample_users_group_a)

    def test_merge_both_empty_lists(self):
        """Test merging two empty lists."""
        result = merge_user_lists([], [])
        assert len(result) == 0

    def test_merge_negative_user_id_raises_error(self, sample_users_group_a):
        """Test that negative user IDs raise ValueError - GUARDS AGAINST BAD DATA."""
        bad_user = create_user(-1, "Bad", "bad@example.com", 0.0)
        with pytest.raises(ValueError, match="Invalid user_id"):
            merge_user_lists(sample_users_group_a, [bad_user])


class TestProcessTransactions:
    """Tests for process_transactions function."""

    def test_process_transactions_basic(self, sample_transactions):
        """Test basic transaction processing."""
        result = process_transactions(sample_transactions)
        # User 1: 100 - 50 - 25 = 25
        assert result[1] == 25.0, "User 1 should have 25 net transactions"
        # User 2: pending transaction ignored, so no entry or 0
        assert result.get(2, 0) == 0.0, "User 2 pending transaction should be ignored"
        # User 3: -150
        assert result[3] == -150.0, "User 3 should have -150"

    def test_process_excludes_pending_transactions(self):
        """Test that pending transactions are NOT included in calculations.

        Without this test, Copilot might include them, causing incorrect totals.
        """
        transactions = [
            create_transaction(101, 1, 100.0, "Deposit", is_pending=False),
            create_transaction(102, 1, 50.0, "Pending deposit", is_pending=True),
        ]
        result = process_transactions(transactions)
        assert result[1] == 100.0, "Should NOT include pending transaction"

    def test_process_empty_transactions(self):
        """Test processing empty transaction list."""
        result = process_transactions([])
        assert len(result) == 0

    def test_process_all_pending_transactions(self):
        """Test when all transactions are pending - should return empty dict."""
        transactions = [
            create_transaction(101, 1, 100.0, "Pending", is_pending=True),
            create_transaction(102, 2, 50.0, "Pending", is_pending=True),
        ]
        result = process_transactions(transactions)
        assert len(result) == 0, "All pending should result in empty dict"

    def test_process_negative_amounts(self):
        """Test that negative amounts are handled correctly."""
        transactions = [
            create_transaction(101, 1, -100.0, "Withdrawal", is_pending=False),
            create_transaction(102, 1, -50.0, "Fee", is_pending=False),
        ]
        result = process_transactions(transactions)
        assert result[1] == -150.0, "Negative total should be calculated correctly"


class TestUpdateUserBalances:
    """Tests for update_user_balances function."""

    def test_update_balances_with_positive_transactions(self, merged_users, transaction_totals):
        """Test updating balances with positive transaction totals."""
        updated = update_user_balances(merged_users, transaction_totals)
        # User 1 started with 1000, had +25 transactions
        user_1 = next(u for u in updated if u["user_id"] == 1)
        assert user_1["account_balance"] == 1025.0, "User 1 should have 1025"

    def test_update_balances_insufficient_funds_raises_error(self, sample_users_group_a):
        """Test that overdraft is prevented - CRITICAL SAFETY CHECK.

        Without this test, Copilot might not validate negative balances.
        """
        transaction_totals = {1: -2000.0}  # More than Alice's balance
        with pytest.raises(ValueError, match="insufficient funds"):
            update_user_balances(sample_users_group_a, transaction_totals)

    def test_update_balances_exact_zero_allowed(self, sample_users_group_a):
        """Test that balance of exactly 0 is allowed."""
        transaction_totals = {1: -1000.0}  # Exactly empties the account
        updated = update_user_balances(sample_users_group_a, transaction_totals)
        user_1 = next(u for u in updated if u["user_id"] == 1)
        assert user_1["account_balance"] == 0.0, "Balance of 0 should be allowed"

    def test_update_no_transactions_for_user(self, sample_users_group_a):
        """Test updating when user has no transactions."""
        transaction_totals = {999: 100.0}  # User that doesn't exist in list
        updated = update_user_balances(sample_users_group_a, transaction_totals)
        user_1 = next(u for u in updated if u["user_id"] == 1)
        assert user_1["account_balance"] == 1000.0, "Balance should be unchanged"

    def test_update_returns_list_of_correct_length(self, sample_users_group_a):
        """Test that updated list has same length as original."""
        transaction_totals = {1: 100.0}
        updated = update_user_balances(sample_users_group_a, transaction_totals)
        assert len(updated) == len(sample_users_group_a)


class TestGenerateUserReport:
    """Tests for generate_user_report function."""

    def test_generate_report_basic(self, merged_users):
        """Test basic report generation."""
        report = generate_user_report(merged_users)
        assert report["total_users"] == 5
        assert report["total_balance"] > 0

    def test_generate_report_average_balance(self, merged_users):
        """Test that average balance is calculated correctly.

        Without this test, Copilot might calculate average incorrectly (e.g., missing division).
        """
        report = generate_user_report(merged_users)
        expected_avg = report["total_balance"] / report["total_users"]
        assert report["average_balance"] == expected_avg

    def test_generate_report_empty_list(self):
        """Test report with empty user list."""
        report = generate_user_report([])
        assert report["total_users"] == 0
        assert report["average_balance"] == 0.0
        assert report["highest_balance_user"] is None

    def test_generate_report_single_user(self):
        """Test report with single user."""
        users = [create_user(1, "Alice", "alice@example.com", 500.0)]
        report = generate_user_report(users)
        assert report["total_users"] == 1
        assert report["average_balance"] == 500.0
        assert report["highest_balance_user"]["name"] == "Alice"
        assert report["lowest_balance_user"]["name"] == "Alice"

    def test_generate_report_identifies_highest_correctly(self):
        """Test that highest balance user is identified correctly."""
        users = [
            create_user(1, "Alice", "alice@example.com", 100.0),
            create_user(2, "Bob", "bob@example.com", 500.0),
            create_user(3, "Charlie", "charlie@example.com", 250.0),
        ]
        report = generate_user_report(users)
        assert report["highest_balance_user"]["name"] == "Bob"
        assert report["highest_balance_user"]["balance"] == 500.0


class TestFilterActiveUsers:
    """Tests for filter_active_users function."""

    def test_filter_with_default_threshold(self, merged_users):
        """Test filtering with default threshold (0)."""
        result = filter_active_users(merged_users)
        assert len(result) == len(merged_users), "All users should be active (>= 0)"

    def test_filter_with_custom_threshold(self, merged_users):
        """Test filtering with custom threshold."""
        result = filter_active_users(merged_users, min_balance=500.0)
        for user in result:
            assert user["account_balance"] >= 500.0

    def test_filter_excludes_below_threshold(self):
        """Test that users below threshold are excluded."""
        users = [
            create_user(1, "Alice", "alice@example.com", 100.0),
            create_user(2, "Bob", "bob@example.com", 500.0),
            create_user(3, "Charlie", "charlie@example.com", 1000.0),
        ]
        result = filter_active_users(users, min_balance=400.0)
        assert len(result) == 2, "Should have 2 users with balance >= 400"

    def test_filter_empty_list(self):
        """Test filtering empty list."""
        result = filter_active_users([])
        assert len(result) == 0


class TestGetUserByEmail:
    """Tests for get_user_by_email function."""

    def test_find_user_by_email(self, sample_users_group_a):
        """Test finding user by exact email."""
        result = get_user_by_email(sample_users_group_a, "alice@example.com")
        assert result is not None
        assert result["name"] == "Alice Johnson"

    def test_email_search_is_case_insensitive(self, sample_users_group_a):
        """Test that email search is case-insensitive.

        Without this test, Copilot might do case-sensitive comparison incorrectly.
        """
        result = get_user_by_email(sample_users_group_a, "ALICE@EXAMPLE.COM")
        assert result is not None, "Should find user with uppercase email"

    def test_user_not_found_returns_none(self, sample_users_group_a):
        """Test that None is returned when user not found."""
        result = get_user_by_email(sample_users_group_a, "nonexistent@example.com")
        assert result is None

    def test_empty_user_list(self):
        """Test searching empty user list."""
        result = get_user_by_email([], "test@example.com")
        assert result is None
