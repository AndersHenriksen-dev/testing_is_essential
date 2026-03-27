"""Show how to use the data processor module.

This demonstrates why tests are essential when using GitHub Copilot.
Without comprehensive tests, AI-generated code can introduce subtle bugs
that are difficult to catch manually, especially for non-technical users.
"""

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


def main():
    """Demonstrate the data processor workflow with example data."""
    print("=" * 70)
    print("IMPORTANCE OF TESTS WITH GITHUB COPILOT")
    print("=" * 70)
    print()

    # Create sample users from two different data sources
    print("1. Creating users from data source A...")
    users_a = [
        create_user(1, "Alice Johnson", "alice@example.com", 1000.0),
        create_user(2, "Bob Smith", "bob@example.com", 500.0),
        create_user(3, "Charlie Brown", "charlie@example.com", 750.0),
    ]
    print(f"   ✓ Created {len(users_a)} users from source A")
    print()

    # Create sample users from another data source with overlapping IDs
    print("2. Creating users from data source B (with overlapping IDs)...")
    users_b = [
        create_user(2, "Bob UPDATED", "bob_new@example.com", 600.0),  # Duplicate ID
        create_user(4, "Diana Prince", "diana@example.com", 2000.0),
        create_user(5, "Eve Wilson", "eve@example.com", 300.0),
    ]
    print(f"   ✓ Created {len(users_b)} users from source B")
    print()

    # Merge users - THIS IS WHERE TESTS MATTER
    print("3. Merging user lists...")
    print("   ⚠️  WITHOUT TESTS: Copilot might overwrite Bob Smith with Bob UPDATED!")
    merged_users = merge_user_lists(users_a, users_b)
    bob = next(u for u in merged_users if u["user_id"] == 2)
    print(f"   ✓ Merged to {len(merged_users)} unique users")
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
    print(f"   ✓ Processed: {len(transaction_totals)} users with transactions")
    print(f"     - User 1: ${transaction_totals[1]:,.2f}")
    print("     - User 2: excluded (pending only)")
    print(f"     - User 3: ${transaction_totals[3]:,.2f}")
    print()

    # Update balances - VALIDATES DATA INTEGRITY
    print("5. Updating user balances based on transactions...")
    print("   ⚠️  CRITICAL: Tests verify we prevent overdrafts!")
    updated_users = update_user_balances(merged_users, transaction_totals)
    user_1 = next(u for u in updated_users if u["user_id"] == 1)
    user_3 = next(u for u in updated_users if u["user_id"] == 3)
    print(f"   ✓ User 1 new balance: ${user_1['account_balance']:,.2f}")
    print(f"   ✓ User 3 new balance: ${user_3['account_balance']:,.2f}")
    print()

    # Generate report - TESTS CATCH CALCULATION ERRORS
    print("6. Generating user report...")
    print("   ⚠️  CRITICAL: Tests verify average is calculated correctly!")
    report = generate_user_report(updated_users)
    print(f"   ✓ Total users: {report['total_users']}")
    print(f"   ✓ Total balance: ${report['total_balance']:,.2f}")
    print(f"   ✓ Average balance: ${report['average_balance']:,.2f}")
    print(f"   ✓ Highest: {report['highest_balance_user']['name']} (${report['highest_balance_user']['balance']:,.2f})")
    print(f"   ✓ Lowest: {report['lowest_balance_user']['name']} (${report['lowest_balance_user']['balance']:,.2f})")
    print()

    # Filter active users
    print("7. Filtering users with minimum balance of $500...")
    active_users = filter_active_users(updated_users, min_balance=500.0)
    print(f"   ✓ Found {len(active_users)} active users")
    for user in active_users:
        print(f"     - {user['name']}: ${user['account_balance']:,.2f}")
    print()

    # Find user by email
    print("8. Searching for users by email...")
    print("   ⚠️  CRITICAL: Tests verify case-insensitive search!")
    alice = get_user_by_email(updated_users, "ALICE@EXAMPLE.COM")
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
