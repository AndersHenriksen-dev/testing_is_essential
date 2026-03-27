"""Show how to use the data processor module.

This demonstrates why tests are essential when using GitHub Copilot.
Without comprehensive tests, AI-generated code can introduce subtle bugs
that are difficult to catch manually, especially for non-technical users.
"""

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


def main():
    """Demonstrate the data processor workflow with example data."""
    print("=" * 70)
    print("IMPORTANCE OF TESTS WITH GITHUB COPILOT")
    print("=" * 70)
    print()

    # Create sample customers from two different data sources
    print("1. Creating customers from data source A...")
    customers_a = [
        create_customer(1, "Alice Johnson", "alice@example.com", 1000.0),
        create_customer(2, "Bob Smith", "bob@example.com", 500.0),
        create_customer(3, "Charlie Brown", "charlie@example.com", 750.0),
    ]
    print(f"   ✓ Created {len(customers_a)} customers from source A")
    print()

    # Create sample customers from another data source with overlapping IDs
    print("2. Creating customers from data source B (with overlapping IDs)...")
    customers_b = [
        create_customer(2, "Bob UPDATED", "bob_new@example.com", 600.0),  # Duplicate ID
        create_customer(4, "Diana Prince", "diana@example.com", 2000.0),
        create_customer(5, "Eve Wilson", "eve@example.com", 300.0),
    ]
    print(f"   ✓ Created {len(customers_b)} customers from source B")
    print()

    # Merge customers - THIS IS WHERE TESTS MATTER
    print("3. Merging customer lists...")
    print("   ⚠️  WITHOUT TESTS: Copilot might overwrite Bob Smith with Bob UPDATED!")
    merged_customers = merge_customer_lists(customers_a, customers_b)
    bob = next(c for c in merged_customers if c["customer_id"] == 2)
    print(f"   ✓ Merged to {len(merged_customers)} unique customers")
    print(f"   ✓ Bob retained original data: {bob['email']} (kept first occurrence)")
    print()

    # Create and process transactions
    print("4. Creating and processing transactions...")
    transactions = [
        create_transaction(101, 1, 100.0, "Deposit", is_pending=False),
        create_transaction(102, 1, -50.0, "Withdrawal", is_pending=False),
        create_transaction(103, 2, 200.0, "Transfer", is_pending=True),  # PENDING - ignored
        create_transaction(104, 3, -150.0, "Payment", is_pending=False),
        create_transaction(105, 4, 500.0, "Deposit", is_pending=False),
        create_transaction(106, 1, -25.0, "Fee", is_pending=False),
    ]
    print(f"   ✓ Created {len(transactions)} transactions")
    print("   ⚠️  CRITICAL: Tests verify pending transactions are EXCLUDED")
    transaction_totals = process_transactions(transactions)
    print(f"   ✓ Processed: {len(transaction_totals)} customers with transactions")
    print(f"     - Customer 1: ${transaction_totals[1]:,.2f}")
    print("     - Customer 2: excluded (pending only)")
    print(f"     - Customer 3: ${transaction_totals[3]:,.2f}")
    print()

    # Update balances - VALIDATES DATA INTEGRITY
    print("5. Updating customer balances based on transactions...")
    print("   ⚠️  CRITICAL: Tests verify we prevent overdrafts!")
    updated_customers = update_customer_balances(merged_customers, transaction_totals)
    customer_1 = next(c for c in updated_customers if c["customer_id"] == 1)
    customer_3 = next(c for c in updated_customers if c["customer_id"] == 3)
    print(f"   ✓ Customer 1 new balance: ${customer_1['account_balance']:,.2f}")
    print(f"   ✓ Customer 3 new balance: ${customer_3['account_balance']:,.2f}")
    print()

    # Generate report - TESTS CATCH CALCULATION ERRORS
    print("6. Generating customer report...")
    print("   ⚠️  CRITICAL: Tests verify average is calculated correctly!")
    report = generate_customer_report(updated_customers)
    print(f"   ✓ Total customers: {report['total_customers']}")
    print(f"   ✓ Total balance: ${report['total_balance']:,.2f}")
    print(f"   ✓ Average balance: ${report['average_balance']:,.2f}")
    print(
        f"   ✓ Highest: {report['highest_balance_customer']['name']} (${report['highest_balance_customer']['balance']:,.2f})"
    )
    print(
        f"   ✓ Lowest: {report['lowest_balance_customer']['name']} (${report['lowest_balance_customer']['balance']:,.2f})"
    )
    print()

    # Filter active customers
    print("7. Filtering customers with minimum balance of $500...")
    active_customers = filter_active_customers(updated_customers, min_balance=500.0)
    print(f"   ✓ Found {len(active_customers)} active customers")
    for customer in active_customers:
        print(f"     - {customer['name']}: ${customer['account_balance']:,.2f}")
    print()

    # Find customer by email
    print("8. Searching for customers by email...")
    print("   ⚠️  CRITICAL: Tests verify case-insensitive search!")
    alice = get_customer_by_email(updated_customers, "ALICE@EXAMPLE.COM")
    if alice:
        print(f"   ✓ Found: {alice['name']} (tested with uppercase email)")
    print()

    print("=" * 70)
    print("KEY TAKEAWAY:")
    print("=" * 70)
    print("Each function above has dedicated unit tests that catch:")
    print("  • Data loss (duplicate handling)")
    print("  • Incorrect calculations (averages, totals)")
    print("  • Business logic violations (pending transactions, overdrafts)")
    print("  • Edge cases (empty lists, case sensitivity)")
    print()
    print("WITHOUT THESE TESTS, GitHub Copilot-generated code could silently")
    print("introduce any of these bugs. Tests are your safety net! 🛡️")
    print("=" * 70)


if __name__ == "__main__":
    main()
