import '../models/quiz_question.dart';

const List<QuizQuestion> quizQuestions = [
  QuizQuestion(
    id: 'q1',
    question:
        'Which language is primarily used to develop Flutter applications?',
    options: ['Java', 'Dart', 'Python', 'C'],
    correctAnswer: 'Dart',
    explanation: 'Flutter applications are written in Dart, which compiles to native code.',
  ),
  QuizQuestion(
    id: 'q2',
    question: 'Which company developed Flutter?',
    options: ['Microsoft', 'Google', 'Apple', 'Meta'],
    correctAnswer: 'Google',
    explanation: 'Flutter is an open-source UI toolkit created by Google.',
  ),
  QuizQuestion(
    id: 'q3',
    question: 'What does CPU stand for?',
    options: [
      'Central Processing Unit',
      'Computer Personal Unit',
      'Central Program Utility',
      'Control Processing User',
    ],
    correctAnswer: 'Central Processing Unit',
    explanation: 'CPU stands for Central Processing Unit, the main processor of a computer.',
  ),
  QuizQuestion(
    id: 'q4',
    question:
        'Which widget is commonly used to arrange Flutter children vertically?',
    options: ['Row', 'Stack', 'Column', 'Container'],
    correctAnswer: 'Column',
    explanation: 'The Column widget lays out its children vertically.',
  ),
  QuizQuestion(
    id: 'q5',
    question: 'Which data type represents true or false values in Dart?',
    options: ['String', 'int', 'double', 'bool'],
    correctAnswer: 'bool',
    explanation:
        'The bool type represents boolean values true and false in Dart.',
  ),
  QuizQuestion(
    id: 'q6',
    question: 'What does HTML stand for?',
    options: [
      'HyperText Markup Language',
      'HighText Machine Language',
      'Hyper Transfer Main Language',
      'Home Tool Markup Language',
    ],
    correctAnswer: 'HyperText Markup Language',
    explanation: 'HTML stands for HyperText Markup Language, used to structure web pages.',
  ),
  QuizQuestion(
    id: 'q7',
    question:
        'Which device is primarily used to connect a computer to a network?',
    options: ['Monitor', 'Network interface card', 'Keyboard', 'Printer'],
    correctAnswer: 'Network interface card',
    explanation:
        'A network interface card (NIC) connects a computer to a network.',
  ),
  QuizQuestion(
    id: 'q8',
    question: 'What is the output of 5 + 3 in basic arithmetic?',
    options: ['6', '7', '8', '9'],
    correctAnswer: '8',
    explanation: '5 plus 3 equals 8.',
  ),
  QuizQuestion(
    id: 'q9',
    question: 'Which of the following is an example of an operating system?',
    options: ['Flutter', 'Windows', 'HTML', 'Python'],
    correctAnswer: 'Windows',
    explanation: 'Windows is an operating system developed by Microsoft.',
  ),
  QuizQuestion(
    id: 'q10',
    question: 'What does URL stand for?',
    options: [
      'Uniform Resource Locator',
      'Universal Record Link',
      'User Reference Location',
      'Uniform Reading Language',
    ],
    correctAnswer: 'Uniform Resource Locator',
    explanation: 'URL stands for Uniform Resource Locator, the address of a web resource.',
  ),
];
