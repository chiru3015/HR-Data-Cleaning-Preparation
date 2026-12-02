class Task {
  Task({required this.title, String? id, this.isCompleted = false})
    : id = id ?? _generateId();

  static int _idCounter = 0;

  final String id;
  final String title;
  final bool isCompleted;

  static String _generateId() {
    _idCounter += 1;
    return 'task-$_idCounter-${DateTime.now().microsecondsSinceEpoch}';
  }

  Task copyWith({String? title, bool? isCompleted}) {
    return Task(
      id: id,
      title: title ?? this.title,
      isCompleted: isCompleted ?? this.isCompleted,
    );
  }

  bool get isPending => !isCompleted;
}
