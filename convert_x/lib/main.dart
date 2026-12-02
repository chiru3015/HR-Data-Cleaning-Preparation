import 'package:material_ui/material_ui.dart';

import 'screens/home_screen.dart';
import 'utils/app_theme.dart';

void main() {
  runApp(const ConvertXApp());
}

class ConvertXApp extends StatelessWidget {
  const ConvertXApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'ConvertX - Unit Converter',
      debugShowCheckedModeBanner: false,
      theme: buildAppTheme(),
      home: const HomeScreen(),
    );
  }
}
