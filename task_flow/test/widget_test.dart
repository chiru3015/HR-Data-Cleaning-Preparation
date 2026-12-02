import 'package:flutter_test/flutter_test.dart';
import 'package:material_ui/material_ui.dart';

import 'package:task_flow/main.dart';
import 'package:task_flow/widgets/task_input.dart';

void main() {
  const Key inputFieldKey = Key('task-input-field');
  const Key addButtonKey = Key('add-task-button');
  const Key clearButtonKey = Key('clear-completed-button');
  const Key totalKey = Key('total-count');
  const Key completedKey = Key('completed-count');
  const Key remainingKey = Key('remaining-count');

  Finder taskTiles() {
    return find.byWidgetPredicate(
      (Widget widget) =>
          widget is Dismissible && widget.key is ValueKey<String>,
    );
  }

  void setViewSize(WidgetTester tester, Size size) {
    tester.view
      ..devicePixelRatio = 1.0
      ..physicalSize = size;
    addTearDown(() {
      tester.view.resetPhysicalSize();
      tester.view.resetDevicePixelRatio();
    });
  }

  Future<void> pumpApp(WidgetTester tester, {Size? size, Key? key}) async {
    setViewSize(tester, size ?? const Size(800, 1000));
    await tester.pumpWidget(TaskFlowApp(key: key));
    await tester.pumpAndSettle();
  }

  Future<void> addTask(WidgetTester tester, String title) async {
    await tester.enterText(find.byKey(inputFieldKey), title);
    await tester.tap(find.byKey(addButtonKey));
    await tester.pumpAndSettle();
  }

  Future<void> completeTaskAt(WidgetTester tester, int index) async {
    await tester.tap(
      find.descendant(
        of: taskTiles().at(index),
        matching: find.byType(Checkbox),
      ),
    );
    await tester.pumpAndSettle();
  }

  Future<void> clearSnackBars(WidgetTester tester) async {
    ScaffoldMessenger.of(tester.element(find.byType(Scaffold)))
        .clearSnackBars();
    await tester.pumpAndSettle();
  }

  Future<void> swipeFirstTaskAway(WidgetTester tester) async {
    await tester.drag(taskTiles().first, const Offset(-400, 0));
    await tester.pumpAndSettle();
  }

  String countValue(WidgetTester tester, Key key) {
    return tester.widget<Text>(find.byKey(key)).data ?? '';
  }

  double progressValue(WidgetTester tester) {
    return tester
            .widget<LinearProgressIndicator>(
              find.byType(LinearProgressIndicator),
            )
            .value ??
        0;
  }

  String inputValue(WidgetTester tester) {
    return tester
            .widget<TextField>(find.byKey(inputFieldKey))
            .controller
            ?.text ??
        '';
  }

  testWidgets('app launches with the TaskFlow dashboard', (
    WidgetTester tester,
  ) async {
    await pumpApp(tester);

    expect(find.text('TaskFlow'), findsOneWidget);
    expect(find.text('Welcome back'), findsOneWidget);
    expect(find.byKey(inputFieldKey), findsOneWidget);
    expect(find.byKey(addButtonKey), findsOneWidget);
    expect(find.byType(LinearProgressIndicator), findsOneWidget);
  });

  testWidgets('empty state is displayed when there are no tasks', (
    WidgetTester tester,
  ) async {
    await pumpApp(tester);

    expect(find.text('No tasks yet'), findsOneWidget);
    expect(
      find.text('Add your first task above to get started.'),
      findsOneWidget,
    );
    expect(find.byIcon(Icons.checklist_rounded), findsOneWidget);
    expect(taskTiles(), findsNothing);
    expect(countValue(tester, totalKey), '0');
    expect(countValue(tester, completedKey), '0');
    expect(countValue(tester, remainingKey), '0');
    expect(progressValue(tester), 0);
  });

  testWidgets('user can add a task and the input is cleared', (
    WidgetTester tester,
  ) async {
    await pumpApp(tester);
    await addTask(tester, '  Buy milk  ');

    expect(find.text('Buy milk'), findsOneWidget);
    expect(inputValue(tester), isEmpty);
    expect(countValue(tester, totalKey), '1');
    expect(countValue(tester, remainingKey), '1');
  });

  testWidgets('keyboard submission adds a task', (WidgetTester tester) async {
    await pumpApp(tester);
    await tester.tap(find.byKey(inputFieldKey));
    await tester.enterText(find.byKey(inputFieldKey), 'Submit from keyboard');
    await tester.testTextInput.receiveAction(TextInputAction.done);
    await tester.pumpAndSettle();

    expect(find.text('Submit from keyboard'), findsOneWidget);
    expect(inputValue(tester), isEmpty);
  });

  testWidgets('empty task cannot be added', (WidgetTester tester) async {
    await pumpApp(tester);
    await tester.tap(find.byKey(addButtonKey));
    await tester.pumpAndSettle();

    expect(find.text(TaskInput.emptyTaskMessage), findsOneWidget);
    expect(taskTiles(), findsNothing);
    expect(find.text('No tasks yet'), findsOneWidget);
  });

  testWidgets('whitespace-only input is rejected', (WidgetTester tester) async {
    await pumpApp(tester);
    await addTask(tester, '     \t  ');

    expect(find.text(TaskInput.emptyTaskMessage), findsOneWidget);
    expect(taskTiles(), findsNothing);
    expect(countValue(tester, totalKey), '0');
  });

  testWidgets('multiple tasks can be added', (WidgetTester tester) async {
    await pumpApp(tester);
    await addTask(tester, 'First task');
    await addTask(tester, 'Second task');
    await addTask(tester, 'Third task');

    expect(taskTiles(), findsNWidgets(3));
    expect(find.text('First task'), findsOneWidget);
    expect(find.text('Second task'), findsOneWidget);
    expect(find.text('Third task'), findsOneWidget);
    expect(countValue(tester, totalKey), '3');
    expect(countValue(tester, remainingKey), '3');
  });

  testWidgets('checkbox completes a task and applies completed styling', (
    WidgetTester tester,
  ) async {
    await pumpApp(tester);
    await addTask(tester, 'Finish chapter');

    expect(tester.widget<Checkbox>(find.byType(Checkbox)).value, isFalse);
    expect(
      tester.widget<Text>(find.text('Finish chapter')).style?.decoration,
      isNull,
    );

    await completeTaskAt(tester, 0);

    expect(tester.widget<Checkbox>(find.byType(Checkbox)).value, isTrue);
    expect(
      tester.widget<Text>(find.text('Finish chapter')).style?.decoration,
      TextDecoration.lineThrough,
    );
    expect(
      find.descendant(of: taskTiles(), matching: find.text('Completed')),
      findsOneWidget,
    );
  });

  testWidgets('completed task can be marked pending again', (
    WidgetTester tester,
  ) async {
    await pumpApp(tester);
    await addTask(tester, 'Reopen this task');
    await completeTaskAt(tester, 0);
    await completeTaskAt(tester, 0);

    expect(tester.widget<Checkbox>(find.byType(Checkbox)).value, isFalse);
    expect(
      tester.widget<Text>(find.text('Reopen this task')).style?.decoration,
      isNull,
    );
    expect(countValue(tester, remainingKey), '1');
    expect(countValue(tester, completedKey), '0');
  });

  testWidgets('remaining and completed counters update after completion', (
    WidgetTester tester,
  ) async {
    await pumpApp(tester);
    await addTask(tester, 'One');
    await addTask(tester, 'Two');
    await addTask(tester, 'Three');
    await completeTaskAt(tester, 0);
    await completeTaskAt(tester, 1);

    expect(countValue(tester, totalKey), '3');
    expect(countValue(tester, completedKey), '2');
    expect(countValue(tester, remainingKey), '1');
  });

  testWidgets('progress indicator reflects the completion ratio', (
    WidgetTester tester,
  ) async {
    await pumpApp(tester);
    await addTask(tester, 'Progress one');
    await addTask(tester, 'Progress two');

    expect(progressValue(tester), 0.0);

    await completeTaskAt(tester, 0);
    expect(progressValue(tester), 0.5);

    await completeTaskAt(tester, 1);
    expect(progressValue(tester), 1.0);
  });

  testWidgets('swiping deletes a task and shows a confirmation SnackBar', (
    WidgetTester tester,
  ) async {
    await pumpApp(tester);
    await addTask(tester, 'Delete me');

    await swipeFirstTaskAway(tester);

    expect(taskTiles(), findsNothing);
    expect(find.text('Task deleted'), findsOneWidget);
    expect(find.text('Undo'), findsOneWidget);
    expect(countValue(tester, totalKey), '0');
    expect(countValue(tester, remainingKey), '0');
  });

  testWidgets('undo restores a deleted task at its original position', (
    WidgetTester tester,
  ) async {
    await pumpApp(tester);
    await addTask(tester, 'First task');
    await addTask(tester, 'Second task');

    await swipeFirstTaskAway(tester);
    expect(taskTiles(), findsOneWidget);
    expect(
      find.descendant(
        of: taskTiles().first,
        matching: find.text('Second task'),
      ),
      findsOneWidget,
    );

    await tester.tap(find.text('Undo'));
    await tester.pumpAndSettle();

    expect(taskTiles(), findsNWidgets(2));
    expect(
      find.descendant(of: taskTiles().first, matching: find.text('First task')),
      findsOneWidget,
    );
    expect(countValue(tester, totalKey), '2');
    expect(countValue(tester, remainingKey), '2');
  });

  testWidgets('clear completed removes only completed tasks', (
    WidgetTester tester,
  ) async {
    await pumpApp(tester);
    await addTask(tester, 'Done task');
    await addTask(tester, 'Pending task');
    await completeTaskAt(tester, 0);

    await tester.tap(find.byKey(clearButtonKey));
    await tester.pumpAndSettle();

    expect(find.text('Done task'), findsNothing);
    expect(find.text('Pending task'), findsOneWidget);
    expect(find.text('Cleared 1 completed task.'), findsOneWidget);
    expect(countValue(tester, totalKey), '1');
    expect(countValue(tester, completedKey), '0');
    expect(countValue(tester, remainingKey), '1');
    expect(progressValue(tester), 0.0);
  });

  testWidgets('clear completed with no completed tasks shows a message', (
    WidgetTester tester,
  ) async {
    await pumpApp(tester);
    await addTask(tester, 'Still pending');

    await tester.tap(find.byKey(clearButtonKey));
    await tester.pumpAndSettle();

    expect(find.text('No completed tasks to clear.'), findsOneWidget);
    expect(find.text('Still pending'), findsOneWidget);
  });

  testWidgets('all tasks can be deleted and the empty state returns', (
    WidgetTester tester,
  ) async {
    await pumpApp(tester);
    await addTask(tester, 'One');
    await addTask(tester, 'Two');

    await swipeFirstTaskAway(tester);
    await clearSnackBars(tester);
    expect(taskTiles(), findsOneWidget);

    await swipeFirstTaskAway(tester);

    expect(taskTiles(), findsNothing);
    expect(find.text('No tasks yet'), findsOneWidget);
    expect(countValue(tester, totalKey), '0');
    expect(countValue(tester, completedKey), '0');
    expect(countValue(tester, remainingKey), '0');
    expect(progressValue(tester), 0.0);
  });

  testWidgets('renders without overflow at all target widths', (
    WidgetTester tester,
  ) async {
    const String longTitle =
        'Prepare a detailed internship presentation with charts and notes';
    const List<double> widths = <double>[320, 360, 393, 430, 768, 1024, 1366];

    for (final double width in widths) {
      await pumpApp(
        tester,
        size: Size(width, 900),
        key: ValueKey<String>('width-${width.toInt()}'),
      );

      expect(
        MediaQuery.of(tester.element(find.byType(Scaffold))).size.width,
        width,
        reason: 'Expected a $width px layout.',
      );
      expect(
        tester.takeException(),
        isNull,
        reason: 'Empty layout failed at $width px.',
      );

      await addTask(tester, longTitle);

      expect(find.text(longTitle), findsOneWidget);
      expect(taskTiles(), findsOneWidget);
      expect(
        tester.takeException(),
        isNull,
        reason: 'Task layout failed at $width px.',
      );
    }
  });
}
