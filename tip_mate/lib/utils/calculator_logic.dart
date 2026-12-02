// Calculator rules and display helpers for TipMate.
// The functions here are deliberately independent of the user interface so
// they can be unit tested on their own.

const double minTipPercent = 0;
const double maxTipPercent = 30;
const double defaultTipPercent = 10;

const int minPeopleCount = 1;
const int maxPeopleCount = 50;

/// A practical upper limit that keeps formatting and arithmetic predictable.
const double maxBillAmount = 1000000000;

class CalculationResult {
  const CalculationResult({
    required this.tipAmount,
    required this.totalAmount,
    required this.amountPerPerson,
  });

  final double tipAmount;
  final double totalAmount;
  final double amountPerPerson;
}

class BillAmountValidation {
  const BillAmountValidation({this.amount, this.errorText});

  final double? amount;
  final String? errorText;

  bool get isValid => amount != null && errorText == null;
}

/// Applies the tip formulas and clamps inputs to the supported ranges.
CalculationResult calculateBill({
  required double billAmount,
  required double tipPercent,
  required int peopleCount,
}) {
  final double safeBillAmount = billAmount.isFinite && billAmount > 0
      ? billAmount
      : 0.0;
  final double safeTipPercent = tipPercent.isFinite
      ? tipPercent.clamp(minTipPercent, maxTipPercent).toDouble()
      : defaultTipPercent;
  final int safePeopleCount = peopleCount.clamp(minPeopleCount, maxPeopleCount);

  final double tipAmount = safeBillAmount * safeTipPercent / 100;
  final double totalAmount = safeBillAmount + tipAmount;

  return CalculationResult(
    tipAmount: tipAmount,
    totalAmount: totalAmount,
    amountPerPerson: totalAmount / safePeopleCount,
  );
}

/// Returns a parsed amount and a message when the bill cannot be calculated.
BillAmountValidation validateBillAmount(
  String rawValue, {
  bool showEmptyError = false,
}) {
  final String value = rawValue.trim();

  if (value.isEmpty) {
    return BillAmountValidation(
      errorText: showEmptyError ? 'Enter a bill amount.' : null,
    );
  }

  final double? amount = double.tryParse(value);
  if (amount == null || !amount.isFinite) {
    return const BillAmountValidation(
      errorText: 'Enter a valid amount using digits only.',
    );
  }
  if (amount < 0) {
    return const BillAmountValidation(
      errorText: 'Bill amount cannot be negative.',
    );
  }
  if (amount == 0) {
    return const BillAmountValidation(
      errorText: 'Bill amount must be greater than zero.',
    );
  }
  if (amount > maxBillAmount) {
    return const BillAmountValidation(
      errorText: 'Amount is too large. Maximum is ₹1,000,000,000.',
    );
  }

  return BillAmountValidation(amount: amount);
}

/// Formats a finite amount with two decimals and Indian digit grouping.
String formatIndianCurrency(double amount) {
  if (!amount.isFinite) {
    return '₹0.00';
  }

  final String sign = amount < 0 ? '-' : '';
  final List<String> parts = amount.abs().toStringAsFixed(2).split('.');
  final String digits = parts[0];

  // Indian grouping keeps the final three digits together, then uses pairs.
  final List<String> groups = <String>[];
  int end = digits.length;
  int start = end > 3 ? end - 3 : 0;
  groups.add(digits.substring(start, end));
  end = start;
  while (end > 2) {
    start = end - 2;
    groups.insert(0, digits.substring(start, end));
    end = start;
  }
  if (end > 0) {
    groups.insert(0, digits.substring(0, end));
  }

  return '₹$sign${groups.join(',')}.${parts[1]}';
}
