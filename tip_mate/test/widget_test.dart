import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:material_ui/material_ui.dart';

import 'package:tip_mate/main.dart';

void main() {
  testWidgets('starts with the documented defaults', (
    WidgetTester tester,
  ) async {
    await tester.pumpWidget(const TipMateApp());

    expect(find.text('TipMate'), findsOneWidget);
    expect(find.text('10%'), findsWidgets);
    expect(find.text('1'), findsOneWidget);
    expect(find.text('₹0.00'), findsWidgets);

    final Slider slider = tester.widget<Slider>(find.byType(Slider));
    expect(slider.min, 0);
    expect(slider.max, 30);
    expect(slider.divisions, 30);
    expect(slider.value, 10);
  });

  testWidgets('updates all results immediately when inputs change', (
    WidgetTester tester,
  ) async {
    await tester.pumpWidget(const TipMateApp());

    await tester.enterText(find.byType(TextField), '1000');
    await tester.pump();

    expect(find.text('₹1,000.00'), findsOneWidget);
    expect(find.text('₹100.00'), findsOneWidget);
    expect(find.text('₹1,100.00'), findsNWidgets(2));

    await tester.ensureVisible(find.byIcon(Icons.add));
    await tester.pump();
    await tester.tap(find.byIcon(Icons.add));
    await tester.pump();
    expect(find.text('2'), findsOneWidget);
    expect(find.text('₹550.00'), findsOneWidget);
  });

  testWidgets('slider changes the tip percentage', (WidgetTester tester) async {
    await tester.pumpWidget(const TipMateApp());

    await tester.tap(find.byType(Slider));
    await tester.pump();

    final Slider slider = tester.widget<Slider>(find.byType(Slider));
    expect(slider.value, isNot(10));
    expect(slider.value, inInclusiveRange(0, 30));
    expect(find.text('${slider.value.round()}%'), findsWidgets);
  });

  testWidgets('people counter respects its boundaries', (
    WidgetTester tester,
  ) async {
    await tester.pumpWidget(const TipMateApp());
    await tester.ensureVisible(find.byIcon(Icons.remove));
    await tester.pump();

    await tester.tap(find.byIcon(Icons.remove));
    await tester.pump();
    expect(find.text('1'), findsOneWidget);

    await tester.ensureVisible(find.byIcon(Icons.add));
    await tester.pump();
    for (int index = 0; index < 49; index++) {
      await tester.tap(find.byIcon(Icons.add));
      await tester.pump();
    }
    expect(find.text('50'), findsOneWidget);

    await tester.tap(find.byIcon(Icons.add));
    await tester.pump();
    expect(find.text('50'), findsOneWidget);
  });

  testWidgets('reset restores the starting state', (WidgetTester tester) async {
    await tester.pumpWidget(const TipMateApp());

    await tester.enterText(find.byType(TextField), '1000');
    await tester.testTextInput.receiveAction(TextInputAction.done);
    await tester.pump();
    await tester.ensureVisible(find.byIcon(Icons.add));
    await tester.pump();
    await tester.tap(find.byIcon(Icons.add));
    await tester.ensureVisible(find.byType(Slider));
    await tester.pump();
    await tester.tap(find.byType(Slider));
    await tester.pump();

    await tester.ensureVisible(find.text('Reset calculator'));
    await tester.pump();
    await tester.tap(find.text('Reset calculator'));
    await tester.pump();

    expect(
      tester.widget<TextField>(find.byType(TextField)).controller!.text,
      isEmpty,
    );
    expect(find.text('10%'), findsWidgets);
    expect(find.text('1'), findsOneWidget);
    expect(find.text('₹0.00'), findsWidgets);
  });

  testWidgets('invalid bill input is rejected with a clear message', (
    WidgetTester tester,
  ) async {
    await tester.pumpWidget(const TipMateApp());

    await tester.enterText(find.byType(TextField), 'abc');
    await tester.pump();

    expect(
      tester.widget<TextField>(find.byType(TextField)).controller!.text,
      isEmpty,
    );

    await tester.enterText(find.byType(TextField), '0');
    await tester.pump();
    expect(find.text('Bill amount must be greater than zero.'), findsOneWidget);

    await tester.showKeyboard(find.byType(TextField));
    await tester.sendKeyEvent(LogicalKeyboardKey.backspace);
    await tester.pump();
    expect(find.text('Enter a bill amount.'), findsOneWidget);
  });

  for (final double width in <double>[320, 360, 393, 430, 768, 1024, 1366]) {
    testWidgets('layout fits a ${width.toInt()}px wide screen', (
      WidgetTester tester,
    ) async {
      tester.view.physicalSize = Size(width, 900);
      tester.view.devicePixelRatio = 1;
      addTearDown(tester.view.reset);

      await tester.pumpWidget(const TipMateApp());
      expect(tester.takeException(), isNull);

      await tester.enterText(find.byType(TextField), '1000');
      await tester.pump();

      expect(tester.takeException(), isNull);
      expect(find.byType(TextField), findsOneWidget);
      expect(find.byType(Slider), findsOneWidget);
      expect(find.text('Reset calculator'), findsOneWidget);
      expect(
        tester.widget<TextField>(find.byType(TextField)).controller!.text,
        '1000',
      );
      expect(find.text('₹100.00'), findsOneWidget);
      expect(find.text('₹1,100.00'), findsNWidgets(2));

      final RenderBox scrollView = tester.renderObject<RenderBox>(
        find.byType(SingleChildScrollView),
      );
      expect(scrollView.size.width, lessThanOrEqualTo(width));
    });
  }
}
