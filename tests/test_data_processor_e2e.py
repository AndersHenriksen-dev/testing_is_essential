"""End-to-end tests for data processor - demonstrating full workflow integration.

These tests validate that all functions work together correctly.
They catch bugs that arise from function interactions, not just individual functions.
Without E2E tests, Copilot might generate individually correct functions that fail when combined.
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


class TestCompleteDataProcessingWorkflow:
    """E2E tests validating the complete data processing flow."""

    def test_e2e_full_workflow_from_merge_to_final_report(self):
        """E2E test: Complete workflow from merging users to generating final report.

        This test validates that all functions work together correctly
        and produce expected results when used in sequence.
        Without this test, errors in function interactions go undetected.
        """
        # Stage 1: Create users from two sources
        users_a = [
            create_user(1, "Alice", "alice@example.com", 1000.0),
            create_user(2, "Bob", "bob@example.com", 500.0),
        ]
        users_b = [
            create_user(2, "Bob Updated", "bob_new@example.com", 600.0),
            create_user(3, "Charlie", "charlie@example.com", 750.0),
        ]

        # Stage 2: Merge users
        merged = merge_user_lists(users_a, users_b)
        assert len(merged) == 3, "Should have 3 unique users after merge"

        # Stage 3: Process transactions
        transactions = [
            create_transaction(101, 1, 100.0, "Deposit"),
            create_transaction(102, 1, -30.0, "Withdrawal"),
            create_transaction(103, 2, 50.0, "Transfer", is_pending=True),
            create_transaction(104, 3, -200.0, "Large withdrawal"),
        ]
        totals = process_transactions(transactions)

        # Stage 4: Update balances
        updated = update_user_balances(merged, totals)

        # Stage 5: Generate report
        report = generate_user_report(updated)

        # Validate final state
        assert report["total_users"] == 3
        alice = next(u for u in updated if u["user_id"] == 1)
        assert alice["account_balance"] == 1070.0, "Alice should have 1000 + 70"

        bob = next(u for u in updated if u["user_id"] == 2)
        assert bob["account_balance"] == 500.0, "Bob pending transaction should be ignored"

        charlie = next(u for u in updated if u["user_id"] == 3)
        assert charlie["account_balance"] == 550.0, "Charlie should have 750 - 200"

    def test_e2e_insufficient_funds_detected_in_workflow(self):
        """E2E test: Insufficient funds error caught during workflow.

        This test validates that data validation works correctly
        when functions are chained together.
        """
        users = [create_user(1, "Alice", "alice@example.com", 100.0)]
        transactions = [create_transaction(101, 1, -200.0, "Large withdrawal")]

        totals = process_transactions(transactions)

        # Should raise error when trying to update balances
        with pytest.raises(ValueError, match="insufficient funds"):
            update_user_balances(users, totals)

    def test_e2e_verify_report_calculations_with_merged_data(self):
        """E2E test: Verify report calculations are correct with merged data.

        Without this test, Copilot might produce mathematically incorrect
        averages or totals that are hard to spot manually.
        """
        users_a = [
            create_user(1, "Alice", "alice@example.com", 1000.0),
            create_user(2, "Bob", "bob@example.com", 500.0),
        ]
        users_b = [
            create_user(3, "Charlie", "charlie@example.com", 750.0),
        ]

        merged = merge_user_lists(users_a, users_b)
        report = generate_user_report(merged)

        # Verify calculations
        expected_total = 1000.0 + 500.0 + 750.0
        assert report["total_balance"] == expected_total
        assert report["average_balance"] == expected_total / 3
        assert report["total_users"] == 3

    def test_e2e_filter_and_search_after_update(self):
        """E2E test: Verify filtering and searching work on updated data.

        Tests that functions work correctly on data that has been
        modified by previous functions in the workflow.
        """
        users = [
            create_user(1, "Alice", "alice@example.com", 1000.0),
            create_user(2, "Bob", "bob@example.com", 100.0),
            create_user(3, "Charlie", "charlie@example.com", 500.0),
        ]

        transactions = [
            create_transaction(101, 1, 100.0, "Deposit"),
            create_transaction(102, 2, 400.0, "Deposit"),
        ]

        totals = process_transactions(transactions)
        updated = update_user_balances(users, totals)

        # Verify filtering works on updated data
        # Alice: 1100, Bob: 500, Charlie: 500 - all >= 500
        active = filter_active_users(updated, min_balance=500.0)
        assert len(active) == 3
        names = {u["name"] for u in active}
        assert names == {"Alice", "Bob", "Charlie"}

        # Verify search works on updated data
        bob = get_user_by_email(updated, "BOB@example.com")
        assert bob is not None
        assert bob["account_balance"] == 500.0, "Bob should have 100 + 400"


class TestRealWorldScenarios:
    """Tests for realistic use cases combining multiple operations."""

    def test_merge_from_multiple_db_sources_with_transactions(self):
        """Real-world scenario: Consolidate users from multiple systems.

        Given:
        - Users from legacy database A
        - Users from new database B
        - Some users have duplicate IDs
        - Transactions recorded in new system

        Verify: Consolidation and balance updates work correctly.
        """
        # Legacy system users
        legacy = [
            create_user(100, "Old Alice", "oalice@oldmail.com", 500.0),
            create_user(101, "Old Bob", "obob@oldmail.com", 250.0),
        ]

        # New system users (includes some legacy users being migrated)
        new = [
            create_user(100, "Alice New", "alice@newmail.com", 500.0),  # Duplicate ID
            create_user(102, "Charlie", "charlie@newmail.com", 1000.0),
        ]

        merged = merge_user_lists(legacy, new)
        assert len(merged) == 3

        # Verify first occurrence kept (legacy data preserved)
        alice = next(u for u in merged if u["user_id"] == 100)
        assert alice["name"] == "Old Alice"

        transactions = [
            create_transaction(1, 100, 100.0, "Payment"),
            create_transaction(2, 101, -50.0, "Withdrawal"),
            create_transaction(3, 102, 200.0, "Deposit"),
        ]

        totals = process_transactions(transactions)
        updated = update_user_balances(merged, totals)

        report = generate_user_report(updated)
        assert report["total_users"] == 3
        # Old Alice 500 + 100 = 600, Old Bob 250 - 50 = 200, Charlie 1000 + 200 = 1200
        assert report["total_balance"] == 600.0 + 200.0 + 1200.0

    def test_exclude_pending_transactions_through_workflow(self):
        """Real-world test: Pending transactions don't affect final balances.

        This is a critical business requirement: pending transactions
        should not be included in balance calculations.
        Without E2E testing, Copilot might include them by accident.
        """
        users = [
            create_user(1, "Alice", "alice@example.com", 1000.0),
            create_user(2, "Bob", "bob@example.com", 1000.0),
        ]

        transactions = [
            create_transaction(101, 1, 200.0, "Confirmed deposit", is_pending=False),
            create_transaction(102, 1, 300.0, "Pending deposit", is_pending=True),
            create_transaction(103, 2, 500.0, "Confirmed deposit", is_pending=False),
            create_transaction(104, 2, 500.0, "Pending withdrawal", is_pending=True),
        ]

        totals = process_transactions(transactions)
        updated = update_user_balances(users, totals)

        alice = next(u for u in updated if u["user_id"] == 1)
        bob = next(u for u in updated if u["user_id"] == 2)

        # Pending transactions should NOT affect balance
        assert alice["account_balance"] == 1200.0, "Should only include confirmed deposit"
        assert bob["account_balance"] == 1500.0, "Should only include confirmed deposit"

    def test_report_accuracy_with_complex_dataset(self):
        """Real-world test: Report accuracy with many users and transactions.

        Complex scenarios are where subtle bugs hide.
        Without E2E tests, calculation errors can go undetected.
        """
        # Create diverse user base
        users = [create_user(i, f"User{i}", f"user{i}@example.com", 100.0 * i) for i in range(1, 6)]

        transactions = [
            create_transaction(i * 10, i, float(i * 50), f"Trans{i}", is_pending=False) for i in range(1, 6)
        ]
        transactions.append(create_transaction(100, 3, 1000.0, "Pending", is_pending=True))

        totals = process_transactions(transactions)
        updated = update_user_balances(users, totals)
        report = generate_user_report(updated)

        # Verify report calculations
        expected_total = sum(u["account_balance"] for u in updated)
        assert report["total_balance"] == expected_total
        assert report["average_balance"] == expected_total / len(updated)
        assert report["total_users"] == 5


class TestErrorHandlingInWorkflow:
    """Tests that ensure proper error handling throughout workflows."""

    def test_invalid_data_detected_during_merge(self):
        """Test that invalid data is caught at merge stage."""
        users_a = [create_user(1, "Alice", "alice@example.com", 100.0)]
        bad_users = [create_user(-1, "Bad User", "bad@example.com", 0.0)]

        with pytest.raises(ValueError):
            merge_user_lists(users_a, bad_users)

    def test_balance_validation_prevents_data_corruption(self):
        """Test that balance validation prevents corrupting user data."""
        users = [create_user(1, "Alice", "alice@example.com", 100.0)]
        transactions = [create_transaction(1, 1, -200.0, "Overdraft")]

        totals = process_transactions(transactions)

        with pytest.raises(ValueError):
            update_user_balances(users, totals)

        # Original user data should not be modified
        assert users[0]["account_balance"] == 100.0

    def test_empty_intermediate_results_handled_correctly(self):
        """Test that empty results at intermediate stages don't break workflow."""
        users = [
            create_user(1, "Alice", "alice@example.com", 100.0),
            create_user(2, "Bob", "bob@example.com", 100.0),
        ]

        # All pending transactions (resulting in empty totals)
        transactions = [
            create_transaction(1, 1, 100.0, "Pending", is_pending=True),
            create_transaction(2, 2, 100.0, "Pending", is_pending=True),
        ]

        totals = process_transactions(transactions)
        assert len(totals) == 0

        # Should handle empty totals without error
        updated = update_user_balances(users, totals)
        assert len(updated) == 2
        assert all(u["account_balance"] == 100.0 for u in updated)

        # Report should still work
        report = generate_user_report(updated)
        assert report["total_users"] == 2
        assert report["total_balance"] == 200.0
