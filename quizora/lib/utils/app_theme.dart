import 'package:material_ui/material_ui.dart';

class AppColors {
  const AppColors._();

  static const Color background = Color(0xFF080F1D);
  static const Color secondaryBackground = Color(0xFF101B2D);
  static const Color card = Color(0xFF142238);
  static const Color primaryTeal = Color(0xFF14B8A6);
  static const Color secondaryAccent = Color(0xFF38BDF8);
  static const Color text = Color(0xFFF8FAFC);
  static const Color secondaryText = Color(0xFF94A3B8);
  static const Color correct = Color(0xFF22C55E);
  static const Color incorrect = Color(0xFFEF4444);
  static const Color border = Color(0x3338BDF8);
}

ThemeData buildAppTheme() {
  return ThemeData(
    useMaterial3: true,
    colorScheme: ColorScheme.dark(
      primary: AppColors.primaryTeal,
      onPrimary: AppColors.background,
      secondary: AppColors.secondaryAccent,
      onSecondary: AppColors.background,
      surface: AppColors.card,
      onSurface: AppColors.text,
      error: AppColors.incorrect,
      onError: AppColors.background,
    ),
    scaffoldBackgroundColor: AppColors.background,
    textTheme: const TextTheme(
      headlineLarge: TextStyle(
        color: AppColors.text,
        fontWeight: FontWeight.w700,
      ),
      headlineMedium: TextStyle(
        color: AppColors.text,
        fontWeight: FontWeight.w700,
      ),
      titleLarge: TextStyle(color: AppColors.text, fontWeight: FontWeight.w600),
      bodyLarge: TextStyle(color: AppColors.text),
      bodyMedium: TextStyle(color: AppColors.secondaryText),
    ),
  );
}
