import 'package:flutter_test/flutter_test.dart';
import 'package:quizora/data/quiz_questions.dart';
import 'package:quizora/utils/quiz_logic.dart';

void main() {
  group('Quiz logic', () {
    test('exactly 10 questions exist', () {
      expect(quizQuestions.length, 10);
    });

    test('every question has four options', () {
      for (final q in quizQuestions) {
        expect(q.options.length, 4, reason: q.id);
      }
    });

    test('every question has a valid correct answer', () {
      for (final q in quizQuestions) {
        expect(q.options.contains(q.correctAnswer), isTrue, reason: q.id);
        expect(q.correctAnswerIndex, isNot(-1));
      }
    });

    test('correct answers are scored correctly', () {
      final logic = QuizLogic();
      logic.selectAnswer(logic.currentQuestion.correctAnswerIndex);
      final bool result = logic.submitAnswer();
      expect(result, isTrue);
      expect(logic.correctCount, 1);
      expect(logic.score, 1);
    });

    test('incorrect answers do not increase score', () {
      final logic = QuizLogic();
      // pick a wrong option
      final int correct = logic.currentQuestion.correctAnswerIndex;
      final int wrong = (correct + 1) % 4;
      logic.selectAnswer(wrong);
      final bool result = logic.submitAnswer();
      expect(result, isFalse);
      expect(logic.correctCount, 0);
      expect(logic.incorrectCount, 1);
    });

    test('percentage calculation is correct', () {
      expect(calculatePercentage(8, 10), 80.0);
      expect(calculatePercentage(0, 10), 0.0);
      expect(calculatePercentage(10, 10), 100.0);
    });

    test('correct and incorrect totals are accurate', () {
      final logic = QuizLogic();
      // answer all 10: alternate correct/wrong
      for (int i = 0; i < 10; i++) {
        final q = logic.currentQuestion;
        if (i.isEven) {
          logic.selectAnswer(q.correctAnswerIndex);
        } else {
          final int wrong = (q.correctAnswerIndex + 1) % 4;
          logic.selectAnswer(wrong);
        }
        logic.submitAnswer();
        if (i < 9) logic.nextQuestion();
      }
      expect(logic.correctCount, 5);
      expect(logic.incorrectCount, 5);
      expect(logic.correctCount + logic.incorrectCount, 10);
    });

    test('restart resets quiz state', () {
      final logic = QuizLogic();
      logic.selectAnswer(0);
      logic.submitAnswer();
      logic.nextQuestion();
      logic.restart();
      expect(logic.currentIndex, 0);
      expect(logic.selectedAnswerIndex, isNull);
      expect(logic.isSubmitted, isFalse);
      expect(logic.correctCount, 0);
      expect(logic.incorrectCount, 0);
      expect(logic.selectedAnswers.every((a) => a == null), isTrue);
    });

    test('score boundaries from 0 to 10', () {
      for (int target = 0; target <= 10; target++) {
        final logic = QuizLogic();
        for (int i = 0; i < 10; i++) {
          final q = logic.currentQuestion;
          if (i < target) {
            logic.selectAnswer(q.correctAnswerIndex);
          } else {
            final int wrong = (q.correctAnswerIndex + 1) % 4;
            logic.selectAnswer(wrong);
          }
          logic.submitAnswer();
          if (i < 9) logic.nextQuestion();
        }
        expect(logic.correctCount, target, reason: 'target $target');
        expect(logic.percentage, target * 10.0);
      }
    });

    test('performance messages', () {
      expect(performanceMessage(10), 'Excellent!');
      expect(performanceMessage(9), 'Excellent!');
      expect(performanceMessage(8), 'Great Job!');
      expect(performanceMessage(7), 'Great Job!');
      expect(performanceMessage(6), 'Good Effort!');
      expect(performanceMessage(5), 'Good Effort!');
      expect(performanceMessage(4), 'Keep Practising!');
      expect(performanceMessage(0), 'Keep Practising!');
    });

    test('changing answer before submission works', () {
      final logic = QuizLogic();
      logic.selectAnswer(0);
      logic.selectAnswer(2);
      expect(logic.selectedAnswerIndex, 2);
      logic.submitAnswer();
      expect(logic.currentQuestion.options[2], isNotNull);
    });

    test('cannot change answer after submission', () {
      final logic = QuizLogic();
      logic.selectAnswer(1);
      logic.submitAnswer();
      logic.selectAnswer(3);
      expect(logic.selectedAnswerIndex, 1);
    });

    test('next unavailable before submission', () {
      final logic = QuizLogic();
      expect(logic.canGoNext, isFalse);
      expect(logic.nextQuestion(), isFalse);
    });

    test('submit duplicate prevented', () {
      final logic = QuizLogic();
      logic.selectAnswer(logic.currentQuestion.correctAnswerIndex);
      expect(logic.submitAnswer(), isTrue);
      expect(logic.submitAnswer(), isFalse);
    });
  });
}
