import 'package:material_ui/material_ui.dart';

class AppColors {
  const AppColors._();

  static const Color background = Color(0xFF080F1D);
  static const Color surface = Color(0xFF101C2D);
  static const Color secondarySurface = Color(0xFF131F32);
  static const Color highlightSurface = Color(0xFF0B1727);
  static const Color accent = Color(0xFF4DE0D0);
  static const Color accentBorder = Color(0x804DE0D0);
  static const Color secondaryAccent = Color(0xFF00D9C0);
  static const Color text = Color(0xFFFFFFFF);
  static const Color mutedText = Color(0xFF9BAFC7);
  static const Color fadedText = Color(0xFF6E829C);
  static const Color border = Color(0x264DE0D0);
  static const Color sliderTrack = Color(0x339BAFC7);
  static const Color success = Color(0xFF42DCA7);
  static const Color error = Color(0xFFFF6B6B);
  static const Color shadow = Color(0x66030610);
}

ThemeData buildAppTheme() {
  return ThemeData(
    useMaterial3: true,
    colorScheme: ColorScheme.dark(
      primary: AppColors.accent,
      onPrimary: AppColors.background,
      secondary: AppColors.secondaryAccent,
      onSecondary: AppColors.background,
      surface: AppColors.surface,
      onSurface: AppColors.text,
      error: AppColors.error,
      onError: AppColors.background,
    ),
    scaffoldBackgroundColor: AppColors.background,
    textSelectionTheme: const TextSelectionThemeData(
      cursorColor: AppColors.accent,
      selectionColor: AppColors.accentBorder,
      selectionHandleColor: AppColors.accent,
    ),
    appBarTheme: const AppBarTheme(
      backgroundColor: AppColors.background,
      foregroundColor: AppColors.text,
      elevation: 0,
    ),
  );
}
