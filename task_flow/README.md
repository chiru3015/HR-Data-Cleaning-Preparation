# TaskFlow

TaskFlow is a lightweight, responsive to-do list application built with Flutter. It demonstrates core Flutter widgets, simple state management with `setState`, and a clean dark productivity dashboard design.

## Features

- Add tasks with a button or the keyboard's Done action.
- Trim whitespace and reject empty input with a helpful message.
- View total, completed, and remaining task counts.
- See completion progress in a progress indicator.
- Mark tasks complete or pending again using checkboxes.
- Swipe tasks left to delete them.
- Undo a deletion with a SnackBar action.
- Clear only completed tasks.
- Show a friendly empty state when the list is empty.
- Adapt to mobile, tablet, and desktop widths.

## Technologies Used

- Flutter 3.50.1
- Dart 3.14.0
- `material_ui` (the Material widget library used by this Flutter SDK)
- `flutter_lints` for static analysis

No database, authentication, state-management framework, or heavy third-party packages are used. Tasks are held in memory for the current session.

## Flutter Concepts Demonstrated

- `ListView.builder`
- `TextField` and keyboard submission
- `Checkbox`
- `Dismissible` with a delete background
- `setState`
- A simple Dart data model with `copyWith`
- `Column`, `Row`, `Container`, `Text`, `Expanded`, `Flexible`
- `LayoutBuilder`, `ConstrainedBox`, and `SingleChildScrollView`
- `SnackBar` with `Undo`
- Responsive layouts and custom `ThemeData`

## Folder Structure

```text
task_flow/
|-- lib/
|   |-- main.dart                  # App entry point and MaterialApp
|   |-- models/
|   |   |-- task.dart              # Task model
|   |-- screens/
|   |   |-- todo_screen.dart       # Dashboard UI and setState logic
|   |-- widgets/
|   |   |-- task_input.dart        # Input field and Add button
|   |   |-- task_tile.dart         # Task card and swipe-to-delete
|   |   |-- task_summary.dart      # Counters and progress indicator
|   |-- utils/
|       |-- app_theme.dart         # Colors and ThemeData
|-- test/
|   |-- task_model_test.dart       # Model unit tests
|   |-- widget_test.dart           # UI, interaction, and responsive tests
|-- android/                       # Android platform configuration
|-- web/                           # Web platform configuration
|-- windows/                       # Windows platform configuration
|-- pubspec.yaml
|-- analysis_options.yaml
|-- README.md
```

## Screenshots

Screenshots are stored in the `screenshots/` folder:

- [Desktop empty state](screenshots/desktop-empty.png)
- [Desktop with tasks](screenshots/desktop-tasks.png)
- [Mobile with tasks](screenshots/mobile-tasks.png)

## Installation

Prerequisites:

- Flutter SDK 3.50.1 or a compatible stable version
- Dart SDK (included with Flutter)
- Chrome for web testing
- Visual Studio with the Desktop development with C++ workload for Windows builds
- Android SDK and a compatible JDK for Android builds

From the project directory:

```powershell
flutter pub get
```

## Running the App

```powershell
# Run on the default connected device
flutter run

# Run in Chrome
flutter run -d chrome

# Run on Windows desktop, when the prerequisites are installed
flutter run -d windows
```

## Testing and Validation

```powershell
dart format lib test
flutter analyze
flutter test
```

The test suite covers adding tasks, invalid input, completion toggling, counters, progress, swipe deletion, undo, clearing completed tasks, deleting all tasks, the empty state, and widths of 320, 360, 393, 430, 768, 1024, and 1366 pixels.

Platform builds:

```powershell
flutter build web
flutter build windows
flutter build apk --debug
```

## Supported Platforms

- Android
- Chrome / modern web browsers
- Windows desktop, when Visual Studio C++ build tools are installed

## Developer Information

Student internship project. Add your name, institution, and submission details here if required by your assessment format.
