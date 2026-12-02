import '../data/quiz_questions.dart';
import '../models/quiz_question.dart';

/// Performance messages based on the number of correct answers.
String performanceMessage(int correctCount, {int total = 10}) {
  if (correctCount >= 9) return 'Excellent!';
  if (correctCount >= 7) return 'Great Job!';
  if (correctCount >= 5) return 'Good Effort!';
  return 'Keep Practising!';
}

/// Calculates the percentage score for [correctCount] out of [total].
double calculatePercentage(int correctCount, int total) {
  if (total <= 0) return 0;
  return (correctCount / total) * 100;
}

/// Returns whether [answer] is the correct answer for [question].
bool isCorrectAnswer(QuizQuestion question, String answer) {
  return question.isCorrect(answer);
}

/// Manages the state of a single quiz attempt.
class QuizLogic {
  QuizLogic({List<QuizQuestion>? questions})
    : questions = questions ?? List<QuizQuestion>.from(quizQuestions) {
    _resetState();
  }

  final List<QuizQuestion> questions;

  int currentIndex = 0;
  int? selectedAnswerIndex;
  bool isSubmitted = false;

  late List<int?> selectedAnswers;
  late List<bool?> answerResults;

  void _resetState() {
    currentIndex = 0;
    selectedAnswerIndex = null;
    isSubmitted = false;
    selectedAnswers = List<int?>.filled(questions.length, null);
    answerResults = List<bool?>.filled(questions.length, null);
  }

  QuizQuestion get currentQuestion => questions[currentIndex];

  int get totalQuestions => questions.length;

  int get correctCount =>
      answerResults.where((result) => result == true).length;

  int get incorrectCount =>
      answerResults.where((result) => result == false).length;

  int get score => correctCount;

  double get percentage => calculatePercentage(correctCount, totalQuestions);

  bool get isLastQuestion => currentIndex >= questions.length - 1;

  bool get canSubmit => selectedAnswerIndex != null && !isSubmitted;

  bool get canGoNext => isSubmitted;

  /// Selects an answer option before submission.
  void selectAnswer(int index) {
    if (isSubmitted) return;
    if (index < 0 || index >= currentQuestion.options.length) return;
    selectedAnswerIndex = index;
  }

  /// Submits the selected answer. Returns true if correct.
  bool submitAnswer() {
    if (isSubmitted || selectedAnswerIndex == null) return false;
    final bool correct = currentQuestion.isCorrect(
      currentQuestion.options[selectedAnswerIndex!],
    );
    isSubmitted = true;
    selectedAnswers[currentIndex] = selectedAnswerIndex;
    answerResults[currentIndex] = correct;
    return correct;
  }

  /// Advances to the next question when the current answer is submitted.
  bool nextQuestion() {
    if (!isSubmitted) return false;
    if (isLastQuestion) return false;
    currentIndex += 1;
    selectedAnswerIndex = selectedAnswers[currentIndex];
    isSubmitted = answerResults[currentIndex] != null;
    return true;
  }

  /// Resets the quiz to its initial state.
  void restart() {
    _resetState();
  }

  /// Alias for [restart].
  void reset() => restart();
}

// Backwards/alternative names for compatibility with different callers.
typedef QuizState = QuizLogic;
typedef QuizController = QuizLogic;
