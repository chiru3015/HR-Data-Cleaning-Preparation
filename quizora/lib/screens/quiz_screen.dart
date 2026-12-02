import 'package:material_ui/material_ui.dart';

import '../models/quiz_question.dart';
import '../utils/app_theme.dart';
import '../utils/quiz_logic.dart';
import '../widgets/answer_option.dart';
import '../widgets/app_button.dart';
import '../widgets/question_progress.dart';
import 'result_screen.dart';

class QuizScreen extends StatefulWidget {
  const QuizScreen({super.key});

  @override
  State<QuizScreen> createState() => _QuizScreenState();
}

class _QuizScreenState extends State<QuizScreen> {
  final QuizLogic _logic = QuizLogic();

  void _submit() {
    if (!_logic.canSubmit) return;
    setState(() {
      _logic.submitAnswer();
    });
  }

  void _next() {
    if (!_logic.canGoNext) return;
    if (_logic.isLastQuestion) {
      _finish();
      return;
    }
    setState(() {
      _logic.nextQuestion();
    });
  }

  void _finish() {
    Navigator.pushReplacement(
      context,
      MaterialPageRoute(
        builder: (_) => ResultScreen(
          correctCount: _logic.correctCount,
          totalQuestions: _logic.totalQuestions,
        ),
      ),
    );
  }

  AnswerState _stateForIndex(int index) {
    final QuizQuestion q = _logic.currentQuestion;
    final int? selected = _logic.selectedAnswerIndex;
    if (!_logic.isSubmitted) {
      return selected == index ? AnswerState.selected : AnswerState.none;
    }
    if (q.options[index] == q.correctAnswer) {
      return AnswerState.correct;
    }
    if (selected == index) {
      return AnswerState.incorrect;
    }
    return AnswerState.none;
  }

  @override
  Widget build(BuildContext context) {
    final QuizQuestion question = _logic.currentQuestion;
    return Scaffold(
      appBar: AppBar(
        backgroundColor: AppColors.background,
        elevation: 0,
        title: const Text('Quiz'),
        foregroundColor: AppColors.text,
      ),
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
                      vertical: 8,
                    ),
                    child: Center(
                      child: ConstrainedBox(
                        constraints: const BoxConstraints(maxWidth: 720),
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.stretch,
                          children: [
                            QuestionProgress(
                              current: _logic.currentIndex + 1,
                              total: _logic.totalQuestions,
                            ),
                            const SizedBox(height: 10),
                            Container(
                              padding: const EdgeInsets.all(12),
                              decoration: BoxDecoration(
                                color: AppColors.card,
                                borderRadius: BorderRadius.circular(16),
                                border: Border.all(color: AppColors.border),
                              ),
                              child: Text(
                                question.question,
                                style: const TextStyle(
                                  color: AppColors.text,
                                  fontSize: 17,
                                  fontWeight: FontWeight.w600,
                                  height: 1.4,
                                ),
                              ),
                            ),
                            const SizedBox(height: 8),
                            ...List.generate(question.options.length, (index) {
                              return AnswerOption(
                                text: question.options[index],
                                state: _stateForIndex(index),
                                disabled: _logic.isSubmitted,
                                onTap: () {
                                  setState(() {
                                    _logic.selectAnswer(index);
                                  });
                                },
                              );
                            }),
                            if (_logic.isSubmitted) ...[
                              const SizedBox(height: 4),
                              Container(
                                padding: const EdgeInsets.all(10),
                                decoration: BoxDecoration(
                                  color:
                                      (_logic.answerResults[_logic
                                                      .currentIndex] ==
                                                  true
                                              ? AppColors.correct
                                              : AppColors.incorrect)
                                          .withValues(alpha: 0.12),
                                  borderRadius: BorderRadius.circular(12),
                                  border: Border.all(
                                    color:
                                        _logic.answerResults[_logic
                                                .currentIndex] ==
                                            true
                                        ? AppColors.correct
                                        : AppColors.incorrect,
                                  ),
                                ),
                                child: Column(
                                  crossAxisAlignment: CrossAxisAlignment.start,
                                  children: [
                                    Row(
                                      children: [
                                        Icon(
                                          _logic.answerResults[_logic
                                                      .currentIndex] ==
                                                  true
                                              ? Icons.check_circle
                                              : Icons.cancel,
                                          color:
                                              _logic.answerResults[_logic
                                                      .currentIndex] ==
                                                  true
                                              ? AppColors.correct
                                              : AppColors.incorrect,
                                          size: 20,
                                        ),
                                        const SizedBox(width: 6),
                                        Text(
                                          _logic.answerResults[_logic
                                                      .currentIndex] ==
                                                  true
                                              ? 'Correct!'
                                              : 'Incorrect',
                                          style: TextStyle(
                                            color:
                                                _logic.answerResults[_logic
                                                        .currentIndex] ==
                                                    true
                                                ? AppColors.correct
                                                : AppColors.incorrect,
                                            fontSize: 15,
                                            fontWeight: FontWeight.w700,
                                          ),
                                        ),
                                      ],
                                    ),
                                    const SizedBox(height: 6),
                                    Text(
                                      question.explanation,
                                      style: const TextStyle(
                                        color: AppColors.secondaryText,
                                        fontSize: 13,
                                      ),
                                    ),
                                  ],
                                ),
                              ),
                            ],
                            const SizedBox(height: 8),
                          ],
                        ),
                      ),
                    ),
                  ),
                ),
                Padding(
                  padding: EdgeInsets.fromLTRB(hPad, 8, hPad, 12),
                  child: _logic.isSubmitted
                      ? AppButton(
                          label: _logic.isLastQuestion ? 'Finish Quiz' : 'Next',
                          icon: _logic.isLastQuestion
                              ? Icons.flag_rounded
                              : Icons.arrow_forward_rounded,
                          onPressed: _next,
                        )
                      : AppButton(
                          label: 'Submit Answer',
                          icon: Icons.send_rounded,
                          onPressed: _logic.canSubmit ? _submit : null,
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
