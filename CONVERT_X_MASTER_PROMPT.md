# MASTER PROMPT – ConvertX (Unit Converter)

Paste everything below this line into OpenCode as a single prompt.

---

You are an expert Flutter developer. Implement the complete Flutter application described below in a new project folder named `convert_x` inside the current working directory. Do not modify any other project folders. Work step by step but deliver the full application in this single task.

## 1. Project Information

- Project folder: `convert_x`
- Application name: ConvertX
- Framework: Flutter (stable), Dart SDK ^3.14.0
- Target platforms: Android, Chrome Web, Windows Desktop
- Development OS: Windows 11
- Design style: Premium Dark Utility Dashboard
- Use only standard Flutter packages. Do NOT add `material_ui` or any other third-party package. Use `package:flutter/material.dart`.

## 2. Color Palette (exact)

- Background: #080F1D
- Main surface: #101C2D
- Secondary surface: #131F32
- Accent: #4DE0D0
- Secondary accent: #00D9C0
- Primary text: #FFFFFF
- Secondary text: #9BAFC7
- Faded text: #6E829C
- Border: #264DE0D0 (15% accent)
- Accent border: #804DE0D0 (50% accent)
- Error: #FFFF6B6B
- Success: #42DCA7
- Shadow: #66030610

## 3. Required Folder Structure

```
convert_x/
|-- lib/
|   |-- main.dart
|   |-- models/
|   |   |-- conversion_category.dart
|   |-- screens/
|   |   |-- home_screen.dart
|   |   |-- converter_screen.dart
|   |-- widgets/
|   |   |-- app_card.dart
|   |   |-- category_card.dart
|   |   |-- unit_dropdown.dart
|   |   |-- conversion_result_card.dart
|   |-- utils/
|       |-- app_theme.dart
|       |-- conversion_logic.dart
|-- test/
|   |-- conversion_logic_test.dart
|   |-- navigation_test.dart
|   |-- widget_test.dart
|-- README.md
|-- pubspec.yaml
|-- analysis_options.yaml
```

## 4. pubspec.yaml

```yaml
name: convert_x
description: "ConvertX - a premium dark unit converter for length, weight and temperature."
publish_to: 'none'
version: 1.0.0+1

environment:
  sdk: ^3.14.0

dependencies:
  flutter:
    sdk: flutter

dev_dependencies:
  flutter_test:
    sdk: flutter
  flutter_lints: ^6.0.0

flutter:
  uses-material-design: true
```

## 5. analysis_options.yaml

```yaml
include: package:flutter_lints/flutter.yaml

analyzer:
  exclude:
    - build/**
    - android/**
    - web/**
    - windows/**

linter:
  rules:
```

## 6. File: lib/utils/app_theme.dart

```dart
import 'package:flutter/material.dart';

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
```

## 7. File: lib/models/conversion_category.dart

```dart
import 'package:flutter/material.dart';

enum ConversionCategory { length, weight, temperature }

extension ConversionCategoryX on ConversionCategory {
  String get title {
    switch (this) {
      case ConversionCategory.length:
        return 'Length Converter';
      case ConversionCategory.weight:
        return 'Weight Converter';
      case ConversionCategory.temperature:
        return 'Temperature Converter';
    }
  }

  String get shortLabel {
    switch (this) {
      case ConversionCategory.length:
        return 'Length';
      case ConversionCategory.weight:
        return 'Weight';
      case ConversionCategory.temperature:
        return 'Temperature';
    }
  }

  String get description {
    switch (this) {
      case ConversionCategory.length:
        return 'Millimetres to miles and everything in between.';
      case ConversionCategory.weight:
        return 'Milligrams to metric tons, plus ounces and pounds.';
      case ConversionCategory.temperature:
        return 'Celsius, Fahrenheit and Kelvin conversions.';
    }
  }

  IconData get icon {
    switch (this) {
      case ConversionCategory.length:
        return Icons.straighten;
      case ConversionCategory.weight:
        return Icons.scale;
      case ConversionCategory.temperature:
        return Icons.thermostat;
    }
  }
}
```

## 8. File: lib/utils/conversion_logic.dart

