# TipMate

TipMate is a lightweight Flutter bill and tip calculator for Android, Windows
Desktop and Chrome Web. It is designed as a premium dark finance dashboard:
enter a bill, choose a tip percentage, set the number of people and read the
updated breakdown immediately.

## Features

- Bill amount `TextField` with a numeric/decimal keyboard on mobile.
- Input validation for empty, invalid, negative, zero and very large amounts.
- Tip `Slider` from 0% to 30% in 1% steps, defaulting to 10%.
- People counter with minus and plus buttons, limited to 1-50 people.
- Immediate recalculation using `setState`.
- Tip amount, total bill and amount per person shown together.
- Amount per person highlighted as the main result.
- Indian Rupee formatting with Indian digit grouping, for example ₹1,00,000.00.
- Reset button that clears the bill and restores 10% tip and 1 person.
- Responsive layout: one column on phones/tablets, two columns on desktop.
- No external state-management or formatting packages.

## Technologies

- Flutter 3.50.1 (stable)
- Dart 3.14.0
- Material widgets from `package:material_ui/material_ui.dart`
- Flutter SDK test and lint tooling only

## Calculation formulas

```text
Tip amount       = bill amount × tip percentage / 100
Total bill       = bill amount + tip amount
Amount per person = total bill / number of people
```

Example: bill ₹1,000, tip 10%, 2 people gives a ₹100.00 tip, a ₹1,100.00
total and ₹550.00 per person. Values are displayed with two decimal places.

Validation rules:

- The bill must be greater than zero and at most ₹1,000,000,000.
- At most two decimal places are accepted in the text field.
- The tip is clamped to 0%-30% and people to 1-50 in the calculation layer.
- Non-finite values such as `NaN` and infinity are never displayed.

## Folder structure

```text
tip_mate/
|-- lib/
|   |-- main.dart                       App entry point and theme
|   |-- screens/
|   |   `-- calculator_screen.dart      State and responsive layout
|   |-- widgets/
|   |   |-- app_card.dart               Shared rounded panel
|   |   |-- bill_input_card.dart        Bill TextField
|   |   |-- tip_slider.dart             Tip Slider
|   |   |-- people_counter.dart         Plus/minus controls
|   |   `-- calculation_result_card.dart
|   `-- utils/
|       |-- app_theme.dart              Colours and ThemeData
|       `-- calculator_logic.dart       Pure calculations and formatting
|-- test/
|   |-- calculator_logic_test.dart      Unit tests
|   `-- widget_test.dart                UI and responsive widget tests
|-- android/                            Android platform configuration
|-- web/                                Web platform configuration
|-- windows/                            Windows desktop configuration
|-- analysis_options.yaml
|-- pubspec.yaml
`-- README.md
```

## Installation

Install the Flutter SDK and make sure `flutter --version` works. Then:

```bash
cd tip_mate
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

The unit tests cover the four required calculation examples, boundary
clamping, validation messages and Indian currency formatting. The widget tests
cover default state, immediate updates, slider changes, people limits, reset,
invalid input and seven logical widths from 320px to 1366px.

## Supported platforms

- Android
- Windows Desktop (requires Visual Studio with the "Desktop development with
  C++" workload to build)
- Chrome Web

## Developer information

TipMate was prepared as a student internship project with a focus on readable,
beginner-friendly Flutter code. The application intentionally uses only
`StatefulWidget` and `setState` for state updates.
