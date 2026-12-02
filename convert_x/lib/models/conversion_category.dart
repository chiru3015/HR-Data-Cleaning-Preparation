import 'package:material_ui/material_ui.dart';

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