```dart
import '../models/conversion_category.dart';

class ConversionUnit {
  const ConversionUnit({required this.symbol, required this.label});

  final String symbol;
  final String label;

  @override
  bool operator ==(Object other) =>
      other is ConversionUnit && other.symbol == symbol;

  @override
  int get hashCode => symbol.hashCode;
}

const Map<ConversionCategory, List<ConversionUnit>> categoryUnits = {
  ConversionCategory.length: <ConversionUnit>[
    ConversionUnit(symbol: 'mm', label: 'Millimeter (mm)'),
    ConversionUnit(symbol: 'cm', label: 'Centimeter (cm)'),
    ConversionUnit(symbol: 'm', label: 'Meter (m)'),
    ConversionUnit(symbol: 'km', label: 'Kilometer (km)'),
    ConversionUnit(symbol: 'in', label: 'Inch (in)'),
    ConversionUnit(symbol: 'ft', label: 'Foot (ft)'),
    ConversionUnit(symbol: 'yd', label: 'Yard (yd)'),
    ConversionUnit(symbol: 'mi', label: 'Mile (mi)'),
  ],
  ConversionCategory.weight: <ConversionUnit>[
    ConversionUnit(symbol: 'mg', label: 'Milligram (mg)'),
    ConversionUnit(symbol: 'g', label: 'Gram (g)'),
    ConversionUnit(symbol: 'kg', label: 'Kilogram (kg)'),
    ConversionUnit(symbol: 't', label: 'Metric Ton (t)'),
    ConversionUnit(symbol: 'oz', label: 'Ounce (oz)'),
    ConversionUnit(symbol: 'lb', label: 'Pound (lb)'),
  ],
  ConversionCategory.temperature: <ConversionUnit>[
    ConversionUnit(symbol: 'C', label: 'Celsius (°C)'),
    ConversionUnit(symbol: 'F', label: 'Fahrenheit (°F)'),
    ConversionUnit(symbol: 'K', label: 'Kelvin (K)'),
  ],
};

const Map<String, double> lengthFactors = <String, double>{
  'mm': 0.001,
  'cm': 0.01,
  'm': 1.0,
  'km': 1000.0,
  'in': 0.0254,
  'ft': 0.3048,
  'yd': 0.9144,
  'mi': 1609.344,
};

const Map<String, double> weightFactors = <String, double>{
  'mg': 0.001,
  'g': 1.0,
  'kg': 1000.0,
  't': 1000000.0,
  'oz': 28.349523125,
  'lb': 453.59237,
};

const double maxInputValue = 1e12;

class InputValidation {
  const InputValidation({this.value, this.errorText});

  final double? value;
  final String? errorText;

  bool get isValid => value != null && errorText == null;
}

double convertLength(double value, String from, String to) {
  final double fromFactor = lengthFactors[from] ?? 1.0;
  final double toFactor = lengthFactors[to] ?? 1.0;
  return value * fromFactor / toFactor;
}

double convertWeight(double value, String from, String to) {
  final double fromFactor = weightFactors[from] ?? 1.0;
  final double toFactor = weightFactors[to] ?? 1.0;
  return value * fromFactor / toFactor;
}

double convertTemperature(double value, String from, String to) {
  double celsius;
  switch (from) {
    case 'C':
      celsius = value;
      break;
    case 'F':
      celsius = (value - 32) * 5 / 9;
      break;
    case 'K':
      celsius = value - 273.15;
      break;
    default:
      celsius = value;
  }
  switch (to) {
    case 'C':
      return celsius;
    case 'F':
      return celsius * 9 / 5 + 32;
    case 'K':
      return celsius + 273.15;
    default:
      return celsius;
  }
}

double convertValue(
  ConversionCategory category,
  double value,
  String from,
  String to,
) {
  switch (category) {
    case ConversionCategory.length:
      return convertLength(value, from, to);
    case ConversionCategory.weight:
      return convertWeight(value, from, to);
    case ConversionCategory.temperature:
      return convertTemperature(value, from, to);
  }
}

double absoluteZeroFor(String unit) {
  switch (unit) {
    case 'C':
      return -273.15;
    case 'F':
      return -459.67;
    case 'K':
      return 0.0;
    default:
      return double.negativeInfinity;
  }
}

String _temperatureSymbol(String unit) {
  switch (unit) {
    case 'C':
      return '°C';
    case 'F':
      return '°F';
    case 'K':
      return 'K';
    default:
      return unit;
  }
}

InputValidation validateInput(
  ConversionCategory category,
  String rawValue, {
  bool showEmptyError = false,
}) {
  final String value = rawValue.trim();
  if (value.isEmpty) {
    return InputValidation(
      errorText: showEmptyError ? 'Enter a value to convert.' : null,
    );
  }
  final double? parsed = double.tryParse(value);
  if (parsed == null || !parsed.isFinite) {
    return const InputValidation(errorText: 'Enter a valid number.');
  }
  if (parsed.abs() > maxInputValue) {
    return const InputValidation(
      errorText: 'Value is too large. Maximum is 1e12.',
    );
  }
  return InputValidation(value: parsed);
}

InputValidation validateTemperatureInput(
  String rawValue,
  String sourceUnit, {
  bool showEmptyError = false,
}) {
  final InputValidation base = validateInput(
    ConversionCategory.temperature,
    rawValue,
    showEmptyError: showEmptyError,
  );
  if (base.value == null) {
    return base;
  }
  final double minimum = absoluteZeroFor(sourceUnit);
  if (base.value! < minimum) {
    return InputValidation(
      errorText:
          'Temperature cannot be below absolute zero '
          '(${formatNumber(minimum)} ${_temperatureSymbol(sourceUnit)}).',
    );
  }
  return base;
}

InputValidation validateForCategory(
  ConversionCategory category,
  String rawValue,
  String sourceUnit, {
  bool showEmptyError = false,
}) {
  if (category == ConversionCategory.temperature) {
    return validateTemperatureInput(
      rawValue,
      sourceUnit,
      showEmptyError: showEmptyError,
    );
  }
  return validateInput(category, rawValue, showEmptyError: showEmptyError);
}

String formatNumber(double value) {
  if (!value.isFinite) {
    return '0';
  }
  if (value == 0) {
    return '0';
  }
  String text = value.toStringAsFixed(6);
  if (text.contains('.')) {
    text = text.replaceFirst(RegExp(r'0+$'), '');
    if (text.endsWith('.')) {
      text = text.substring(0, text.length - 1);
    }
  }
  if (text.length > 18) {
    return value.toStringAsExponential(6);
  }
  return text;
}

(String, String) swapUnits(String source, String target) => (target, source);
```

