import 'package:material_ui/material_ui.dart';

import '../utils/app_theme.dart';

/// A rounded panel used by every section of the dashboard.
class AppCard extends StatelessWidget {
  const AppCard({
    super.key,
    required this.child,
    this.accented = false,
    this.padding = const EdgeInsets.all(20),
  });

  final Widget child;
  final bool accented;
  final EdgeInsetsGeometry padding;

  @override
  Widget build(BuildContext context) {
    return Container(
      width: double.infinity,
      padding: padding,
      decoration: BoxDecoration(
        color: accented ? AppColors.secondarySurface : AppColors.surface,
        borderRadius: BorderRadius.circular(20),
        border: Border.all(
          color: accented ? AppColors.accentBorder : AppColors.border,
        ),
        boxShadow: const <BoxShadow>[
          BoxShadow(
            color: AppColors.shadow,
            blurRadius: 18,
            offset: Offset(0, 8),
          ),
        ],
      ),
      child: child,
    );
  }
}
