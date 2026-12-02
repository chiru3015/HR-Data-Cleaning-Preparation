# ConvertX

ConvertX is a lightweight Flutter unit converter for Android, Windows Desktop
and Chrome Web. It is designed as a premium dark utility dashboard: choose a
category, enter a value, pick source and target units and read the converted
result instantly.

## Features

- Home screen with three category cards: Length, Weight and Temperature.
- One shared, reusable converter screen for all three categories.
- `Navigator.push()` and `Navigator.pop()` for navigation.
- `DropdownButtonFormField` for source and target units.
- Swap units button and Reset button.
- Live conversion using `setState`.
- Input validation for empty, invalid, non-finite, large and out-of-range values.
- Temperature values below absolute zero are rejected.
- Responsive layout for phones, tablets and desktops.
- No external state-management or conversion packages.

## Technologies

- Flutter 3.50.1 (stable)
- Dart 3.14.0
- Material widgets from the Flutter SDK
- Flutter SDK test and lint tooling only

## Conversion formulas

Length (base unit: metre):

```text
Converted Value = Input Value x Source Unit Factor / Target Unit Factor
```

Weight (base unit: gram):

```text
Converted Value = Input Value x Source Unit Factor / Target Unit Factor
```

Temperature:

```text
°F = (°C x 9/5) + 32
°C = (°F - 32) x 5/9
K  = °C + 273.15
°C = K - 273.15
```

Examples:

- 1 kilometer = 1000 meters
- 1 meter = 100 centimeters
- 1 inch = 2.54 centimeters
- 1 kilogram = 1000 grams
- 1 pound = 453.59237 grams
- 1 ounce = 28.349523 grams
- 0 °C = 32 °F
- 100 °C = 212 °F
- 0 °C = 273.15 K

## Folder structure

```text
convert_x/
|-- lib/
|   |-- main.dart
|   |-- models/
|   |   `-- conversion_category.dart
|   |-- screens/
|   |   |-- home_screen.dart
|   |   `-- converter_screen.dart
|   |-- widgets/
|   |   |-- app_card.dart
|   |   |-- category_card.dart
|   |   |-- unit_dropdown.dart
|   |   `-- conversion_result_card.dart
|   `-- utils/
|       |-- app_theme.dart
|       `-- conversion_logic.dart
|-- test/
|   |-- conversion_logic_test.dart
|   |-- navigation_test.dart
|   `-- widget_test.dart
|-- android/
|-- web/
|-- windows/
|-- analysis_options.yaml
|-- pubspec.yaml
`-- README.md
```

## Installation

Install the Flutter SDK and make sure `flutter --version` works. Then:

```bash
cd convert_x
flutter pub get
```

No API keys, internet data sources or additional packages are required.

## Running the app

```bash
# Windows desktop
flutter run -d windows

# Chrome web
flutter run -d chrome

# A connected Android device or emulator
flutter run -d <device-id>
```

Use `flutter devices` to list available targets.

## Testing and validation

```bash
flutter pub get
dart format lib test
flutter analyze
flutter test
```

Unit tests cover all length, weight and temperature conversions, validation,
formatting and unit swapping. Widget tests cover home loading, category cards,
navigation, back navigation, dropdowns, result updates, reset and seven logical
widths from 320px to 1366px.

## Supported platforms

- Android (requires Android SDK and a compatible JDK)
- Windows Desktop (requires Visual Studio with the "Desktop development with
  C++" workload to build)
- Chrome Web

## Developer information

ConvertX was prepared as a student internship project with a focus on readable,
beginner-friendly Flutter code. The application intentionally uses only
`StatefulWidget` and `setState` for state updates.