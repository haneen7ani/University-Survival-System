import 'package:flutter_test/flutter_test.dart';

import 'package:university_survival_system/main.dart';
import 'package:university_survival_system/screens/login_screen.dart';

void main() {
  testWidgets('App opens on the login screen', (WidgetTester tester) async {
    await tester.pumpWidget(const UniversitySurvivalApp());

    expect(find.byType(LoginScreen), findsOneWidget);
  });
}
