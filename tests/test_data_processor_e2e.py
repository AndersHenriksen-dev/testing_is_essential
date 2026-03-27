"""End-to-end tests for data processor - demonstrating full workflow integration.

These tests validate that all functions work together correctly.
They catch bugs that arise from function interactions, not just individual functions.
Without E2E tests, Copilot might generate individually correct functions that fail when combined.
"""

import pytest

from testing_is_essential.data_processor import (
    create_customer,
    create_transaction,
    filter_active_customers,
    generate_customer_report,
    get_customer_by_email,
    merge_customer_lists,
    process_transactions,
    update_customer_balances,
)


class TestCompleteDataProcessingWorkflow:
    """E2E tests validating the complete data processing flow."""

    def test_e2e_full_workflow_from_merge_to_final_report(self):
        """E2E test: Complete workflow from merging customers to generating final report.

        This test validates that all functions work together correctly
        and produce expected results when used in sequence.
        Without this test, errors in function interactions go undetected.
        """
        # Stage 1: Create customers from two sources
        customers_a = [
            create_customer(1, "Alice", "alice@example.com", 1000.0),
            create_customer(2, "Bob", "bob@example.com", 500.0),
        ]
        customers_b = [
            create_customer(2, "Bob Updated", "bob_new@example.com", 600.0),
            create_customer(3, "Charlie", "charlie@example.com", 750.0),
        ]

        # Stage 2: Merge customers
        merged = merge_customer_lists(customers_a, customers_b)
        assert len(merged) == 3, "Should have 3 unique customers after merge"

        # Stage 3: Process transactions
        transactions = [
            create_transaction(101, 1, 100.0, "Deposit"),
            create_transaction(102, 1, -30.0, "Withdrawal"),
            create_transaction(103, 2, 50.0, "Transfer", is_pending=True),
            create_transaction(104, 3, -200.0, "Large withdrawal"),
        ]
        totals = process_transactions(transactions)

        # Stage 4: Update balances
        updated = update_customer_balances(merged, totals)

        # Stage 5: Generate report
        report = generate_customer_report(updated)

        # Validate final state
        assert report["total_customers"] == 3
        alice = next(c for c in updated if c["customer_id"] == 1)
        assert alice["account_balance"] == 1070.0, "Alice should have 1000 + 70"

        bob = next(c for c in updated if c["customer_id"] == 2)
        assert bob["account_balance"] == 500.0, "Bob pending transaction should be ignored"

        charlie = next(c for c in updated if c["customer_id"] == 3)
        assert charlie["account_balance"] == 550.0, "Charlie should have 750 - 200"

    def test_e2e_insufficient_funds_detected_in_workflow(self):
        """E2E test: Insufficient funds error caught during workflow.

        This test validates that data validation works correctly
        when functions are chained together.
        """
        customers = [create_customer(1, "Alice", "alice@example.com", 100.0)]
        transactions = [create_transaction(101, 1, -200.0, "Large withdrawal")]

        totals = process_transactions(transactions)

        # Should raise error when trying to update balances
        with pytest.raises(ValueError, match="insufficient funds"):
            update_customer_balances(customers, totals)

    def test_e2e_verify_report_calculations_with_merged_data(self):
        """E2E test: Verify report calculations are correct with merged data.

        Without this test, Copilot might produce mathematically incorrect
        averages or totals that are hard to spot manually.
        """
        customers_a = [
            create_customer(1, "Alice", "alice@example.com", 1000.0),
            create_customer(2, "Bob", "bob@example.com", 500.0),
        ]
        customers_b = [
            create_customer(3, "Charlie", "charlie@example.com", 750.0),
        ]

        merged = merge_customer_lists(customers_a, customers_b)
        report = generate_customer_report(merged)

        # Verify calculations
        expected_total = 1000.0 + 500.0 + 750.0
        assert report["total_balance"] == expected_total
        assert report["average_balance"] == expected_total / 3
        assert report["total_customers"] == 3

    def test_e2e_filter_and_search_after_update(self):
        """E2E test: Verify filtering and searching work on updated data.

        Tests that functions work correctly on data that has been
        modified by previous functions in the workflow.
        """
        customers = [
            create_customer(1, "Alice", "alice@example.com", 1000.0),
            create_customer(2, "Bob", "bob@example.com", 100.0),
            create_customer(3, "Charlie", "charlie@example.com", 500.0),
        ]

        transactions = [
            create_transaction(101, 1, 100.0, "Deposit"),
            create_transaction(102, 2, 400.0, "Deposit"),
        ]

        totals = process_transactions(transactions)
        updated = update_customer_balances(customers, totals)

        # Verify filtering works on updated data
        # Alice: 1100, Bob: 500, Charlie: 500 - all >= 500
        active = filter_active_customers(updated, min_balance=500.0)
        assert len(active) == 3
        names = {c["name"] for c in active}
        assert names == {"Alice", "Bob", "Charlie"}

        # Verify search works on updated data
        bob = get_customer_by_email(updated, "BOB@example.com")
        assert bob is not None
        assert bob["account_balance"] == 500.0, "Bob should have 100 + 400"


