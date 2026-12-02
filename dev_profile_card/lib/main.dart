import 'package:material_ui/material_ui.dart';

import 'screens/profile_screen.dart';
import 'theme/app_theme.dart';

void main() {
  runApp(const DevProfileApp());
}

/// Root widget of the application.
class DevProfileApp extends StatelessWidget {
  const DevProfileApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      debugShowCheckedModeBanner: false,
      title: 'DevProfile',
      theme: AppTheme.dark,
      home: const ProfileScreen(),
    );
  }
}
