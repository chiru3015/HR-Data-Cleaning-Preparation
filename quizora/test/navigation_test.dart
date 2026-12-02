import 'package:material_ui/material_ui.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:quizora/main.dart';

void main() {
  group('Navigation', () {
    testWidgets('Start Quiz navigates to quiz screen', (tester) async {
      await tester.pumpWidget(const QuizoraApp());
      await tester.tap(find.text('Start Quiz'));
      await tester.pumpAndSettle();
      expect(find.textContaining('Question 1 of 10'), findsOneWidget);
    });

    testWidgets('Return Home navigates correctly', (tester) async {
      await tester.pumpWidget(const QuizoraApp());
      await tester.tap(find.text('Start Quiz'));
      await tester.pumpAndSettle();
      // finish quickly
      for (int i = 0; i < 10; i++) {
        // select first option and submit
        await tester.tap(find.byType(InkWell).first);
        await tester.pump();
        await tester.tap(find.text('Submit Answer'));
        await tester.pumpAndSettle();
        final nextLabel = (i == 9) ? 'Finish Quiz' : 'Next';
        await tester.tap(find.text(nextLabel));
        await tester.pumpAndSettle();
      }
      expect(find.text('Restart Quiz'), findsOneWidget);
      await tester.tap(find.text('Return Home'));
      await tester.pumpAndSettle();
      expect(find.text('Start Quiz'), findsOneWidget);
    });
  });
}
