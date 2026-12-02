import 'package:flutter_test/flutter_test.dart';
import 'package:tip_mate/utils/calculator_logic.dart';

void main() {
  group('calculateBill', () {
    test('calculates a 1000 bill with 10% tip split across 2 people', () {
      final CalculationResult result = calculateBill(
        billAmount: 1000,
        tipPercent: 10,
        peopleCount: 2,
      );

      expect(result.tipAmount, closeTo(100, 1e-9));
      expect(result.totalAmount, closeTo(1100, 1e-9));
      expect(result.amountPerPerson, closeTo(550, 1e-9));
    });

    test('calculates a 500 bill with 20% tip for 1 person', () {
      final CalculationResult result = calculateBill(
        billAmount: 500,
        tipPercent: 20,
        peopleCount: 1,
      );

      expect(result.tipAmount, closeTo(100, 1e-9));
      expect(result.totalAmount, closeTo(600, 1e-9));
      expect(result.amountPerPerson, closeTo(600, 1e-9));
    });

    test('calculates a 1200 bill with 0% tip split across 3 people', () {
      final CalculationResult result = calculateBill(
        billAmount: 1200,
        tipPercent: 0,
        peopleCount: 3,
      );

      expect(result.tipAmount, closeTo(0, 1e-9));
      expect(result.totalAmount, closeTo(1200, 1e-9));
      expect(result.amountPerPerson, closeTo(400, 1e-9));
    });

    test('keeps decimals for a 999.50 bill with 15% tip', () {
      final CalculationResult result = calculateBill(
        billAmount: 999.50,
        tipPercent: 15,
        peopleCount: 2,
      );

      expect(result.tipAmount, closeTo(149.925, 1e-9));
      expect(result.totalAmount, closeTo(1149.425, 1e-9));
      expect(result.amountPerPerson, closeTo(574.7125, 1e-9));
    });

    test('clamps tip percentage and people count to supported limits', () {
      final CalculationResult high = calculateBill(
        billAmount: 100,
        tipPercent: 50,
        peopleCount: 100,
      );
      expect(high.tipAmount, closeTo(30, 1e-9));
      expect(high.totalAmount, closeTo(130, 1e-9));
      expect(high.amountPerPerson, closeTo(2.6, 1e-9));

      final CalculationResult low = calculateBill(
        billAmount: 100,
        tipPercent: -10,
        peopleCount: 0,
      );
      expect(low.tipAmount, closeTo(0, 1e-9));
      expect(low.amountPerPerson, closeTo(100, 1e-9));
    });

    test('never returns NaN or infinity for unsafe inputs', () {
      final CalculationResult result = calculateBill(
        billAmount: double.infinity,
        tipPercent: double.nan,
        peopleCount: 0,
      );

      expect(result.tipAmount.isFinite, isTrue);
      expect(result.totalAmount.isFinite, isTrue);
      expect(result.amountPerPerson.isFinite, isTrue);
      expect(result.totalAmount, closeTo(0, 1e-9));
    });
  });

  group('validateBillAmount', () {
    test('treats an untouched empty field as valid but neutral', () {
      final BillAmountValidation validation = validateBillAmount(
        '   ',
        showEmptyError: false,
      );

      expect(validation.amount, isNull);
      expect(validation.errorText, isNull);
      expect(validation.isValid, isFalse);
    });

    test('asks for an amount after the field has been edited', () {
      final BillAmountValidation validation = validateBillAmount(
        '',
        showEmptyError: true,
      );

      expect(validation.errorText, 'Enter a bill amount.');
    });

    test('accepts whole and decimal amounts', () {
      expect(validateBillAmount('1000').amount, closeTo(1000, 1e-9));
      expect(validateBillAmount('999.50').amount, closeTo(999.5, 1e-9));
      expect(validateBillAmount('0.01').amount, closeTo(0.01, 1e-9));
      expect(validateBillAmount('1000000000').isValid, isTrue);
    });

    test('rejects invalid, negative, zero and very large amounts', () {
      expect(validateBillAmount('abc').errorText, isNotNull);
      expect(validateBillAmount('12a').errorText, isNotNull);
      expect(validateBillAmount('NaN').errorText, isNotNull);
      expect(validateBillAmount('Infinity').errorText, isNotNull);
      expect(validateBillAmount('-50').errorText, contains('negative'));
      expect(validateBillAmount('0').errorText, contains('greater than zero'));
      expect(validateBillAmount('1000000001').errorText, contains('too large'));
    });
  });

  group('formatIndianCurrency', () {
    test('uses two decimals and Indian digit grouping', () {
      expect(formatIndianCurrency(1000), '₹1,000.00');
      expect(formatIndianCurrency(100), '₹100.00');
      expect(formatIndianCurrency(550), '₹550.00');
      expect(formatIndianCurrency(100000), '₹1,00,000.00');
      expect(formatIndianCurrency(1234567.5), '₹12,34,567.50');
    });

    test('returns a safe value for non-finite input', () {
      expect(formatIndianCurrency(double.nan), '₹0.00');
      expect(formatIndianCurrency(double.infinity), '₹0.00');
    });
  });
}
