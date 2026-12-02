import 'package:material_ui/material_ui.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:convert_x/main.dart';

void main() {
  testWidgets('home screen loads', (WidgetTester tester) async {
    await tester.pumpWidget(const ConvertXApp());
    expect(find.text('ConvertX'), findsOneWidget);
    expect(find.text('Length'), findsOneWidget);
    expect(find.text('Weight'), findsOneWidget);
    expect(find.text('Temperature'), findsOneWidget);
  });

  testWidgets('tapping a category opens the converter', (
    WidgetTester tester,
  ) async {
    await tester.pumpWidget(const ConvertXApp());
    await tester.tap(find.text('Length'));
    await tester.pumpAndSettle();
    expect(find.text('Length Converter'), findsOneWidget);
  });

  testWidgets('back button returns to home', (WidgetTester tester) async {
    await tester.pumpWidget(const ConvertXApp());
    await tester.tap(find.text('Weight'));
    await tester.pumpAndSettle();
    expect(find.text('Weight Converter'), findsOneWidget);
    await tester.tap(find.byIcon(Icons.arrow_back));
    await tester.pumpAndSettle();
    expect(find.text('ConvertX'), findsOneWidget);
  });

  testWidgets('converter shows dropdowns and result card', (
    WidgetTester tester,
  ) async {
    await tester.pumpWidget(const ConvertXApp());
    await tester.tap(find.text('Temperature'));
    await tester.pumpAndSettle();
    expect(find.byType(DropdownButtonFormField<String>), findsNWidgets(2));
    expect(find.text('Reset'), findsOneWidget);
  });
}
