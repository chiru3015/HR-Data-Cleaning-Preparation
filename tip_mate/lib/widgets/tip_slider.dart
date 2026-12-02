import 'package:material_ui/material_ui.dart';

import '../utils/app_theme.dart';
import '../utils/calculator_logic.dart';
import 'app_card.dart';

class TipSliderCard extends StatelessWidget {
  const TipSliderCard({
    super.key,
    required this.value,
    required this.onChanged,
  });

  final double value;
  final ValueChanged<double> onChanged;

  @override
  Widget build(BuildContext context) {
    return AppCard(
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: <Widget>[
          Row(
            children: <Widget>[
              const Expanded(
                child: Text(
                  'TIP PERCENTAGE',
                  style: TextStyle(
                    color: AppColors.mutedText,
                    fontSize: 11,
                    fontWeight: FontWeight.w700,
                    letterSpacing: 1.2,
                  ),
                ),
              ),
              Container(
                padding: const EdgeInsets.symmetric(
                  horizontal: 12,
                  vertical: 6,
                ),
                decoration: BoxDecoration(
                  color: AppColors.highlightSurface,
                  borderRadius: BorderRadius.circular(10),
                  border: Border.all(color: AppColors.accentBorder),
                ),
                child: Text(
                  '${value.round()}%',
                  style: const TextStyle(
                    color: AppColors.accent,
                    fontSize: 18,
                    fontWeight: FontWeight.w800,
                  ),
                ),
              ),
            ],
          ),
          const SizedBox(height: 10),
          const Text(
            'Choose how much to add as a tip',
            style: TextStyle(color: AppColors.mutedText, fontSize: 13),
          ),
          Slider(
            value: value,
            min: minTipPercent,
            max: maxTipPercent,
            divisions: (maxTipPercent - minTipPercent).round(),
            label: '${value.round()}%',
            onChanged: onChanged,
            activeColor: AppColors.accent,
            inactiveColor: AppColors.sliderTrack,
            thumbColor: AppColors.accent,
          ),
          const Padding(
            padding: EdgeInsets.symmetric(horizontal: 4),
            child: Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: <Widget>[
                Text(
                  '0%',
                  style: TextStyle(color: AppColors.fadedText, fontSize: 11),
                ),
                Text(
                  '30%',
                  style: TextStyle(color: AppColors.fadedText, fontSize: 11),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }
}
