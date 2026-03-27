"""Unit tests for data_processor module - demonstrating why tests matter with Copilot.

These tests catch subtle bugs that might be introduced by AI-generated code.
Without tests, these bugs could go unnoticed until they cause problems in production.
"""

import pytest

from testing_is_essential.data_processor import (
    create_customer,
    create_transaction,
    delete_customer,
    filter_active_customers,
    generate_customer_report,
    get_customer_by_email,
    get_transaction_volume,
    merge_customer_lists,
    process_transactions,
    rename_customer,
    update_customer_balances,
)


class TestMergeCustomerLists:
    """Tests for merge_customer_lists function."""

    def test_merge_two_non_overlapping_lists(self, sample_customers_group_a, sample_customers_group_b):
        """Test merging two customer lists with no overlapping IDs."""
        result = merge_customer_lists(sample_customers_group_a[:2], sample_customers_group_b[1:])
        assert len(result) == 4, "Should have 4 unique customers"

    def test_merge_keeps_first_occurrence_on_duplicate(self, sample_customers_group_a, sample_customers_group_b):
        """Test that duplicate customer IDs keep the first occurrence - CRITICAL TEST.

        Without this test, Copilot might generate code that overwrites with the second customer,
        causing data loss.
        """
        result = merge_customer_lists(sample_customers_group_a, sample_customers_group_b)
        # Customer ID 2 appears in both, should keep Bob's version (group_a)
        bob = next(c for c in result if c["customer_id"] == 2)
        assert bob["name"] == "Bob Smith", "Should keep first occurrence's data"
        assert bob["email"] == "bob@example.com", "Should keep first occurrence's email"
        assert bob["account_balance"] == 500.0, "Should keep first occurrence's balance"

    def test_merge_empty_list_with_customers(self, sample_customers_group_a):
        """Test merging with empty list."""
        result = merge_customer_lists([], sample_customers_group_a)
        assert len(result) == len(sample_customers_group_a)

    def test_merge_both_empty_lists(self):
        """Test merging two empty lists."""
        result = merge_customer_lists([], [])
        assert len(result) == 0

    def test_merge_negative_customer_id_raises_error(self, sample_customers_group_a):
        """Test that negative customer IDs raise ValueError - GUARDS AGAINST BAD DATA."""
        bad_customer = create_customer(-1, "Bad", "bad@example.com", 0.0)
        with pytest.raises(ValueError, match="Invalid customer_id"):
            merge_customer_lists(sample_customers_group_a, [bad_customer])


class TestProcessTransactions:
    """Tests for process_transactions function."""

    def test_process_transactions_basic(self, sample_transactions):
        """Test basic transaction processing."""
        result = process_transactions(sample_transactions)
        # User 1: 100 - 50 - 25 = 25
        assert result[1] == 25.0, "User 1 should have 25 net transactions"
        # Customer 2: pending transaction ignored, so no entry or 0
        assert result.get(2, 0) == 0.0, "Customer 2 pending transaction should be ignored"
        # Customer 3: -150
        assert result[3] == -150.0, "Customer 3 should have -150"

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


class TestUpdateCustomerBalances:
    """Tests for update_customer_balances function."""

    def test_update_balances_with_positive_transactions(self, merged_customers, transaction_totals):
        """Test updating balances with positive transaction totals."""
        updated = update_customer_balances(merged_customers, transaction_totals)
        # Customer 1 started with 1000, had +25 transactions
        customer_1 = next(c for c in updated if c["customer_id"] == 1)
        assert customer_1["account_balance"] == 1025.0, "Customer 1 should have 1025"

    def test_update_balances_insufficient_funds_raises_error(self, sample_customers_group_a):
        """Test that overdraft is prevented - CRITICAL SAFETY CHECK.

        Without this test, Copilot might not validate negative balances.
        """
        transaction_totals = {1: -2000.0}  # More than Alice's balance
        with pytest.raises(ValueError, match="insufficient funds"):
            update_customer_balances(sample_customers_group_a, transaction_totals)

    def test_update_balances_exact_zero_allowed(self, sample_customers_group_a):
        """Test that balance of exactly 0 is allowed."""
        transaction_totals = {1: -1000.0}  # Exactly empties the account
        updated = update_customer_balances(sample_customers_group_a, transaction_totals)
        customer_1 = next(c for c in updated if c["customer_id"] == 1)
        assert customer_1["account_balance"] == 0.0, "Balance of 0 should be allowed"

    def test_update_no_transactions_for_user(self, sample_customers_group_a):
        """Test updating when customer has no transactions."""
        transaction_totals = {999: 100.0}  # Customer that doesn't exist in list
        updated = update_customer_balances(sample_customers_group_a, transaction_totals)
        customer_1 = next(c for c in updated if c["customer_id"] == 1)
        assert customer_1["account_balance"] == 1000.0, "Balance should be unchanged"

    def test_update_returns_list_of_correct_length(self, sample_customers_group_a):
        """Test that updated list has same length as original."""
        transaction_totals = {1: 100.0}
        updated = update_customer_balances(sample_customers_group_a, transaction_totals)
        assert len(updated) == len(sample_customers_group_a)