## 9. File: lib/widgets/app_card.dart

```dart
import 'package:flutter/material.dart';

import '../utils/app_theme.dart';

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
```

## 10. File: lib/widgets/category_card.dart

```dart
import 'package:flutter/material.dart';

import '../models/conversion_category.dart';
import '../utils/app_theme.dart';

class CategoryCard extends StatelessWidget {
  const CategoryCard({
    super.key,
    required this.category,
    required this.onTap,
  });

  final ConversionCategory category;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) {
    return Material(
      color: Colors.transparent,
      child: InkWell(
        onTap: onTap,
        borderRadius: BorderRadius.circular(20),
        child: Container(
          padding: const EdgeInsets.all(20),
          decoration: BoxDecoration(
            color: AppColors.surface,
            borderRadius: BorderRadius.circular(20),
            border: Border.all(color: AppColors.border),
            boxShadow: const <BoxShadow>[
              BoxShadow(
                color: AppColors.shadow,
                blurRadius: 18,
                offset: Offset(0, 8),
              ),
            ],
          ),
          child: Row(
            children: <Widget>[
              Container(
                width: 52,
                height: 52,
                decoration: BoxDecoration(
                  color: AppColors.secondarySurface,
                  borderRadius: BorderRadius.circular(16),
                  border: Border.all(color: AppColors.accentBorder),
                ),
                child: Icon(category.icon, color: AppColors.accent, size: 26),
              ),
              const SizedBox(width: 16),
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: <Widget>[
                    Text(
                      category.shortLabel,
                      style: const TextStyle(
                        color: AppColors.text,
                        fontSize: 18,
                        fontWeight: FontWeight.w700,
                      ),
                    ),
                    const SizedBox(height: 4),
                    Text(
                      category.description,
                      style: const TextStyle(
                        color: AppColors.mutedText,
                        fontSize: 13,
                      ),
                    ),
                  ],
                ),
              ),
              const Icon(
                Icons.arrow_forward_ios,
                color: AppColors.fadedText,
                size: 16,
              ),
            ],
          ),
        ),
      ),
    );
  }
}
```

## 11. File: lib/widgets/unit_dropdown.dart

```dart
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';

import '../utils/app_theme.dart';
import '../utils/conversion_logic.dart';

class UnitDropdown extends StatelessWidget {
  const UnitDropdown({
    super.key,
    required this.label,
    required this.value,
    required this.units,
    required this.onChanged,
  });

  final String label;
  final String value;
  final List<ConversionUnit> units;
  final ValueChanged<String?> onChanged;

  @override
  Widget build(BuildContext context) {
    return DropdownButtonFormField<String>(
      value: value,
      isExpanded: true,
      items: units
          .map(
            (ConversionUnit unit) => DropdownMenuItem<String>(
              value: unit.symbol,
              child: Text(unit.label),
            ),
          )
          .toList(),
      onChanged: onChanged,
      decoration: InputDecoration(
        labelText: label,
        labelStyle: const TextStyle(color: AppColors.mutedText),
        filled: true,
        fillColor: AppColors.secondarySurface,
        contentPadding: const EdgeInsets.symmetric(horizontal: 16, vertical: 14),
        border: _border(AppColors.border),
        enabledBorder: _border(AppColors.border),
        focusedBorder: _border(AppColors.accent, width: 1.6),
      ),
      dropdownColor: AppColors.secondarySurface,
      style: const TextStyle(color: AppColors.text, fontSize: 15),
      iconEnabledColor: AppColors.accent,
    );
  }

  OutlineInputBorder _border(Color color, {double width = 1}) {
    return OutlineInputBorder(
      borderRadius: BorderRadius.circular(14),
      borderSide: BorderSide(color: color, width: width),
    );
  }
}
```

(Note: `flutter/services.dart` import is unused in this file; omit it.)

## 12. File: lib/widgets/conversion_result_card.dart

```dart
import 'package:flutter/material.dart';

import 'app_card.dart';
import '../utils/app_theme.dart';

class ConversionResultCard extends StatelessWidget {
  const ConversionResultCard({
    super.key,
    required this.resultText,
    required this.hasResult,
    required this.sourceLabel,
    required this.targetLabel,
    required this.onReset,
  });

  final String? resultText;
  final bool hasResult;
  final String sourceLabel;
  final String targetLabel;
  final VoidCallback onReset;

  @override
  Widget build(BuildContext context) {
    return AppCard(
      accented: true,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: <Widget>[
          Row(
            children: <Widget>[
              const Icon(Icons.analytics_outlined, color: AppColors.accent, size: 18),
              const SizedBox(width: 8),
              const Expanded(
                child: Text(
                  'CONVERSION RESULT',
                  style: TextStyle(
                    color: AppColors.mutedText,
                    fontSize: 11,
                    fontWeight: FontWeight.w700,
                    letterSpacing: 1.2,
                  ),
                ),
              ),
            ],
          ),
          const SizedBox(height: 20),
          Container(
            padding: const EdgeInsets.all(18),
            decoration: BoxDecoration(
              color: AppColors.highlightSurface,
              borderRadius: BorderRadius.circular(16),
              border: Border.all(color: AppColors.accentBorder),
            ),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: <Widget>[
                Text(
                  targetLabel,
                  style: const TextStyle(
                    color: AppColors.mutedText,
                    fontSize: 11,
                    fontWeight: FontWeight.w700,
                    letterSpacing: 1.2,
                  ),
                ),
                const SizedBox(height: 8),
                FittedBox(
                  fit: BoxFit.scaleDown,
                  alignment: Alignment.centerLeft,
                  child: Text(
                    hasResult ? resultText! : '—',
                    style: const TextStyle(
                      color: AppColors.accent,
                      fontSize: 34,
                      fontWeight: FontWeight.w800,
                    ),
                  ),
                ),
                const SizedBox(height: 6),
                Text(
                  hasResult
                      ? 'Converted from $sourceLabel'
                      : 'Enter a valid value to see the result.',
                  style: const TextStyle(color: AppColors.mutedText, fontSize: 12),
                ),
              ],
            ),
          ),
          const SizedBox(height: 24),
          OutlinedButton.icon(
            onPressed: onReset,
            icon: const Icon(Icons.restart_alt, size: 18),
            label: const Text('Reset'),
            style: OutlinedButton.styleFrom(
              foregroundColor: AppColors.text,
              backgroundColor: AppColors.secondarySurface,
              side: const BorderSide(color: AppColors.border),
              minimumSize: const Size.fromHeight(48),
              shape: RoundedRectangleBorder(
                borderRadius: BorderRadius.circular(12),
              ),
              textStyle: const TextStyle(fontSize: 14, fontWeight: FontWeight.w600),
            ),
          ),
        ],
      ),
    );
  }
}
```

