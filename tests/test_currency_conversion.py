"""Tests for currency conversion functionality.

These tests validate that currency support is correctly implemented.
Without these tests, Copilot might generate conversion code with rounding errors,
incorrect exchange rates, or missing validation.
"""

import pytest

from testing_is_essential.data_processor import (
    EXCHANGE_RATES,
    SUPPORTED_CURRENCIES,
    convert_currency,
    convert_transaction_currency,
    convert_user_currency,
    convert_users_currency,
    create_transaction,
    create_user,
)


class TestSupportedCurrencies:
    """Tests for currency support and validation."""

    def test_supported_currencies_defined(self):
        """Test that all expected currencies are supported."""
        expected_currencies = {"USD", "EUR", "GBP", "JPY", "CAD", "AUD"}
        assert expected_currencies == SUPPORTED_CURRENCIES

    def test_exchange_rates_defined(self):
        """Test that exchange rates are defined for all currencies."""
        for currency in SUPPORTED_CURRENCIES:
            assert currency in EXCHANGE_RATES
            assert EXCHANGE_RATES[currency] > 0

    def test_usd_rate_is_one(self):
        """Test that USD is the base currency with rate of 1.0."""
        assert EXCHANGE_RATES["USD"] == 1.0

    def test_create_user_with_valid_currency(self):
        """Test creating user with valid currency."""
        user = create_user(1, "Alice", "alice@example.com", 1000.0, "EUR")
        assert user["currency"] == "EUR"

    def test_create_user_invalid_currency_raises_error(self):
        """Test that invalid currency raises ValueError."""
        with pytest.raises(ValueError, match="Unsupported currency"):
            create_user(1, "Alice", "alice@example.com", 1000.0, "XYZ")

    def test_create_transaction_with_valid_currency(self):
        """Test creating transaction with valid currency."""
        transaction = create_transaction(101, 1, 100.0, "Deposit", currency="GBP")
        assert transaction["currency"] == "GBP"

    def test_create_transaction_invalid_currency_raises_error(self):
        """Test that invalid currency in transaction raises ValueError."""
        with pytest.raises(ValueError, match="Unsupported currency"):
            create_transaction(101, 1, 100.0, "Deposit", currency="ABC")


class TestConvertCurrency:
    """Tests for currency conversion function."""

    def test_convert_usd_to_usd(self):
        """Test converting USD to USD returns same amount."""
        result = convert_currency(100.0, "USD", "USD")
        assert result == 100.0

    def test_convert_usd_to_eur(self):
        """Test converting USD to EUR.

        CRITICAL TEST: Without this, exchange rate calculation could be wrong.
        """
        # 100 USD to EUR
        # 100 / 1.0 * 0.92 = 92.0
        result = convert_currency(100.0, "USD", "EUR")
        assert result == 92.0

    def test_convert_eur_to_usd(self):
        """Test converting EUR to USD."""
        # 100 EUR to USD
        # 100 / 0.92 * 1.0 ≈ 108.7
        result = convert_currency(100.0, "EUR", "USD")
        assert round(result, 2) == 108.70

    def test_convert_usd_to_jpy(self):
        """Test converting USD to JPY with large numbers."""
        result = convert_currency(100.0, "USD", "JPY")
        assert result == 14950.0

    def test_convert_jpy_to_usd(self):
        """Test converting JPY to USD with small numbers."""
        result = convert_currency(14950.0, "JPY", "USD")
        assert result == 100.0

    def test_convert_eur_to_gbp(self):
        """Test converting between non-USD currencies."""
        result = convert_currency(100.0, "EUR", "GBP")
        # 100 / 0.92 * 0.79 ≈ 85.87
        assert abs(result - 85.87) < 0.01

    def test_convert_negative_amount(self):
        """Test converting negative amounts."""
        result = convert_currency(-100.0, "USD", "EUR")
        assert result == -92.0

    def test_convert_zero_amount(self):
        """Test converting zero amount."""
        result = convert_currency(0.0, "USD", "EUR")
        assert result == 0.0

    def test_convert_invalid_from_currency_raises_error(self):
        """Test that invalid from currency raises ValueError."""
        with pytest.raises(ValueError, match="Unsupported currency"):
            convert_currency(100.0, "XYZ", "USD")

    def test_convert_invalid_to_currency_raises_error(self):
        """Test that invalid to currency raises ValueError."""
        with pytest.raises(ValueError, match="Unsupported currency"):
            convert_currency(100.0, "USD", "XYZ")

    def test_conversion_chain_returns_original(self):
        """Test that converting back and forth returns original amount.

        CRITICAL TEST: Without this, rounding errors could compound.
        """
        original = 100.0
        intermediate = convert_currency(original, "USD", "EUR")
        final = convert_currency(intermediate, "EUR", "USD")
        assert final == original

    def test_result_rounded_to_two_decimals(self):
        """Test that conversion results are rounded to 2 decimal places.

        CRITICAL TEST: Without this, currency calculations have too many decimals.
        """
        result = convert_currency(123.456, "USD", "EUR")
        # Should be rounded to 2 decimals
        assert result == round(result, 2)
        assert len(str(result).split(".")[-1]) <= 2