class TestGenerateCustomerReport:
    """Tests for generate_user_report function."""

    def test_generate_report_basic(self, merged_customers):
        """Test basic report generation."""
        report = generate_customer_report(merged_customers)
        assert report["total_customers"] == 5
        assert report["total_balance"] > 0

    def test_generate_report_average_balance(self, merged_customers):
        """Test that average balance is calculated correctly.

        Without this test, Copilot might calculate average incorrectly (e.g., missing division).
        """
        report = generate_customer_report(merged_customers)
        expected_avg = report["total_balance"] / report["total_customers"]
        assert report["average_balance"] == expected_avg

    def test_generate_report_empty_list(self):
        """Test report with empty user list."""
        report = generate_customer_report([])
        assert report["total_customers"] == 0
        assert report["average_balance"] == 0.0
        assert report["highest_balance_customer"] is None

    def test_generate_report_single_user(self):
        """Test report with single user."""
        users = [create_customer(1, "Alice", "alice@example.com", 500.0)]
        report = generate_customer_report(users)
        assert report["total_customers"] == 1
        assert report["average_balance"] == 500.0
        assert report["highest_balance_customer"]["name"] == "Alice"
        assert report["lowest_balance_customer"]["name"] == "Alice"

    def test_generate_report_identifies_highest_correctly(self):
        """Test that highest balance user is identified correctly."""
        users = [
            create_customer(1, "Alice", "alice@example.com", 100.0),
            create_customer(2, "Bob", "bob@example.com", 500.0),
            create_customer(3, "Charlie", "charlie@example.com", 250.0),
        ]
        report = generate_customer_report(users)
        assert report["highest_balance_customer"]["name"] == "Bob"
        assert report["highest_balance_customer"]["balance"] == 500.0


class TestFilterActiveCustomers:
    """Tests for filter_active_users function."""

    def test_filter_with_default_threshold(self, merged_customers):
        """Test filtering with default threshold (0)."""
        result = filter_active_customers(merged_customers)
        assert len(result) == len(merged_customers), "All users should be active (>= 0)"

    def test_filter_with_custom_threshold(self, merged_customers):
        """Test filtering with custom threshold."""
        result = filter_active_customers(merged_customers, min_balance=500.0)
        for user in result:
            assert user["account_balance"] >= 500.0

    def test_filter_excludes_below_threshold(self):
        """Test that users below threshold are excluded."""
        users = [
            create_customer(1, "Alice", "alice@example.com", 100.0),
            create_customer(2, "Bob", "bob@example.com", 500.0),
            create_customer(3, "Charlie", "charlie@example.com", 1000.0),
        ]
        result = filter_active_customers(users, min_balance=400.0)
        assert len(result) == 2, "Should have 2 users with balance >= 400"

    def test_filter_empty_list(self):
        """Test filtering empty list."""
        result = filter_active_customers([])
        assert len(result) == 0


class TestGetCustomerByEmail:
    """Tests for get_user_by_email function."""

    def test_find_user_by_email(self, sample_users_group_a):
        """Test finding user by exact email."""
        result = get_customer_by_email(sample_users_group_a, "alice@example.com")
        assert result is not None
        assert result["name"] == "Alice Johnson"

    def test_email_search_is_case_insensitive(self, sample_users_group_a):
        """Test that email search is case-insensitive.

        Without this test, Copilot might do case-sensitive comparison incorrectly.
        """
        result = get_customer_by_email(sample_users_group_a, "ALICE@EXAMPLE.COM")
        assert result is not None, "Should find user with uppercase email"

    def test_user_not_found_returns_none(self, sample_users_group_a):
        """Test that None is returned when user not found."""
        result = get_customer_by_email(sample_users_group_a, "nonexistent@example.com")
        assert result is None

    def test_empty_user_list(self):
        """Test searching empty user list."""
        result = get_customer_by_email([], "test@example.com")
        assert result is None