IMPORTANT: Replace `AppCardImport` with `AppCard` and add import `import 'app_card.dart';` (same widgets folder) or `import '../widgets/app_card.dart';` depending on file location. Since this file is in `lib/widgets/`, use `import 'app_card.dart';`.

## 13. File: lib/screens/home_screen.dart

```dart
import 'package:flutter/material.dart';

import '../models/conversion_category.dart';
import '../utils/app_theme.dart';
import '../widgets/category_card.dart';
import 'converter_screen.dart';

class HomeScreen extends StatelessWidget {
  const HomeScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: AppColors.background,
      body: SafeArea(
        child: LayoutBuilder(
          builder: (BuildContext context, BoxConstraints constraints) {
            final bool isWide = constraints.maxWidth >= 768;
            final double horizontalPadding = constraints.maxWidth < 400 ? 16 : 24;

            return SingleChildScrollView(
              padding: EdgeInsets.symmetric(
                horizontal: horizontalPadding,
                vertical: 24,
              ),
              child: Center(
                child: ConstrainedBox(
                  constraints: const BoxConstraints(maxWidth: 1100),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.stretch,
                    children: <Widget>[
                      _buildHeader(),
                      const SizedBox(height: 12),
                      const Text(
                        'Convert anything, instantly.',
                        style: TextStyle(
                          color: AppColors.text,
                          fontSize: 26,
                          fontWeight: FontWeight.w800,
                        ),
                      ),
                      const SizedBox(height: 6),
                      const Text(
                        'Choose a category to convert between units with live, '
                        'accurate results.',
                        style: TextStyle(color: AppColors.mutedText, fontSize: 14),
                      ),
                      const SizedBox(height: 24),
                      if (isWide)
                        Row(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: <Widget>[
                            Expanded(
                              child: CategoryCard(
                                category: ConversionCategory.length,
                                onTap: () => _open(context, ConversionCategory.length),
                              ),
                            ),
                            const SizedBox(width: 16),
                            Expanded(
                              child: CategoryCard(
                                category: ConversionCategory.weight,
                                onTap: () => _open(context, ConversionCategory.weight),
                              ),
                            ),
                            const SizedBox(width: 16),
                            Expanded(
                              child: CategoryCard(
                                category: ConversionCategory.temperature,
                                onTap: () => _open(context, ConversionCategory.temperature),
                              ),
                            ),
                          ],
                        )
                      else
                        Column(
                          crossAxisAlignment: CrossAxisAlignment.stretch,
                          children: <Widget>[
                            CategoryCard(
                              category: ConversionCategory.length,
                              onTap: () => _open(context, ConversionCategory.length),
                            ),
                            const SizedBox(height: 12),
                            CategoryCard(
                              category: ConversionCategory.weight,
                              onTap: () => _open(context, ConversionCategory.weight),
                            ),
                            const SizedBox(height: 12),
                            CategoryCard(
                              category: ConversionCategory.temperature,
                              onTap: () => _open(context, ConversionCategory.temperature),
                            ),
                          ],
                        ),
                      const SizedBox(height: 24),
                      const Text(
                        'ConvertX keeps conversions accurate and easy to read.',
                        textAlign: TextAlign.center,
                        style: TextStyle(color: AppColors.fadedText, fontSize: 11),
                      ),
                    ],
                  ),
                ),
              ),
            );
          },
        ),
      ),
    );
  }

  void _open(BuildContext context, ConversionCategory category) {
    Navigator.push(
      context,
      MaterialPageRoute<void>(
        builder: (BuildContext context) => ConverterScreen(category: category),
      ),
    );
  }

  Widget _buildHeader() {
    return Row(
      children: <Widget>[
        Container(
          width: 46,
          height: 46,
          decoration: BoxDecoration(
            color: AppColors.secondarySurface,
            borderRadius: BorderRadius.circular(14),
            border: Border.all(color: AppColors.accentBorder),
          ),
          child: const Icon(Icons.swap_horiz, color: AppColors.accent, size: 24),
        ),
        const SizedBox(width: 12),
        const Expanded(
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: <Widget>[
              Text(
                'ConvertX',
                style: TextStyle(
                  color: AppColors.text,
                  fontSize: 22,
                  fontWeight: FontWeight.w800,
                  letterSpacing: 0.3,
                ),
              ),
              SizedBox(height: 2),
              Text(
                'Unit converter',
                style: TextStyle(color: AppColors.mutedText, fontSize: 12),
              ),
            ],
          ),
        ),
      ],
    );
  }
}
```

