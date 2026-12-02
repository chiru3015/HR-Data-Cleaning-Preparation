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