class TestDeleteCustomer:
    """Tests for delete_user function."""

    def test_delete_user_basic(self, sample_users_group_a):
        """Test basic user deletion."""
        result = delete_customer(sample_users_group_a, 2)
        assert len(result) == len(sample_users_group_a) - 1
        assert not any(c["customer_id"] == 2 for c in result), "Customer 2 should not be in result"

    def test_delete_user_preserves_other_users(self, sample_users_group_a):
        """Test that deletion preserves other users.

        Without this test, Copilot might accidentally delete multiple users or modify data.
        """
        result = delete_customer(sample_users_group_a, 1)
        assert any(c["customer_id"] == 2 for c in result), "Customer 2 should still exist"
        assert any(c["customer_id"] == 3 for c in result), "Customer 3 should still exist"
        user_2 = next(c for c in result if c["customer_id"] == 2)
        assert user_2["name"] == "Bob Smith", "Customer 2 data should be unchanged"

    def test_delete_user_not_found_raises_error(self, sample_users_group_a):
        """Test that deleting non-existent user raises ValueError."""
        with pytest.raises(ValueError, match="Customer with ID 999 not found"):
            delete_customer(sample_users_group_a, 999)

    def test_delete_user_from_empty_list(self):
        """Test that deleting from empty list raises error."""
        with pytest.raises(ValueError, match="Customer with ID"):
            delete_customer([], 1)

    def test_delete_all_users_sequentially(self):
        """Test deleting all users one by one."""
        users = [
            create_customer(1, "Alice", "alice@example.com", 1000.0),
            create_customer(2, "Bob", "bob@example.com", 500.0),
            create_customer(3, "Charlie", "charlie@example.com", 750.0),
        ]
        result = delete_customer(users, 1)
        assert len(result) == 2
        result = delete_customer(result, 2)
        assert len(result) == 1
        result = delete_customer(result, 3)
        assert len(result) == 0

    def test_delete_returns_new_list(self, sample_users_group_a):
        """Test that delete returns a new list (doesn't modify original)."""
        original_len = len(sample_users_group_a)
        result = delete_customer(sample_users_group_a, 1)
        assert len(sample_users_group_a) == original_len, "Original list should not be modified"
        assert len(result) == original_len - 1, "Result should have one fewer user"

    def test_delete_user_first_in_list(self, sample_users_group_a):
        """Test deleting the first user in the list."""
        result = delete_customer(sample_users_group_a, 1)
        assert all(c["customer_id"] != 1 for c in result)
        assert len(result) == 2

    def test_delete_user_last_in_list(self, sample_users_group_a):
        """Test deleting the last user in the list."""
        result = delete_customer(sample_users_group_a, 3)
        assert all(c["customer_id"] != 3 for c in result)
        assert len(result) == 2


