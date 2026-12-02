import 'package:material_ui/material_ui.dart';

/// Shared colors used throughout the DevProfile interface.
class AppColors {
  const AppColors._();

  static const Color background = Color(0xFF080F1D);
  static const Color card = Color(0xFF101C2D);
  static const Color surface = Color(0xFF131F32);
  static const Color accent = Color(0xFF4DE0D0);
  static const Color accentSecondary = Color(0xFF00D9C0);
  static const Color primaryText = Color(0xFFFFFFFF);
  static const Color secondaryText = Color(0xFF9BAFC7);
}

/// Central theme definition for the application.
class AppTheme {
  const AppTheme._();

  static ThemeData get dark {
    return ThemeData(
      useMaterial3: true,
      colorScheme: ColorScheme.dark(
        primary: AppColors.accent,
        secondary: AppColors.accentSecondary,
        surface: AppColors.card,
        onPrimary: AppColors.background,
        onSurface: AppColors.primaryText,
      ),
      scaffoldBackgroundColor: AppColors.background,
      iconTheme: const IconThemeData(color: AppColors.accent, size: 22),
    );
  }
}