## 14. File: lib/screens/converter_screen.dart

```dart
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';

import '../models/conversion_category.dart';
import '../utils/app_theme.dart';
import '../utils/conversion_logic.dart';
import '../widgets/app_card.dart';
import '../widgets/conversion_result_card.dart';
import '../widgets/unit_dropdown.dart';

class ConverterScreen extends StatefulWidget {
  const ConverterScreen({super.key, required this.category});

  final ConversionCategory category;

  @override
  State<ConverterScreen> createState() => _ConverterScreenState();
}

class _ConverterScreenState extends State<ConverterScreen> {
  late final List<ConversionUnit> _units =
      categoryUnits[widget.category] ?? <ConversionUnit>[];
  late String _sourceUnit = _units.isNotEmpty ? _units.first.symbol : '';
  late String _targetUnit =
      _units.length > 1 ? _units[1].symbol : (_units.isNotEmpty ? _units.first.symbol : '');

  final TextEditingController _controller = TextEditingController();
  bool _touched = false;

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  void _swapUnits() {
    setState(() {
      final (String nextSource, String nextTarget) = swapUnits(
        _sourceUnit,
        _targetUnit,
      );
      _sourceUnit = nextSource;
      _targetUnit = nextTarget;
    });
  }

  void _reset() {
    setState(() {
      _controller.clear();
      _sourceUnit = _units.isNotEmpty ? _units.first.symbol : '';
      _targetUnit = _units.length > 1
          ? _units[1].symbol
          : (_units.isNotEmpty ? _units.first.symbol : '');
      _touched = false;
    });
  }

  @override
  Widget build(BuildContext context) {
    final InputValidation validation = validateForCategory(
      widget.category,
      _controller.text,
      _sourceUnit,
      showEmptyError: _touched,
    );

    final bool hasResult = validation.isValid;
    String? resultText;
    if (hasResult) {
      final double converted = convertValue(
        widget.category,
        validation.value!,
        _sourceUnit,
        _targetUnit,
      );
      resultText = formatNumber(converted);
    }

    final String sourceLabel = _labelFor(_sourceUnit);
    final String targetLabel = _labelFor(_targetUnit);

    return Scaffold(
      backgroundColor: AppColors.background,
      appBar: AppBar(
        title: Text(widget.category.title),
        leading: IconButton(
          icon: const Icon(Icons.arrow_back),
          tooltip: 'Back',
          onPressed: () => Navigator.pop(context),
        ),
      ),
      body: SafeArea(
        child: LayoutBuilder(
          builder: (BuildContext context, BoxConstraints constraints) {
            final double horizontalPadding = constraints.maxWidth < 400 ? 16 : 24;
            return SingleChildScrollView(
              padding: EdgeInsets.symmetric(
                horizontal: horizontalPadding,
                vertical: 16,
              ),
              keyboardDismissBehavior: ScrollViewKeyboardDismissBehavior.onDrag,
              child: Center(
                child: ConstrainedBox(
                  constraints: const BoxConstraints(maxWidth: 720),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.stretch,
                    children: <Widget>[
                      AppCard(
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: <Widget>[
                            const Text(
                              'VALUE',
                              style: TextStyle(
                                color: AppColors.mutedText,
                                fontSize: 11,
                                fontWeight: FontWeight.w700,
                                letterSpacing: 1.2,
                              ),
                            ),
                            const SizedBox(height: 8),
                            const Text(
                              'Enter the number to convert',
                              style: TextStyle(
                                color: AppColors.mutedText,
                                fontSize: 13,
                              ),
                            ),
                            const SizedBox(height: 18),
                            TextField(
                              controller: _controller,
                              onChanged: (_) => setState(() => _touched = true),
                              keyboardType:
                                  const TextInputType.numberWithOptions(
                                decimal: true,
                                signed: true,
                              ),
                              inputFormatters: <TextInputFormatter>[
                                FilteringTextInputFormatter.allow(
                                  RegExp(r'^-?\d*\.?\d*$'),
                                ),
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
                                hintText: '0',
                                hintStyle: const TextStyle(
                                  color: AppColors.fadedText,
                                  fontSize: 26,
                                  fontWeight: FontWeight.w600,
                                ),
                                errorText: validation.errorText,
                                errorStyle: const TextStyle(
                                  color: AppColors.error,
                                  fontSize: 12,
                                ),
                                contentPadding: const EdgeInsets.symmetric(
                                  horizontal: 16,
                                  vertical: 16,
                                ),
                                border: _inputBorder(AppColors.border),
                                enabledBorder: _inputBorder(AppColors.border),
                                focusedBorder: _inputBorder(
                                  AppColors.accent,
                                  width: 1.6,
                                ),
                                errorBorder: _inputBorder(AppColors.error),
                                focusedErrorBorder: _inputBorder(
                                  AppColors.error,
                                  width: 1.6,
                                ),
                              ),
                            ),
                          ],
                        ),
                      ),
                      const SizedBox(height: 14),
                      AppCard(
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.stretch,
                          children: <Widget>[
                            const Text(
                              'UNITS',
                              style: TextStyle(
                                color: AppColors.mutedText,
                                fontSize: 11,
                                fontWeight: FontWeight.w700,
                                letterSpacing: 1.2,
                              ),
                            ),
                            const SizedBox(height: 14),
                            UnitDropdown(
                              label: 'From',
                              value: _sourceUnit,
                              units: _units,
                              onChanged: (String? value) {
                                if (value == null) return;
                                setState(() => _sourceUnit = value);
                              },
                            ),
                            const SizedBox(height: 12),
                            Center(
                              child: IconButton(
                                tooltip: 'Swap units',
                                onPressed: _swapUnits,
                                icon: const Icon(Icons.swap_vert),
                                style: IconButton.styleFrom(
                                  backgroundColor: AppColors.secondarySurface,
                                  foregroundColor: AppColors.accent,
                                  minimumSize: const Size(44, 44),
                                  shape: RoundedRectangleBorder(
                                    borderRadius: BorderRadius.circular(12),
                                    side: const BorderSide(
                                      color: AppColors.border,
                                    ),
                                  ),
                                ),
                              ),
                            ),
                            const SizedBox(height: 12),
                            UnitDropdown(
                              label: 'To',
                              value: _targetUnit,
                              units: _units,
                              onChanged: (String? value) {
                                if (value == null) return;
                                setState(() => _targetUnit = value);
                              },
                            ),
                          ],
                        ),
                      ),
                      const SizedBox(height: 14),
                      ConversionResultCard(
                        resultText: resultText,
                        hasResult: hasResult,
                        sourceLabel: sourceLabel,
                        targetLabel: targetLabel,
                        onReset: _reset,
                      ),
                    ],
                  ),
                ),
              ),
            );
          },
        ),
      ),
    );
  }

  String _labelFor(String symbol) {
    for (final ConversionUnit unit in _units) {
      if (unit.symbol == symbol) return unit.label;
    }
    return symbol;
  }

  OutlineInputBorder _inputBorder(Color color, {double width = 1}) {
    return OutlineInputBorder(
      borderRadius: BorderRadius.circular(14),
      borderSide: BorderSide(color: color, width: width),
    );
  }
}
```

