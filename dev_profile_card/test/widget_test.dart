import 'package:material_ui/material_ui.dart';
import 'package:flutter_test/flutter_test.dart';

import 'package:dev_profile_card/main.dart';

void main() {
  testWidgets('app launches and displays the profile information', (
    tester,
  ) async {
    await tester.pumpWidget(const DevProfileApp());

    expect(find.text('DEVPROFILE'), findsOneWidget);
    expect(find.text('Sai Chiranjeevi'), findsOneWidget);
    expect(find.text('SC'), findsOneWidget);
    expect(find.text('B.Tech ECE Student | Flutter Developer'), findsOneWidget);
    expect(find.text('Available for opportunities'), findsOneWidget);

    expect(find.text('EMAIL'), findsOneWidget);
    expect(find.text('chiranjeevisai4@gmail.com'), findsOneWidget);
    expect(find.text('LOCATION'), findsOneWidget);
    expect(find.text('Visakhapatnam, India'), findsOneWidget);
    expect(find.text('GITHUB'), findsOneWidget);
    expect(find.text('github.com/chiru3015'), findsOneWidget);
    expect(find.text('LINKEDIN'), findsOneWidget);
    expect(find.text('Uppala Sai Chiranjeevi'), findsOneWidget);
  });

  for (final double width in <double>[320, 360, 393, 430]) {
    testWidgets('layout fits ${width.toInt()}px screen and scrolls', (
      tester,
    ) async {
      final double horizontalPadding = width < 360 ? 16.0 : 24.0;
      await tester.binding.setSurfaceSize(Size(width, 640));
      addTearDown(() => tester.binding.setSurfaceSize(null));

      await tester.pumpWidget(const DevProfileApp());

      final ConstrainedBox contentBox = tester.widget<ConstrainedBox>(
        find.byKey(const Key('profile_content')),
      );

      expect(contentBox.constraints.maxWidth, width - (horizontalPadding * 2));
      expect(find.byType(SingleChildScrollView), findsOneWidget);
      expect(tester.takeException(), isNull);

      await tester.scrollUntilVisible(find.text('DevProfile'), 120);
      expect(tester.takeException(), isNull);
    });
  }

  testWidgets('content is centered with a maximum width on tablets', (
    tester,
  ) async {
    await tester.binding.setSurfaceSize(const Size(820, 900));
    addTearDown(() => tester.binding.setSurfaceSize(null));

    await tester.pumpWidget(const DevProfileApp());

    final ConstrainedBox contentBox = tester.widget<ConstrainedBox>(
      find.byKey(const Key('profile_content')),
    );

    expect(contentBox.constraints.maxWidth, 520.0);
    expect(tester.takeException(), isNull);
  });

  for (final double width in <double>[1024, 1280, 1600]) {
    testWidgets('desktop layout fits ${width.toInt()}px window', (
      tester,
    ) async {
      final double expectedWidth = width - 64.0 < 1040.0
          ? width - 64.0
          : 1040.0;
      await tester.binding.setSurfaceSize(Size(width, 800));
      addTearDown(() => tester.binding.setSurfaceSize(null));

      await tester.pumpWidget(const DevProfileApp());

      final ConstrainedBox contentBox = tester.widget<ConstrainedBox>(
        find.byKey(const Key('profile_content')),
      );

      expect(contentBox.constraints.maxWidth, expectedWidth);
      expect(find.byKey(const Key('desktop_layout')), findsOneWidget);
      expect(tester.takeException(), isNull);
    });
  }

  testWidgets('layout responds when the window is resized', (tester) async {
    await tester.binding.setSurfaceSize(const Size(1280, 800));
    addTearDown(() => tester.binding.setSurfaceSize(null));

    await tester.pumpWidget(const DevProfileApp());
    expect(find.byKey(const Key('desktop_layout')), findsOneWidget);

    await tester.binding.setSurfaceSize(const Size(820, 900));
    await tester.pump();
    expect(find.byKey(const Key('desktop_layout')), findsNothing);

    ConstrainedBox contentBox = tester.widget<ConstrainedBox>(
      find.byKey(const Key('profile_content')),
    );
    expect(contentBox.constraints.maxWidth, 520.0);

    await tester.binding.setSurfaceSize(const Size(390, 844));
    await tester.pump();
    contentBox = tester.widget<ConstrainedBox>(
      find.byKey(const Key('profile_content')),
    );
    expect(contentBox.constraints.maxWidth, 342.0);
    expect(tester.takeException(), isNull);
  });
}