class TestRenameCustomer:
    """Tests for rename_user function."""

    def test_rename_user_basic(self, sample_users_group_a):
        """Test basic user rename."""
        result = rename_customer(sample_users_group_a, 1, "Alice Wonder")
        renamed_user = next(c for c in result if c["customer_id"] == 1)
        assert renamed_user["name"] == "Alice Wonder"

    def test_rename_user_preserves_other_fields(self, sample_users_group_a):
        """Test that rename preserves all other user fields.

        Without this test, Copilot might accidentally clear other fields.
        """
        result = rename_customer(sample_users_group_a, 1, "Alice Wonder")
        renamed_user = next(c for c in result if c["customer_id"] == 1)
        assert renamed_user["email"] == "alice@example.com"
        assert renamed_user["account_balance"] == 1000.0
        assert renamed_user["currency"] == "USD"

    def test_rename_user_preserves_other_users(self, sample_users_group_a):
        """Test that rename doesn't affect other users."""
        result = rename_customer(sample_users_group_a, 1, "Alice Wonder")
        bob = next(c for c in result if c["customer_id"] == 2)
        charlie = next(c for c in result if c["customer_id"] == 3)
        assert bob["name"] == "Bob Smith", "Customer 2 should be unchanged"
        assert charlie["name"] == "Charlie Brown", "Customer 3 should be unchanged"

    def test_rename_user_not_found_raises_error(self, sample_users_group_a):
        """Test that renaming non-existent user raises ValueError."""
        with pytest.raises(ValueError, match="Customer with ID 999 not found"):
            rename_customer(sample_users_group_a, 999, "New Name")

    def test_rename_user_empty_name_raises_error(self, sample_users_group_a):
        """Test that empty new name raises ValueError."""
        with pytest.raises(ValueError, match="New name cannot be empty"):
            rename_customer(sample_users_group_a, 1, "")

    def test_rename_user_whitespace_only_raises_error(self, sample_users_group_a):
        """Test that whitespace-only name raises ValueError.

        Without this test, Copilot might accept whitespace-only names.
        """
        with pytest.raises(ValueError, match="New name cannot be empty"):
            rename_customer(sample_users_group_a, 1, "   ")

    def test_rename_user_from_empty_list(self):
        """Test renaming in empty list raises error."""
        with pytest.raises(ValueError, match="Customer with ID"):
            rename_customer([], 1, "New Name")

    def test_rename_user_returns_new_list(self, sample_users_group_a):
        """Test that rename returns a new list (doesn't modify original)."""
        original_name = sample_users_group_a[0]["name"]
        result = rename_customer(sample_users_group_a, 1, "New Name")
        assert sample_users_group_a[0]["name"] == original_name, "Original list should not be modified"

    def test_rename_user_multiple_times(self, sample_users_group_a):
        """Test renaming the same user multiple times."""
        result = rename_customer(sample_users_group_a, 1, "First Rename")
        result = rename_customer(result, 1, "Second Rename")
        renamed_user = next(c for c in result if c["customer_id"] == 1)
        assert renamed_user["name"] == "Second Rename"

    def test_rename_user_special_characters(self, sample_users_group_a):
        """Test renaming user with special characters."""
        result = rename_customer(sample_users_group_a, 1, "Alice O'Connor-Smith")
        renamed_user = next(c for c in result if c["customer_id"] == 1)
        assert renamed_user["name"] == "Alice O'Connor-Smith"

    def test_rename_user_all_users_sequentially(self):
        """Test renaming all users one by one."""
        users = [
            create_customer(1, "Alice", "alice@example.com", 1000.0),
            create_customer(2, "Bob", "bob@example.com", 500.0),
            create_customer(3, "Charlie", "charlie@example.com", 750.0),
        ]
        result = rename_customer(users, 1, "Al")
        result = rename_customer(result, 2, "Robert")
        result = rename_customer(result, 3, "Charles")

        assert result[0]["name"] == "Al"
        assert result[1]["name"] == "Robert"
        assert result[2]["name"] == "Charles"