## 15. File: lib/main.dart

```dart
import 'package:flutter/material.dart';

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
```

## 16. File: lib/widgets/app_card.dart import fix

In `conversion_result_card.dart`, change `AppCardImport` to `AppCard` and add at top:
```dart
import 'app_card.dart';
```

## 17. Tests

### test/conversion_logic_test.dart

```dart
import 'package:flutter_test/flutter_test.dart';
import 'package:convert_x/utils/conversion_logic.dart';

void main() {
  group('length conversions', () {
    test('1 kilometer equals 1000 meters', () {
      expect(convertValue(ConversionCategory.length, 1, 'km', 'm'), closeTo(1000, 1e-9));
    });
    test('1 meter equals 100 centimeters', () {
      expect(convertValue(ConversionCategory.length, 1, 'm', 'cm'), closeTo(100, 1e-9));
    });
    test('1 inch equals 2.54 centimeters', () {
      expect(convertValue(ConversionCategory.length, 1, 'in', 'cm'), closeTo(2.54, 1e-9));
    });
    test('same unit returns the same value', () {
      expect(convertValue(ConversionCategory.length, 42.5, 'm', 'm'), closeTo(42.5, 1e-9));
    });
    test('zero converts to zero', () {
      expect(convertValue(ConversionCategory.length, 0, 'km', 'm'), closeTo(0, 1e-9));
    });
    test('negative values convert linearly', () {
      expect(convertValue(ConversionCategory.length, -1, 'km', 'm'), closeTo(-1000, 1e-9));
    });
    test('decimal values convert accurately', () {
      expect(convertValue(ConversionCategory.length, 1.5, 'm', 'cm'), closeTo(150, 1e-9));
    });
  });

  group('weight conversions', () {
    test('1 kilogram equals 1000 grams', () {
      expect(convertValue(ConversionCategory.weight, 1, 'kg', 'g'), closeTo(1000, 1e-9));
    });
    test('1 pound equals 453.59237 grams', () {
      expect(convertValue(ConversionCategory.weight, 1, 'lb', 'g'), closeTo(453.59237, 1e-6));
    });
    test('1 ounce equals 28.349523 grams', () {
      expect(convertValue(ConversionCategory.weight, 1, 'oz', 'g'), closeTo(28.349523, 1e-6));
    });
    test('same unit returns the same value', () {
      expect(convertValue(ConversionCategory.weight, 7, 'g', 'g'), closeTo(7, 1e-9));
    });
    test('zero converts to zero', () {
      expect(convertValue(ConversionCategory.weight, 0, 'kg', 'g'), closeTo(0, 1e-9));
    });
    test('metric ton to gram', () {
      expect(convertValue(ConversionCategory.weight, 1, 't', 'g'), closeTo(1000000, 1e-9));
    });
  });

  group('temperature conversions', () {
    test('0 C equals 32 F', () {
      expect(convertValue(ConversionCategory.temperature, 0, 'C', 'F'), closeTo(32, 1e-9));
    });
    test('100 C equals 212 F', () {
      expect(convertValue(ConversionCategory.temperature, 100, 'C', 'F'), closeTo(212, 1e-9));
    });
    test('0 C equals 273.15 K', () {
      expect(convertValue(ConversionCategory.temperature, 0, 'C', 'K'), closeTo(273.15, 1e-9));
    });
    test('same unit returns the same value', () {
      expect(convertValue(ConversionCategory.temperature, 50, 'C', 'C'), closeTo(50, 1e-9));
    });
    test('Fahrenheit to Celsius', () {
      expect(convertValue(ConversionCategory.temperature, 32, 'F', 'C'), closeTo(0, 1e-9));
    });
    test('Kelvin to Celsius', () {
      expect(convertValue(ConversionCategory.temperature, 273.15, 'K', 'C'), closeTo(0, 1e-9));
    });
    test('Fahrenheit to Kelvin', () {
      expect(convertValue(ConversionCategory.temperature, 32, 'F', 'K'), closeTo(273.15, 1e-9));
    });
  });

  group('absolute zero validation', () {
    test('Celsius at absolute zero is allowed', () {
      final v = validateForCategory(ConversionCategory.temperature, '-273.15', 'C');
      expect(v.isValid, isTrue);
    });
    test('Celsius below absolute zero is rejected', () {
      final v = validateForCategory(ConversionCategory.temperature, '-273.16', 'C');
      expect(v.isValid, isFalse);
      expect(v.errorText, isNotNull);
    });
    test('Fahrenheit below absolute zero is rejected', () {
      final v = validateForCategory(ConversionCategory.temperature, '-459.68', 'F');
      expect(v.isValid, isFalse);
    });
    test('Kelvin below zero is rejected', () {
      final v = validateForCategory(ConversionCategory.temperature, '-0.1', 'K');
      expect(v.isValid, isFalse);
    });
    test('Kelvin zero is allowed', () {
      final v = validateForCategory(ConversionCategory.temperature, '0', 'K');
      expect(v.isValid, isTrue);
    });
  });

  group('input validation', () {
    test('empty input without touched flag has no error', () {
      final v = validateForCategory(ConversionCategory.length, '', 'm');
      expect(v.value, isNull);
      expect(v.errorText, isNull);
    });
    test('empty input with touched flag errors', () {
      final v = validateForCategory(ConversionCategory.length, '', 'm', showEmptyError: true);
      expect(v.errorText, 'Enter a value to convert.');
    });
    test('invalid numeric input errors', () {
      final v = validateForCategory(ConversionCategory.length, 'abc', 'm');
      expect(v.isValid, isFalse);
      expect(v.errorText, 'Enter a valid number.');
    });
    test('NaN and Infinity are rejected', () {
      expect(validateForCategory(ConversionCategory.length, 'NaN', 'm').isValid, isFalse);
      expect(validateForCategory(ConversionCategory.length, 'Infinity', 'm').isValid, isFalse);
    });
    test('zero is valid for length', () {
      final v = validateForCategory(ConversionCategory.length, '0', 'm');
      expect(v.isValid, isTrue);
      expect(v.value, closeTo(0, 1e-9));
    });
    test('decimal values are valid', () {
      final v = validateForCategory(ConversionCategory.length, '12.5', 'm');
      expect(v.isValid, isTrue);
    });
    test('too large values are rejected', () {
      final v = validateForCategory(ConversionCategory.length, '1e13', 'm');
      expect(v.isValid, isFalse);
    });
    test('negative temperature above absolute zero is valid', () {
      final v = validateForCategory(ConversionCategory.temperature, '-10', 'C');
      expect(v.isValid, isTrue);
    });
  });

  group('formatNumber', () {
    test('trims trailing zeros', () {
      expect(formatNumber(100.0), '100');
      expect(formatNumber(2.5), '2.5');
    });
    test('handles zero', () {
      expect(formatNumber(0), '0');
    });
    test('handles negative', () {
      expect(formatNumber(-3.25), '-3.25');
    });
    test('non-finite returns 0', () {
      expect(formatNumber(double.nan), '0');
      expect(formatNumber(double.infinity), '0');
    });
  });

  group('swapUnits', () {
    test('swaps source and target', () {
      final (String a, String b) = swapUnits('m', 'cm');
      expect(a, 'cm');
      expect(b, 'm');
    });
  });
}
```