class TestRealWorldScenarios:
    """Tests for realistic use cases combining multiple operations."""

    def test_merge_from_multiple_db_sources_with_transactions(self):
        """Real-world scenario: Consolidate customers from multiple systems.

        Given:
        - Users from legacy database A
        - Users from new database B
        - Some customers have duplicate IDs
        - Transactions recorded in new system

        Verify: Consolidation and balance updates work correctly.
        """
        # Legacy system customers
        legacy = [
            create_customer(100, "Old Alice", "oalice@oldmail.com", 500.0),
            create_customer(101, "Old Bob", "obob@oldmail.com", 250.0),
        ]

        # New system customers (includes some legacy customers being migrated)
        new = [
            create_customer(100, "Alice New", "alice@newmail.com", 500.0),  # Duplicate ID
            create_customer(102, "Charlie", "charlie@newmail.com", 1000.0),
        ]

        merged = merge_customer_lists(legacy, new)
        assert len(merged) == 3

        # Verify first occurrence kept (legacy data preserved)
        alice = next(c for c in merged if c["customer_id"] == 100)
        assert alice["name"] == "Old Alice"

        transactions = [
            create_transaction(1, 100, 100.0, "Payment"),
            create_transaction(2, 101, -50.0, "Withdrawal"),
            create_transaction(3, 102, 200.0, "Deposit"),
        ]

        totals = process_transactions(transactions)
        updated = update_customer_balances(merged, totals)

        report = generate_customer_report(updated)
        assert report["total_customers"] == 3
        # Old Alice 500 + 100 = 600, Old Bob 250 - 50 = 200, Charlie 1000 + 200 = 1200
        assert report["total_balance"] == 600.0 + 200.0 + 1200.0

    def test_exclude_pending_transactions_through_workflow(self):
        """Real-world test: Pending transactions don't affect final balances.

        This is a critical business requirement: pending transactions
        should not be included in balance calculations.
        Without E2E testing, Copilot might include them by accident.
        """
        customers = [
            create_customer(1, "Alice", "alice@example.com", 1000.0),
            create_customer(2, "Bob", "bob@example.com", 1000.0),
        ]

        transactions = [
            create_transaction(101, 1, 200.0, "Confirmed deposit", is_pending=False),
            create_transaction(102, 1, 300.0, "Pending deposit", is_pending=True),
            create_transaction(103, 2, 500.0, "Confirmed deposit", is_pending=False),
            create_transaction(104, 2, 500.0, "Pending withdrawal", is_pending=True),
        ]

        totals = process_transactions(transactions)
        updated = update_customer_balances(customers, totals)

        alice = next(c for c in updated if c["customer_id"] == 1)
        bob = next(c for c in updated if c["customer_id"] == 2)

        # Pending transactions should NOT affect balance
        assert alice["account_balance"] == 1200.0, "Should only include confirmed deposit"
        assert bob["account_balance"] == 1500.0, "Should only include confirmed deposit"

    def test_report_accuracy_with_complex_dataset(self):
        """Real-world test: Report accuracy with many customers and transactions.

        Complex scenarios are where subtle bugs hide.
        Without E2E tests, calculation errors can go undetected.
        """
        # Create diverse user base
        customers = [create_customer(i, f"User{i}", f"user{i}@example.com", 100.0 * i) for i in range(1, 6)]

        transactions = [
            create_transaction(i * 10, i, float(i * 50), f"Trans{i}", is_pending=False) for i in range(1, 6)
        ]
        transactions.append(create_transaction(100, 3, 1000.0, "Pending", is_pending=True))

        totals = process_transactions(transactions)
        updated = update_customer_balances(customers, totals)
        report = generate_customer_report(updated)

        # Verify report calculations
        expected_total = sum(c["account_balance"] for c in updated)
        assert report["total_balance"] == expected_total
        assert report["average_balance"] == expected_total / len(updated)
        assert report["total_customers"] == 5


class TestErrorHandlingInWorkflow:
    """Tests that ensure proper error handling throughout workflows."""

    def test_invalid_data_detected_during_merge(self):
        """Test that invalid data is caught at merge stage."""
        customers_a = [create_customer(1, "Alice", "alice@example.com", 100.0)]
        bad_customers = [create_customer(-1, "Bad User", "bad@example.com", 0.0)]

        with pytest.raises(ValueError):
            merge_customer_lists(customers_a, bad_customers)

    def test_balance_validation_prevents_data_corruption(self):
        """Test that balance validation prevents corrupting user data."""
        customers = [create_customer(1, "Alice", "alice@example.com", 100.0)]
        transactions = [create_transaction(1, 1, -200.0, "Overdraft")]

        totals = process_transactions(transactions)

        with pytest.raises(ValueError):
            update_customer_balances(customers, totals)

        # Original user data should not be modified
        assert customers[0]["account_balance"] == 100.0

    def test_empty_intermediate_results_handled_correctly(self):
        """Test that empty results at intermediate stages don't break workflow."""
        customers = [
            create_customer(1, "Alice", "alice@example.com", 100.0),
            create_customer(2, "Bob", "bob@example.com", 100.0),
        ]

        # All pending transactions (resulting in empty totals)
        transactions = [
            create_transaction(1, 1, 100.0, "Pending", is_pending=True),
            create_transaction(2, 2, 100.0, "Pending", is_pending=True),
        ]

        totals = process_transactions(transactions)
        assert len(totals) == 0

        # Should handle empty totals without error
        updated = update_customer_balances(customers, totals)
        assert len(updated) == 2
        assert all(c["account_balance"] == 100.0 for c in updated)

        # Report should still work
        report = generate_customer_report(updated)
        assert report["total_customers"] == 2
        assert report["total_balance"] == 200.0
