import 'package:flutter/services.dart';
import 'package:material_ui/material_ui.dart';

import '../utils/app_theme.dart';
import 'app_card.dart';

class BillInputCard extends StatelessWidget {
  const BillInputCard({
    super.key,
    required this.controller,
    required this.errorText,
    required this.onChanged,
  });

  final TextEditingController controller;
  final String? errorText;
  final ValueChanged<String> onChanged;

  @override
  Widget build(BuildContext context) {
    return AppCard(
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: <Widget>[
          const Text(
            'BILL AMOUNT',
            style: TextStyle(
              color: AppColors.mutedText,
              fontSize: 11,
              fontWeight: FontWeight.w700,
              letterSpacing: 1.2,
            ),
          ),
          const SizedBox(height: 8),
          const Text(
            'Enter the total bill before adding a tip',
            style: TextStyle(color: AppColors.mutedText, fontSize: 13),
          ),
          const SizedBox(height: 18),
          TextField(
            controller: controller,
            onChanged: onChanged,
            keyboardType: const TextInputType.numberWithOptions(decimal: true),
            inputFormatters: <TextInputFormatter>[
              FilteringTextInputFormatter.allow(RegExp(r'^\d*\.?\d{0,2}$')),
            ],
            autocorrect: false,
            enableSuggestions: false,
            cursorColor: AppColors.accent,
            style: const TextStyle(
              color: AppColors.text,
              fontSize: 26,
              fontWeight: FontWeight.w700,
            ),
            decoration: InputDecoration(
              filled: true,
              fillColor: AppColors.secondarySurface,
              prefixText: '₹ ',
              prefixStyle: const TextStyle(
                color: AppColors.accent,
                fontSize: 26,
                fontWeight: FontWeight.w700,
              ),
              hintText: '0.00',
              hintStyle: const TextStyle(
                color: AppColors.fadedText,
                fontSize: 26,
                fontWeight: FontWeight.w600,
              ),
              helperText: 'Up to two decimal places',
              helperStyle: const TextStyle(
                color: AppColors.mutedText,
                fontSize: 11,
              ),
              errorText: errorText,
              errorStyle: const TextStyle(color: AppColors.error, fontSize: 12),
              contentPadding: const EdgeInsets.symmetric(
                horizontal: 16,
                vertical: 16,
              ),
              border: _inputBorder(AppColors.border),
              enabledBorder: _inputBorder(AppColors.border),
              focusedBorder: _inputBorder(AppColors.accent, width: 1.6),
              errorBorder: _inputBorder(AppColors.error),
              focusedErrorBorder: _inputBorder(AppColors.error, width: 1.6),
            ),
          ),
        ],
      ),
    );
  }

  OutlineInputBorder _inputBorder(Color color, {double width = 1}) {
    return OutlineInputBorder(
      borderRadius: BorderRadius.circular(14),
      borderSide: BorderSide(color: color, width: width),
    );
  }
}
