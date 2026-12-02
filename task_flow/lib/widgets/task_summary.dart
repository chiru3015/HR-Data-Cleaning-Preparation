import 'package:material_ui/material_ui.dart';

import '../utils/app_theme.dart';

class TaskSummary extends StatelessWidget {
  const TaskSummary({
    super.key,
    required this.totalTasks,
    required this.completedTasks,
    required this.remainingTasks,
    required this.progress,
  });

  final int totalTasks;
  final int completedTasks;
  final int remainingTasks;
  final double progress;

  @override
  Widget build(BuildContext context) {
    final int percent = (progress * 100).round();

    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: AppColors.surface,
        borderRadius: BorderRadius.circular(16),
        border: Border.all(
          color: AppColors.secondaryText.withValues(alpha: 0.12),
        ),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: <Widget>[
          Row(
            children: <Widget>[
              _SummaryValue(
                label: 'Total',
                value: totalTasks.toString(),
                valueKey: const Key('total-count'),
                valueColor: AppColors.primaryText,
              ),
              const SizedBox(width: 8),
              _SummaryValue(
                label: 'Completed',
                value: completedTasks.toString(),
                valueKey: const Key('completed-count'),
                valueColor: AppColors.completed,
              ),
              const SizedBox(width: 8),
              _SummaryValue(
                label: 'Remaining',
                value: remainingTasks.toString(),
                valueKey: const Key('remaining-count'),
                valueColor: AppColors.accent,
              ),
            ],
          ),
          const SizedBox(height: 14),
          Row(
            children: <Widget>[
              const Text(
                'Progress',
                style: TextStyle(color: AppColors.secondaryText, fontSize: 12),
              ),
              const Spacer(),
              Text(
                '$percent%',
                style: const TextStyle(
                  color: AppColors.accent,
                  fontSize: 12,
                  fontWeight: FontWeight.w700,
                ),
              ),
            ],
          ),
          const SizedBox(height: 8),
          ClipRRect(
            borderRadius: BorderRadius.circular(8),
            child: LinearProgressIndicator(
              value: progress,
              minHeight: 8,
              backgroundColor: AppColors.secondarySurface,
              color: AppColors.accent,
            ),
          ),
        ],
      ),
    );
  }
}

class _SummaryValue extends StatelessWidget {
  const _SummaryValue({
    required this.label,
    required this.value,
    required this.valueKey,
    required this.valueColor,
  });

  final String label;
  final String value;
  final Key valueKey;
  final Color valueColor;

  @override
  Widget build(BuildContext context) {
    return Expanded(
      child: Container(
        padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 10),
        decoration: BoxDecoration(
          color: AppColors.secondarySurface,
          borderRadius: BorderRadius.circular(12),
        ),
        child: Column(
          children: <Widget>[
            Text(
              value,
              key: valueKey,
              style: TextStyle(
                color: valueColor,
                fontSize: 20,
                fontWeight: FontWeight.w700,
              ),
            ),
            const SizedBox(height: 2),
            Text(
              label,
              overflow: TextOverflow.ellipsis,
              style: const TextStyle(
                color: AppColors.secondaryText,
                fontSize: 11,
              ),
            ),
          ],
        ),
      ),
    );
  }
}
