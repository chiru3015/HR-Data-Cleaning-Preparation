import 'package:material_ui/material_ui.dart';

import '../utils/app_theme.dart';
import '../utils/calculator_logic.dart';
import 'app_card.dart';

class CalculationResultCard extends StatelessWidget {
  const CalculationResultCard({
    super.key,
    required this.result,
    required this.billAmount,
    required this.tipPercent,
    required this.peopleCount,
    required this.hasValidBill,
    required this.onReset,
  });

  final CalculationResult result;
  final double billAmount;
  final double tipPercent;
  final int peopleCount;
  final bool hasValidBill;
  final VoidCallback onReset;

  @override
  Widget build(BuildContext context) {
    return AppCard(
      accented: true,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: <Widget>[
          Row(
            children: <Widget>[
              const Icon(
                Icons.analytics_outlined,
                color: AppColors.accent,
                size: 18,
              ),
              const SizedBox(width: 8),
              const Expanded(
                child: Text(
                  'CALCULATION SUMMARY',
                  style: TextStyle(
                    color: AppColors.mutedText,
                    fontSize: 11,
                    fontWeight: FontWeight.w700,
                    letterSpacing: 1.2,
                  ),
                ),
              ),
              Container(
                padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
                decoration: BoxDecoration(
                  color: AppColors.highlightSurface,
                  borderRadius: BorderRadius.circular(8),
                  border: Border.all(color: AppColors.border),
                ),
                child: const Row(
                  mainAxisSize: MainAxisSize.min,
                  children: <Widget>[
                    Icon(Icons.circle, color: AppColors.success, size: 7),
                    SizedBox(width: 5),
                    Text(
                      'LIVE',
                      style: TextStyle(
                        color: AppColors.success,
                        fontSize: 10,
                        fontWeight: FontWeight.w700,
                      ),
                    ),
                  ],
                ),
              ),
            ],
          ),
          const SizedBox(height: 20),
          Container(
            padding: const EdgeInsets.all(18),
            decoration: BoxDecoration(
              color: AppColors.highlightSurface,
              borderRadius: BorderRadius.circular(16),
              border: Border.all(color: AppColors.accentBorder),
            ),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: <Widget>[
                const Text(
                  'AMOUNT PER PERSON',
                  style: TextStyle(
                    color: AppColors.mutedText,
                    fontSize: 11,
                    fontWeight: FontWeight.w700,
                    letterSpacing: 1.2,
                  ),
                ),
                const SizedBox(height: 8),
                FittedBox(
                  fit: BoxFit.scaleDown,
                  alignment: Alignment.centerLeft,
                  child: Text(
                    formatIndianCurrency(result.amountPerPerson),
                    style: const TextStyle(
                      color: AppColors.accent,
                      fontSize: 34,
                      fontWeight: FontWeight.w800,
                    ),
                  ),
                ),
                const SizedBox(height: 6),
                Text(
                  peopleCount == 1
                      ? 'No split - one person pays the total'
                      : 'Split across $peopleCount people',
                  style: const TextStyle(
                    color: AppColors.mutedText,
                    fontSize: 12,
                  ),
                ),
              ],
            ),
          ),
          const SizedBox(height: 20),
          _SummaryRow(
            label: 'Original bill',
            value: formatIndianCurrency(billAmount),
          ),
          const Divider(color: AppColors.border, height: 24),
          _SummaryRow(
            label: 'Tip (${tipPercent.round()}%)',
            value: formatIndianCurrency(result.tipAmount),
          ),
          const SizedBox(height: 14),
          _SummaryRow(
            label: 'Total bill',
            value: formatIndianCurrency(result.totalAmount),
            emphasized: true,
          ),
          if (!hasValidBill) ...<Widget>[
            const SizedBox(height: 16),
            const Text(
              'Enter a valid bill amount to calculate.',
              style: TextStyle(color: AppColors.mutedText, fontSize: 12),
            ),
          ],
          const SizedBox(height: 24),
          OutlinedButton.icon(
            onPressed: onReset,
            icon: const Icon(Icons.restart_alt, size: 18),
            label: const Text('Reset calculator'),
            style: OutlinedButton.styleFrom(
              foregroundColor: AppColors.text,
              backgroundColor: AppColors.secondarySurface,
              side: const BorderSide(color: AppColors.border),
              minimumSize: const Size.fromHeight(48),
              shape: RoundedRectangleBorder(
                borderRadius: BorderRadius.circular(12),
              ),
              textStyle: const TextStyle(
                fontSize: 14,
                fontWeight: FontWeight.w600,
              ),
            ),
          ),
        ],
      ),
    );
  }
}

class _SummaryRow extends StatelessWidget {
  const _SummaryRow({
    required this.label,
    required this.value,
    this.emphasized = false,
  });

  final String label;
  final String value;
  final bool emphasized;

  @override
  Widget build(BuildContext context) {
    return Row(
      children: <Widget>[
        Expanded(
          child: Text(
            label,
            style: TextStyle(
              color: emphasized ? AppColors.text : AppColors.mutedText,
              fontSize: 13,
              fontWeight: emphasized ? FontWeight.w700 : FontWeight.w500,
            ),
          ),
        ),
        const SizedBox(width: 12),
        Flexible(
          child: FittedBox(
            fit: BoxFit.scaleDown,
            alignment: Alignment.centerRight,
            child: Text(
              value,
              style: TextStyle(
                color: emphasized ? AppColors.success : AppColors.text,
                fontSize: 14,
                fontWeight: FontWeight.w700,
              ),
            ),
          ),
        ),
      ],
    );
  }
}