class TestConvertUserCurrency:
    """Tests for converting user currency."""

    def test_convert_user_same_currency(self):
        """Test converting user to same currency returns copy."""
        user = create_user(1, "Alice", "alice@example.com", 1000.0, "USD")
        result = convert_user_currency(user, "USD")
        assert result["currency"] == "USD"
        assert result["account_balance"] == 1000.0
        assert result is not user  # Should be a copy

    def test_convert_user_usd_to_eur(self):
        """Test converting user balance from USD to EUR."""
        user = create_user(1, "Alice", "alice@example.com", 1000.0, "USD")
        result = convert_user_currency(user, "EUR")
        assert result["currency"] == "EUR"
        assert result["account_balance"] == 920.0
        assert result["user_id"] == 1
        assert result["name"] == "Alice"
        assert result["email"] == "alice@example.com"

    def test_convert_user_eur_to_gbp(self):
        """Test converting user without USD."""
        user = create_user(1, "Bob", "bob@example.com", 500.0, "EUR")
        result = convert_user_currency(user, "GBP")
        assert result["currency"] == "GBP"
        # 500 EUR -> USD: 500/0.92 ≈ 543.48
        # 543.48 USD -> GBP: 543.48 * 0.79 ≈ 429.35
        assert abs(result["account_balance"] - 429.35) < 0.1

    def test_convert_user_invalid_currency_raises_error(self):
        """Test that converting to invalid currency raises ValueError."""
        user = create_user(1, "Alice", "alice@example.com", 1000.0, "USD")
        with pytest.raises(ValueError, match="Unsupported currency"):
            convert_user_currency(user, "XYZ")

    def test_convert_user_preserves_original(self):
        """Test that original user is not modified.

        CRITICAL TEST: Without this, conversion could mutate original data.
        """
        user = create_user(1, "Alice", "alice@example.com", 1000.0, "USD")
        convert_user_currency(user, "EUR")
        assert user["currency"] == "USD"
        assert user["account_balance"] == 1000.0


class TestConvertUsersCurrency:
    """Tests for converting multiple users' currency."""

    def test_convert_all_users_to_usd(self, sample_users_multi_currency):
        """Test converting all users to USD."""
        result = convert_users_currency(sample_users_multi_currency, "USD")
        assert len(result) == len(sample_users_multi_currency)
        assert all(u["currency"] == "USD" for u in result)

    def test_convert_all_users_to_eur(self, sample_users_multi_currency):
        """Test converting all users to EUR."""
        result = convert_users_currency(sample_users_multi_currency, "EUR")
        assert all(u["currency"] == "EUR" for u in result)

    def test_all_users_converted_in_list(self, sample_users_multi_currency):
        """Test that all users are in result list."""
        result = convert_users_currency(sample_users_multi_currency, "USD")
        user_ids = {u["user_id"] for u in result}
        assert user_ids == {1, 2, 3, 4}

    def test_convert_empty_user_list(self):
        """Test converting empty user list."""
        result = convert_users_currency([], "USD")
        assert len(result) == 0

    def test_convert_users_invalid_currency_raises_error(self, sample_users_multi_currency):
        """Test that invalid currency raises ValueError."""
        with pytest.raises(ValueError, match="Unsupported currency"):
            convert_users_currency(sample_users_multi_currency, "XYZ")

    def test_convert_preserves_original_users(self, sample_users_multi_currency):
        """Test that original users list is not modified."""
        original_currencies = [u["currency"] for u in sample_users_multi_currency]
        convert_users_currency(sample_users_multi_currency, "USD")
        assert [u["currency"] for u in sample_users_multi_currency] == original_currencies


