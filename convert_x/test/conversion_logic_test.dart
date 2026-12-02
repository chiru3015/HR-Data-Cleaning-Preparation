import 'package:flutter_test/flutter_test.dart';
import 'package:convert_x/models/conversion_category.dart';
import 'package:convert_x/utils/conversion_logic.dart';

void main() {
  group('length conversions', () {
    test('1 kilometer equals 1000 meters', () {
      expect(
        convertValue(ConversionCategory.length, 1, 'km', 'm'),
        closeTo(1000, 1e-9),
      );
    });
    test('1 meter equals 100 centimeters', () {
      expect(
        convertValue(ConversionCategory.length, 1, 'm', 'cm'),
        closeTo(100, 1e-9),
      );
    });
    test('1 inch equals 2.54 centimeters', () {
      expect(
        convertValue(ConversionCategory.length, 1, 'in', 'cm'),
        closeTo(2.54, 1e-9),
      );
    });
    test('same unit returns the same value', () {
      expect(
        convertValue(ConversionCategory.length, 42.5, 'm', 'm'),
        closeTo(42.5, 1e-9),
      );
    });
    test('zero converts to zero', () {
      expect(
        convertValue(ConversionCategory.length, 0, 'km', 'm'),
        closeTo(0, 1e-9),
      );
    });
    test('negative values convert linearly', () {
      expect(
        convertValue(ConversionCategory.length, -1, 'km', 'm'),
        closeTo(-1000, 1e-9),
      );
    });
    test('decimal values convert accurately', () {
      expect(
        convertValue(ConversionCategory.length, 1.5, 'm', 'cm'),
        closeTo(150, 1e-9),
      );
    });
  });

  group('weight conversions', () {
    test('1 kilogram equals 1000 grams', () {
      expect(
        convertValue(ConversionCategory.weight, 1, 'kg', 'g'),
        closeTo(1000, 1e-9),
      );
    });
    test('1 pound equals 453.59237 grams', () {
      expect(
        convertValue(ConversionCategory.weight, 1, 'lb', 'g'),
        closeTo(453.59237, 1e-6),
      );
    });
    test('1 ounce equals 28.349523 grams', () {
      expect(
        convertValue(ConversionCategory.weight, 1, 'oz', 'g'),
        closeTo(28.349523, 1e-6),
      );
    });
    test('same unit returns the same value', () {
      expect(
        convertValue(ConversionCategory.weight, 7, 'g', 'g'),
        closeTo(7, 1e-9),
      );
    });
    test('zero converts to zero', () {
      expect(
        convertValue(ConversionCategory.weight, 0, 'kg', 'g'),
        closeTo(0, 1e-9),
      );
    });
    test('metric ton to gram', () {
      expect(
        convertValue(ConversionCategory.weight, 1, 't', 'g'),
        closeTo(1000000, 1e-9),
      );
    });
  });

  group('temperature conversions', () {
    test('0 C equals 32 F', () {
      expect(
        convertValue(ConversionCategory.temperature, 0, 'C', 'F'),
        closeTo(32, 1e-9),
      );
    });
    test('100 C equals 212 F', () {
      expect(
        convertValue(ConversionCategory.temperature, 100, 'C', 'F'),
        closeTo(212, 1e-9),
      );
    });
    test('0 C equals 273.15 K', () {
      expect(
        convertValue(ConversionCategory.temperature, 0, 'C', 'K'),
        closeTo(273.15, 1e-9),
      );
    });
    test('same unit returns the same value', () {
      expect(
        convertValue(ConversionCategory.temperature, 50, 'C', 'C'),
        closeTo(50, 1e-9),
      );
    });
    test('Fahrenheit to Celsius', () {
      expect(
        convertValue(ConversionCategory.temperature, 32, 'F', 'C'),
        closeTo(0, 1e-9),
      );
    });
    test('Kelvin to Celsius', () {
      expect(
        convertValue(ConversionCategory.temperature, 273.15, 'K', 'C'),
        closeTo(0, 1e-9),
      );
    });
    test('Fahrenheit to Kelvin', () {
      expect(
        convertValue(ConversionCategory.temperature, 32, 'F', 'K'),
        closeTo(273.15, 1e-9),
      );
    });
  });

  group('absolute zero validation', () {
    test('Celsius at absolute zero is allowed', () {
      final v = validateForCategory(
        ConversionCategory.temperature,
        '-273.15',
        'C',
      );
      expect(v.isValid, isTrue);
    });
    test('Celsius below absolute zero is rejected', () {
      final v = validateForCategory(
        ConversionCategory.temperature,
        '-273.16',
        'C',
      );
      expect(v.isValid, isFalse);
      expect(v.errorText, isNotNull);
    });
    test('Fahrenheit below absolute zero is rejected', () {
      final v = validateForCategory(
        ConversionCategory.temperature,
        '-459.68',
        'F',
      );
      expect(v.isValid, isFalse);
    });
    test('Kelvin below zero is rejected', () {
      final v = validateForCategory(
        ConversionCategory.temperature,
        '-0.1',
        'K',
      );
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
      final v = validateForCategory(
        ConversionCategory.length,
        '',
        'm',
        showEmptyError: true,
      );
      expect(v.errorText, 'Enter a value to convert.');
    });
    test('invalid numeric input errors', () {
      final v = validateForCategory(ConversionCategory.length, 'abc', 'm');
      expect(v.isValid, isFalse);
      expect(v.errorText, 'Enter a valid number.');
    });
    test('NaN and Infinity are rejected', () {
      expect(
        validateForCategory(ConversionCategory.length, 'NaN', 'm').isValid,
        isFalse,
      );
      expect(
        validateForCategory(ConversionCategory.length, 'Infinity', 'm').isValid,
        isFalse,
      );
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