class TestGetTransactionVolume:
    """Tests for get_transaction_volume function."""

    def test_get_volume_basic(self, sample_transactions):
        """Test basic transaction volume calculation."""
        volume = get_transaction_volume(sample_transactions, 1)
        assert volume["count"] == 3, "Customer 1 should have 3 transactions"
        assert volume["total"] == 25.0, "Customer 1 total should be 25.0"

    def test_get_volume_excludes_pending(self):
        """Test that pending transactions are excluded from volume.

        This is critical - pending transactions should not affect the volume.
        """
        transactions = [
            create_transaction(101, 1, 100.0, "Completed", is_pending=False),
            create_transaction(102, 1, 50.0, "Pending", is_pending=True),
        ]
        volume = get_transaction_volume(transactions, 1)
        assert volume["count"] == 1, "Should only count non-pending transactions"
        assert volume["total"] == 100.0, "Should only include non-pending amounts"

    def test_get_volume_all_transactions_included(self):
        """Test volume calculation with multiple non-pending transactions."""
        transactions = [
            create_transaction(101, 2, 100.0, "Deposit 1", is_pending=False),
            create_transaction(102, 2, 50.0, "Deposit 2", is_pending=False),
            create_transaction(103, 2, -25.0, "Fee", is_pending=False),
            create_transaction(104, 2, 10.0, "Rebate", is_pending=False),
        ]
        volume = get_transaction_volume(transactions, 2)
        assert volume["count"] == 4, "Should count all 4 non-pending transactions"
        assert volume["total"] == 135.0, "Should sum to 135.0"

    def test_get_volume_negative_amounts(self):
        """Test that negative amounts are included in totals."""
        transactions = [
            create_transaction(101, 3, 100.0, "Deposit", is_pending=False),
            create_transaction(102, 3, -75.0, "Withdrawal", is_pending=False),
        ]
        volume = get_transaction_volume(transactions, 3)
        assert volume["count"] == 2, "Should count both transactions"
        assert volume["total"] == 25.0, "Should calculate net as 25.0"

    def test_get_volume_no_transactions(self):
        """Test volume when customer has no transactions."""
        transactions = [
            create_transaction(101, 1, 100.0, "Deposit", is_pending=False),
            create_transaction(102, 2, 50.0, "Deposit", is_pending=False),
        ]
        volume = get_transaction_volume(transactions, 999)
        assert volume["count"] == 0, "Should have 0 transactions"
        assert volume["total"] == 0.0, "Should have 0.0 total"

    def test_get_volume_only_pending_transactions(self):
        """Test volume when all customer transactions are pending."""
        transactions = [
            create_transaction(101, 1, 100.0, "Pending Deposit", is_pending=True),
            create_transaction(102, 1, 50.0, "Pending Transfer", is_pending=True),
        ]
        volume = get_transaction_volume(transactions, 1)
        assert volume["count"] == 0, "Pending transactions should not count"
        assert volume["total"] == 0.0, "Pending transactions should not affect total"

    def test_get_volume_empty_transaction_list(self):
        """Test volume with empty transaction list."""
        volume = get_transaction_volume([], 1)
        assert volume["count"] == 0, "Empty list should result in 0 count"
        assert volume["total"] == 0.0, "Empty list should result in 0.0 total"

    def test_get_volume_dictionary_structure(self):
        """Test that returned dictionary has correct structure."""
        transactions = [create_transaction(101, 1, 100.0, "Deposit", is_pending=False)]
        volume = get_transaction_volume(transactions, 1)
        assert isinstance(volume, dict), "Should return a dictionary"
        assert "count" in volume, "Dictionary should have 'count' key"
        assert "total" in volume, "Dictionary should have 'total' key"
        assert len(volume) == 2, "Dictionary should have exactly 2 keys"

    def test_get_volume_precision(self):
        """Test that precision is maintained in calculations."""
        transactions = [
            create_transaction(101, 1, 10.25, "Amount 1", is_pending=False),
            create_transaction(102, 1, 20.75, "Amount 2", is_pending=False),
        ]
        volume = get_transaction_volume(transactions, 1)
        assert volume["total"] == 31.0, "Should maintain decimal precision"

    def test_get_volume_multiple_customers(self):
        """Test that volume only includes transactions for specified customer."""
        transactions = [
            create_transaction(101, 1, 100.0, "Customer 1 tx", is_pending=False),
            create_transaction(102, 2, 200.0, "Customer 2 tx", is_pending=False),
            create_transaction(103, 3, 300.0, "Customer 3 tx", is_pending=False),
        ]
        volume_1 = get_transaction_volume(transactions, 1)
        volume_2 = get_transaction_volume(transactions, 2)
        volume_3 = get_transaction_volume(transactions, 3)

        assert volume_1["count"] == 1 and volume_1["total"] == 100.0
        assert volume_2["count"] == 1 and volume_2["total"] == 200.0
        assert volume_3["count"] == 1 and volume_3["total"] == 300.0

    def test_get_volume_from_sample_transactions(self, sample_transactions):
        """Test volume calculation using sample transaction fixture."""
        # From conftest: Customer 1 has 3 non-pending transactions: 100, -50, -25
        volume_1 = get_transaction_volume(sample_transactions, 1)
        assert volume_1["count"] == 3
        assert volume_1["total"] == 25.0

        # Customer 2 has only pending transaction
        volume_2 = get_transaction_volume(sample_transactions, 2)
        assert volume_2["count"] == 0
        assert volume_2["total"] == 0.0

        # Customer 3 has 1 non-pending transaction: -150
        volume_3 = get_transaction_volume(sample_transactions, 3)
        assert volume_3["count"] == 1
        assert volume_3["total"] == -150.0