class TestConvertTransactionCurrency:
    """Tests for converting transaction currency."""

    def test_convert_transaction_same_currency(self):
        """Test converting transaction to same currency returns copy."""
        transaction = create_transaction(101, 1, 100.0, "Deposit", currency="USD")
        result = convert_transaction_currency(transaction, "USD")
        assert result["currency"] == "USD"
        assert result["amount"] == 100.0
        assert result is not transaction  # Should be a copy

    def test_convert_transaction_usd_to_eur(self):
        """Test converting transaction from USD to EUR."""
        transaction = create_transaction(101, 1, 100.0, "Deposit", currency="USD")
        result = convert_transaction_currency(transaction, "EUR")
        assert result["currency"] == "EUR"
        assert result["amount"] == 92.0
        assert result["user_id"] == 1

    def test_convert_transaction_negative_amount(self):
        """Test converting transaction with negative amount."""
        transaction = create_transaction(101, 1, -50.0, "Withdrawal", currency="USD")
        result = convert_transaction_currency(transaction, "EUR")
        assert result["amount"] == -46.0

    def test_convert_transaction_eur_to_gbp(self):
        """Test converting transaction without USD."""
        transaction = create_transaction(101, 1, 250.0, "Transfer", currency="EUR")
        result = convert_transaction_currency(transaction, "GBP")
        assert result["currency"] == "GBP"
        # 250 EUR -> USD: 250/0.92 ≈ 271.74
        # 271.74 USD -> GBP: 271.74 * 0.79 ≈ 214.67
        assert abs(result["amount"] - 214.67) < 0.01

    def test_convert_transaction_invalid_currency_raises_error(self):
        """Test that converting to invalid currency raises ValueError."""
        transaction = create_transaction(101, 1, 100.0, "Deposit", currency="USD")
        with pytest.raises(ValueError, match="Unsupported currency"):
            convert_transaction_currency(transaction, "XYZ")

    def test_convert_transaction_preserves_original(self):
        """Test that original transaction is not modified."""
        transaction = create_transaction(101, 1, 100.0, "Deposit", currency="USD")
        convert_transaction_currency(transaction, "EUR")
        assert transaction["currency"] == "USD"
        assert transaction["amount"] == 100.0


class TestCurrencyWithExistingFunctions:
    """Integration tests showing currency works with existing functions."""

    def test_users_with_currency_in_report(self, sample_users_multi_currency):
        """Test that report works with multi-currency users."""
        from testing_is_essential.data_processor import generate_user_report

        report = generate_user_report(sample_users_multi_currency)
        assert report["total_users"] == 4
        # Should include all currencies in balances (not converted)

    def test_convert_then_generate_report(self, sample_users_multi_currency):
        """Test converting users then generating report."""
        from testing_is_essential.data_processor import generate_user_report

        converted = convert_users_currency(sample_users_multi_currency, "USD")
        report = generate_user_report(converted)
        assert report["total_users"] == 4
        assert all(u["currency"] == "USD" for u in converted)

    def test_filter_active_users_with_converted_currency(self, sample_users_multi_currency):
        """Test filtering users after currency conversion."""
        from testing_is_essential.data_processor import filter_active_users

        converted = convert_users_currency(sample_users_multi_currency, "USD")
        # Alice: 1000, Bob: 460, Charlie: 592.1, Diana: 669.1
        active = filter_active_users(converted, min_balance=500.0)
        assert len(active) >= 2

    def test_search_user_by_email_after_conversion(self, sample_users_multi_currency):
        """Test finding user by email after currency conversion."""
        from testing_is_essential.data_processor import get_user_by_email

        converted = convert_users_currency(sample_users_multi_currency, "EUR")
        alice = get_user_by_email(converted, "alice@example.com")
        assert alice is not None
        assert alice["currency"] == "EUR"


class TestRealWorldCurrencyScenarios:
    """Real-world scenarios combining currencies with operations."""

    def test_international_transfer_conversion(self):
        """Real-world: Convert money for international transfer.

        Scenario: Alice (USD) wants to send money to Bob (EUR)
        """
        alice = create_user(1, "Alice", "alice@example.com", 1000.0, "USD")
        transfer_amount = 100.0

        # Convert transfer amount from USD to EUR
        transfer_eur = convert_currency(transfer_amount, "USD", "EUR")

        # Bob receives in EUR
        bob = create_user(2, "Bob", "bob@example.com", 500.0, "EUR")
        bob_converted = bob.copy()
        bob_converted["account_balance"] += transfer_eur

        assert bob_converted["account_balance"] == 592.0  # 500 + 92

    def test_consolidate_multi_currency_users_then_convert(self):
        """Real-world: Consolidate users from different regions then convert.

        Scenario: Global company consolidates accounts from different regions
        """
        from testing_is_essential.data_processor import merge_user_lists

        us_users = [
            create_user(1, "Alice", "alice@us.com", 1000.0, "USD"),
            create_user(2, "Bob", "bob@us.com", 500.0, "USD"),
        ]

        eu_users = [
            create_user(3, "Charlie", "charlie@eu.com", 1000.0, "EUR"),
            create_user(4, "Diana", "diana@eu.com", 500.0, "EUR"),
        ]

        merged = merge_user_lists(us_users, eu_users)
        assert len(merged) == 4

        # Convert all to USD for consolidated reporting
        converted = convert_users_currency(merged, "USD")
        assert all(u["currency"] == "USD" for u in converted)

    def test_currency_conversion_chain_no_loss(self):
        """Real-world: Test that currency conversions don't lose money.

        This is CRITICAL for financial systems - no precision loss.
        """
        original_amount = 1000.0
        currencies_chain = ["USD", "EUR", "GBP", "JPY", "CAD", "AUD", "USD"]

        amount = original_amount
        for i in range(len(currencies_chain) - 1):
            amount = convert_currency(amount, currencies_chain[i], currencies_chain[i + 1])

        # After full round trip, should be very close to original
        assert abs(amount - original_amount) < 1.0  # Allow small rounding tolerance
