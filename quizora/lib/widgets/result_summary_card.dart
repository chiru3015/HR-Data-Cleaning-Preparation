import 'package:material_ui/material_ui.dart';

import '../utils/app_theme.dart';

class ResultSummaryCard extends StatelessWidget {
  const ResultSummaryCard({
    super.key,
    required this.correctCount,
    required this.incorrectCount,
    required this.total,
    required this.percentage,
    required this.message,
  });

  final int correctCount;
  final int incorrectCount;
  final int total;
  final double percentage;
  final String message;

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.all(20),
      decoration: BoxDecoration(
        color: AppColors.card,
        borderRadius: BorderRadius.circular(18),
        border: Border.all(color: AppColors.border),
      ),
      child: Column(
        children: [
          Text(
            message,
            style: const TextStyle(
              color: AppColors.primaryTeal,
              fontSize: 22,
              fontWeight: FontWeight.w700,
            ),
          ),
          const SizedBox(height: 16),
          SizedBox(
            height: 120,
            width: 120,
            child: Stack(
              fit: StackFit.expand,
              children: [
                CircularProgressIndicator(
                  value: percentage / 100,
                  strokeWidth: 10,
                  backgroundColor: AppColors.secondaryBackground,
                  valueColor: const AlwaysStoppedAnimation<Color>(
                    AppColors.primaryTeal,
                  ),
                ),
                Center(
                  child: Text(
                    '${percentage.round()}%',
                    style: const TextStyle(
                      color: AppColors.text,
                      fontSize: 24,
                      fontWeight: FontWeight.w700,
                    ),
                  ),
                ),
              ],
            ),
          ),
          const SizedBox(height: 16),
          Text(
            '$correctCount / $total',
            style: const TextStyle(
              color: AppColors.text,
              fontSize: 28,
              fontWeight: FontWeight.w700,
            ),
          ),
          const SizedBox(height: 12),
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceEvenly,
            children: [
              _Stat(
                label: 'Correct',
                value: correctCount,
                color: AppColors.correct,
              ),
              _Stat(
                label: 'Incorrect',
                value: incorrectCount,
                color: AppColors.incorrect,
              ),
            ],
          ),
        ],
      ),
    );
  }
}

class _Stat extends StatelessWidget {
  const _Stat({required this.label, required this.value, required this.color});

  final String label;
  final int value;
  final Color color;

  @override
  Widget build(BuildContext context) {
    return Column(
      children: [
        Text(
          '$value',
          style: TextStyle(
            color: color,
            fontSize: 20,
            fontWeight: FontWeight.w700,
          ),
        ),
        Text(
          label,
          style: const TextStyle(color: AppColors.secondaryText, fontSize: 13),
        ),
      ],
    );
  }
}
