class QuizQuestion {
  const QuizQuestion({
    required this.id,
    required this.question,
    required this.options,
    required this.correctAnswer,
    required this.explanation,
  });

  final String id;
  final String question;
  final List<String> options;
  final String correctAnswer;
  final String explanation;

  int get correctAnswerIndex => options.indexOf(correctAnswer);

  bool isCorrect(String answer) => answer == correctAnswer;
}