### test/navigation_test.dart

```dart
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:convert_x/main.dart';

void main() {
  testWidgets('home screen loads', (WidgetTester tester) async {
    await tester.pumpWidget(const ConvertXApp());
    expect(find.text('ConvertX'), findsOneWidget);
    expect(find.text('Length'), findsOneWidget);
    expect(find.text('Weight'), findsOneWidget);
    expect(find.text('Temperature'), findsOneWidget);
  });

  testWidgets('tapping a category opens the converter', (WidgetTester tester) async {
    await tester.pumpWidget(const ConvertXApp());
    await tester.tap(find.text('Length'));
    await tester.pumpAndSettle();
    expect(find.text('Length Converter'), findsOneWidget);
  });

  testWidgets('back button returns to home', (WidgetTester tester) async {
    await tester.pumpWidget(const ConvertXApp());
    await tester.tap(find.text('Weight'));
    await tester.pumpAndSettle();
    expect(find.text('Weight Converter'), findsOneWidget);
    await tester.tap(find.byIcon(Icons.arrow_back));
    await tester.pumpAndSettle();
    expect(find.text('ConvertX'), findsOneWidget);
  });

  testWidgets('converter shows dropdowns and result card', (WidgetTester tester) async {
    await tester.pumpWidget(const ConvertXApp());
    await tester.tap(find.text('Temperature'));
    await tester.pumpAndSettle();
    expect(find.byType(DropdownButtonFormField<String>), findsNWidgets(2));
    expect(find.text('Reset'), findsOneWidget);
  });
}
```

