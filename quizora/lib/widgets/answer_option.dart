import 'package:material_ui/material_ui.dart';

import '../utils/app_theme.dart';

enum AnswerState { none, selected, correct, incorrect }

class AnswerOption extends StatelessWidget {
  const AnswerOption({
    super.key,
    required this.text,
    required this.onTap,
    this.state = AnswerState.none,
    this.disabled = false,
  });

  final String text;
  final VoidCallback? onTap;
  final AnswerState state;
  final bool disabled;

  Color _borderColor() {
    switch (state) {
      case AnswerState.selected:
        return AppColors.secondaryAccent;
      case AnswerState.correct:
        return AppColors.correct;
      case AnswerState.incorrect:
        return AppColors.incorrect;
      case AnswerState.none:
        return AppColors.border;
    }
  }

  Color _backgroundColor() {
    switch (state) {
      case AnswerState.selected:
        return AppColors.secondaryAccent.withValues(alpha: 0.12);
      case AnswerState.correct:
        return AppColors.correct.withValues(alpha: 0.12);
      case AnswerState.incorrect:
        return AppColors.incorrect.withValues(alpha: 0.12);
      case AnswerState.none:
        return AppColors.card;
    }
  }

  IconData? _trailingIcon() {
    switch (state) {
      case AnswerState.correct:
        return Icons.check_circle;
      case AnswerState.incorrect:
        return Icons.cancel;
      default:
        return null;
    }
  }

  Color _trailingColor() {
    switch (state) {
      case AnswerState.correct:
        return AppColors.correct;
      case AnswerState.incorrect:
        return AppColors.incorrect;
      default:
        return AppColors.secondaryText;
    }
  }

  @override
  Widget build(BuildContext context) {
    final icon = _trailingIcon();
    return Padding(
      padding: const EdgeInsets.only(bottom: 8),
      child: Material(
        color: _backgroundColor(),
        borderRadius: BorderRadius.circular(14),
        child: InkWell(
          borderRadius: BorderRadius.circular(14),
          onTap: disabled ? null : onTap,
          child: Container(
            padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 14),
            decoration: BoxDecoration(
              borderRadius: BorderRadius.circular(14),
              border: Border.all(color: _borderColor(), width: 1.5),
            ),
            child: Row(
              children: [
                Expanded(
                  child: Text(
                    text,
                    style: const TextStyle(
                      color: AppColors.text,
                      fontSize: 15,
                      fontWeight: FontWeight.w500,
                    ),
                  ),
                ),
                if (icon != null) ...[
                  const SizedBox(width: 8),
                  Icon(icon, color: _trailingColor(), size: 22),
                ],
              ],
            ),
          ),
        ),
      ),
    );
  }
}
