import 'package:material_ui/material_ui.dart';

import '../utils/app_theme.dart';
import '../utils/calculator_logic.dart';
import 'app_card.dart';

class PeopleCounterCard extends StatelessWidget {
  const PeopleCounterCard({
    super.key,
    required this.value,
    required this.onDecrease,
    required this.onIncrease,
  });

  final int value;
  final VoidCallback onDecrease;
  final VoidCallback onIncrease;

  @override
  Widget build(BuildContext context) {
    return AppCard(
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: <Widget>[
          const Text(
            'PEOPLE',
            style: TextStyle(
              color: AppColors.mutedText,
              fontSize: 11,
              fontWeight: FontWeight.w700,
              letterSpacing: 1.2,
            ),
          ),
          const SizedBox(height: 8),
          const Text(
            'Split the total bill evenly',
            style: TextStyle(color: AppColors.mutedText, fontSize: 13),
          ),
          const SizedBox(height: 18),
          Row(
            children: <Widget>[
              _counterButton(
                icon: Icons.remove,
                tooltip: 'Decrease people count',
                enabled: value > minPeopleCount,
                onPressed: onDecrease,
              ),
              const SizedBox(width: 12),
              Expanded(
                child: Column(
                  children: <Widget>[
                    Text(
                      '$value',
                      style: const TextStyle(
                        color: AppColors.text,
                        fontSize: 26,
                        fontWeight: FontWeight.w800,
                      ),
                    ),
                    Text(
                      value == 1 ? 'person' : 'people',
                      style: const TextStyle(
                        color: AppColors.mutedText,
                        fontSize: 12,
                      ),
                    ),
                  ],
                ),
              ),
              const SizedBox(width: 12),
              _counterButton(
                icon: Icons.add,
                tooltip: 'Increase people count',
                enabled: value < maxPeopleCount,
                onPressed: onIncrease,
              ),
            ],
          ),
        ],
      ),
    );
  }

  Widget _counterButton({
    required IconData icon,
    required String tooltip,
    required bool enabled,
    required VoidCallback onPressed,
  }) {
    return IconButton(
      tooltip: tooltip,
      onPressed: enabled ? onPressed : null,
      icon: Icon(icon, size: 20),
      style: IconButton.styleFrom(
        backgroundColor: AppColors.secondarySurface,
        foregroundColor: AppColors.accent,
        disabledBackgroundColor: AppColors.secondarySurface,
        disabledForegroundColor: AppColors.fadedText,
        minimumSize: const Size(46, 46),
        shape: RoundedRectangleBorder(
          borderRadius: BorderRadius.circular(12),
          side: const BorderSide(color: AppColors.border),
        ),
      ),
    );
  }
}
