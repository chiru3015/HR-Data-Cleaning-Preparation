import 'package:material_ui/material_ui.dart';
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
    await tester.ensureVisible(find.text('Reset'));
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
    testWidgets('converter fits at ${width.toInt()}px', (
      WidgetTester tester,
    ) async {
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
