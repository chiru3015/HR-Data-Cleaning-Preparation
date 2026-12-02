import 'package:material_ui/material_ui.dart';

import 'screens/calculator_screen.dart';
import 'utils/app_theme.dart';

void main() {
  runApp(const TipMateApp());
}

class TipMateApp extends StatelessWidget {
  const TipMateApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'TipMate - Bill and Tip Calculator',
      debugShowCheckedModeBanner: false,
      theme: buildAppTheme(),
      home: const CalculatorScreen(),
    );
  }
}