### test/widget_test.dart

```dart
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';

import 'package:convert_x/main.dart';
import 'package:convert_x/models/conversion_category.dart';
import 'package:convert_x/screens/converter_screen.dart';
import 'package:convert_x/utils/app_theme.dart';

void main() {
  testWidgets('converter updates result on input', (WidgetTester tester) async {
    await tester.pumpWidget(const ConvertXApp());
    await tester.tap(find.text('Length'));
    await tester.pumpAndSettle();

    await tester.enterText(find.byType(TextField), '1000');
    await tester.pump();
    expect(find.text('100'), findsOneWidget);
  });

  testWidgets('swap units changes conversion', (WidgetTester tester) async {
    await tester.pumpWidget(const ConvertXApp());
    await tester.tap(find.text('Length'));
    await tester.pumpAndSettle();

    await tester.enterText(find.byType(TextField), '100');
    await tester.pump();
    await tester.tap(find.byIcon(Icons.swap_vert));
    await tester.pump();
    expect(find.text('1000'), findsOneWidget);
  });

  testWidgets('reset clears input and result', (WidgetTester tester) async {
    await tester.pumpWidget(const ConvertXApp());
    await tester.tap(find.text('Length'));
    await tester.pumpAndSettle();

    await tester.enterText(find.byType(TextField), '1000');
    await tester.pump();
    await tester.tap(find.text('Reset'));
    await tester.pump();
    expect(
      tester.widget<TextField>(find.byType(TextField)).controller!.text,
      isEmpty,
    );
  });

  testWidgets('invalid input shows error message', (WidgetTester tester) async {
    await tester.pumpWidget(const ConvertXApp());
    await tester.tap(find.text('Temperature'));
    await tester.pumpAndSettle();

    await tester.enterText(find.byType(TextField), 'abc');
    await tester.pump();
    // input formatter blocks letters, so try a below-absolute-zero value
    await tester.enterText(find.byType(TextField), '-500');
    await tester.pump();
    expect(find.textContaining('absolute zero'), findsOneWidget);
  });

  for (final double width in <double>[320, 360, 393, 430, 768, 1024, 1366]) {
    testWidgets('home fits at ${width.toInt()}px', (WidgetTester tester) async {
      tester.view.physicalSize = Size(width, 900);
      tester.view.devicePixelRatio = 1;
      addTearDown(tester.view.reset);

      await tester.pumpWidget(const ConvertXApp());
      expect(tester.takeException(), isNull);
    });
  }

  for (final double width in <double>[320, 360, 393, 430, 768, 1024, 1366]) {
    testWidgets('converter fits at ${width.toInt()}px', (WidgetTester tester) async {
      tester.view.physicalSize = Size(width, 900);
      tester.view.devicePixelRatio = 1;
      addTearDown(tester.view.reset);

      await tester.pumpWidget(
        MaterialApp(
          theme: buildAppTheme(),
          home: const ConverterScreen(category: ConversionCategory.length),
        ),
      );
      expect(tester.takeException(), isNull);

      await tester.enterText(find.byType(TextField), '1000');
      await tester.pump();
      expect(tester.takeException(), isNull);
    });
  }
}
```

Note: In widget_test 'converter updates result on input': default source mm, target cm. Entering 1000 mm -> 100 cm. Good. Swap test: 100 mm -> 10 cm? Wait default mm->cm: 100 mm = 10 cm, not 100. Let me recalc: entering 100 (mm) -> cm = 10. After swap (cm->mm): 100 cm = 1000 mm. But the TextField still shows 100, result recomputes to 1000 mm. So expect '1000'. Good (matches test). 

But the first test expects '100' for input 1000 mm->cm. 1000 mm = 100 cm. Good.

## 18. README.md

Write a professional README including: project title, description, features, technologies, folder structure, installation, run commands, testing/validation commands, supported platforms, developer info. Mention no extra packages. Follow the style of the TipMate README but adapted for ConvertX. Include the color palette and conversion formulas.

## 19. Execution Steps (run in order, one at a time)

1. Create the folder structure and files exactly as above.
2. `flutter pub get`
3. `dart format lib test`
4. `flutter analyze`
5. `flutter test`
6. `flutter build web`
7. `flutter build windows` (only if Visual Studio C++ workload is installed; report honestly if missing)
8. `flutter build apk --debug` (only if Android SDK/JDK present; report honestly if missing)
9. Create ZIP archive `convert_x.zip` excluding `build/`, `.dart_tool/`, `.idea/`, machine-specific files.

## 20. Final Report (print at the end)

Report:
1. Project directory.
2. Files created and modified.
3. Features implemented.
4. Conversion test results.
5. Widget test results.
6. Flutter analyze results.
7. Responsive testing results.
8. Web build status.
9. Windows build status.
10. Android build status.
11. ZIP archive location.
12. Remaining limitations.
13. Exact run commands.
14. Submission readiness.

Do not modify any previous project folders. Do not push to GitHub, publish, upload or submit anything without approval. Do not change global SDK settings.

---

End of master prompt.