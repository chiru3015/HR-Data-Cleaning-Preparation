# Quizora

Quizora is a premium, beginner-friendly multiple-choice quiz application built with Flutter. It presents 10 general knowledge and basic technology questions, one at a time, with instant feedback and a final results summary.

## Features

- 10 multiple-choice questions, 4 options each.
- One question at a time with progress indicator.
- Select and change an answer before submitting.
- Submit Answer button with correct/incorrect feedback.
- Correct answer highlighted in green; incorrect selection in red.
- Short explanation for every question.
- Next button enabled only after submission; Finish Quiz on the last question.
- Final results screen with score, percentage, correct/incorrect counts, and performance message.
- Restart Quiz and Return Home actions.
- Responsive layouts for mobile, tablet, and desktop.

## Technologies used

- Flutter and Dart
- Material UI (bundled with this Flutter SDK)
- Standard Flutter widgets and `setState` for state management

## Project structure

```text
quizora/
├── lib/
│   ├── main.dart
│   ├── models/
│   │   └── quiz_question.dart
│   ├── data/
│   │   └── quiz_questions.dart
│   ├── screens/
│   │   ├── home_screen.dart
│   │   ├── quiz_screen.dart
│   │   └── result_screen.dart
│   ├── widgets/
│   │   ├── app_button.dart
│   │   ├── answer_option.dart
│   │   ├── question_progress.dart
│   │   └── result_summary_card.dart
│   └── utils/
│       ├── app_theme.dart
│       └── quiz_logic.dart
├── test/
│   ├── quiz_logic_test.dart
│   ├── navigation_test.dart
│   └── widget_test.dart
├── README.md
├── pubspec.yaml
└── analysis_options.yaml
```

## Install dependencies

```powershell
flutter pub get
```

## Run the app

```powershell
flutter run -d chrome
```

## Format and analyze

```powershell
dart format lib test
flutter analyze
```

## Run tests

```powershell
flutter test
```

## Build the web version

```powershell
flutter build web
```

## Quiz interaction instructions

1. Press **Start Quiz** on the home screen.
2. Read the question and select one of the four options.
3. You may change your selection before submitting.
4. Press **Submit Answer** to see whether you were correct or incorrect.
5. Read the explanation, then press **Next** (or **Finish Quiz** on the last question).
6. View your score and performance on the results screen.
7. Press **Restart Quiz** to try again or **Return Home** to go back.

## Performance messages

- 9–10 correct: Excellent!
- 7–8 correct: Great Job!
- 5–6 correct: Good Effort!
- 0–4 correct: Keep Practising!

## Known platform limitations

- Flutter Web is the primary demonstration target.
- CanvasKit is loaded locally when built with `--no-web-resources-cdn`.
- No backend, database, or authentication is included.
