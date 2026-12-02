import 'package:material_ui/material_ui.dart';

import '../utils/app_theme.dart';
import '../utils/quiz_logic.dart';
import '../widgets/app_button.dart';
import '../widgets/result_summary_card.dart';
import 'home_screen.dart';
import 'quiz_screen.dart';

class ResultScreen extends StatelessWidget {
  const ResultScreen({
    super.key,
    required this.correctCount,
    required this.totalQuestions,
  });

  final int correctCount;
  final int totalQuestions;

  @override
  Widget build(BuildContext context) {
    final int incorrectCount = totalQuestions - correctCount;
    final double percentage = calculatePercentage(correctCount, totalQuestions);
    final String message = performanceMessage(
      correctCount,
      total: totalQuestions,
    );

    final String heading = correctCount >= 5
        ? 'Congratulations!'
        : 'Keep Going!';

    return Scaffold(
      body: SafeArea(
        child: LayoutBuilder(
          builder: (context, constraints) {
            final bool wide = constraints.maxWidth >= 768;
            final double hPad = wide ? 48 : 12;
            return Column(
              children: [
                Expanded(
                  child: SingleChildScrollView(
                    padding: EdgeInsets.symmetric(
                      horizontal: hPad,
                      vertical: 12,
                    ),
                    child: Center(
                      child: ConstrainedBox(
                        constraints: const BoxConstraints(maxWidth: 720),
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.stretch,
                          children: [
                            const SizedBox(height: 8),
                            Text(
                              heading,
                              textAlign: TextAlign.center,
                              style: const TextStyle(
                                color: AppColors.text,
                                fontSize: 24,
                                fontWeight: FontWeight.w800,
                              ),
                            ),
                            const SizedBox(height: 4),
                            const Text(
                              'You have completed the Quizora quiz.',
                              textAlign: TextAlign.center,
                              style: TextStyle(
                                color: AppColors.secondaryText,
                                fontSize: 14,
                              ),
                            ),
                            const SizedBox(height: 12),
                            ResultSummaryCard(
                              correctCount: correctCount,
                              incorrectCount: incorrectCount,
                              total: totalQuestions,
                              percentage: percentage,
                              message: message,
                            ),
                            const SizedBox(height: 8),
                          ],
                        ),
                      ),
                    ),
                  ),
                ),
                Padding(
                  padding: EdgeInsets.fromLTRB(hPad, 8, hPad, 8),
                  child: AppButton(
                    label: 'Restart Quiz',
                    icon: Icons.refresh_rounded,
                    onPressed: () {
                      Navigator.pushReplacement(
                        context,
                        MaterialPageRoute(builder: (_) => const QuizScreen()),
                      );
                    },
                  ),
                ),
                Padding(
                  padding: EdgeInsets.fromLTRB(hPad, 0, hPad, 12),
                  child: AppButton(
                    label: 'Return Home',
                    icon: Icons.home_rounded,
                    filled: false,
                    onPressed: () {
                      Navigator.pushAndRemoveUntil(
                        context,
                        MaterialPageRoute(builder: (_) => const HomeScreen()),
                        (route) => false,
                      );
                    },
                  ),
                ),
              ],
            );
          },
        ),
      ),
    );
  }
}
