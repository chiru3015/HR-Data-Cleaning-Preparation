import 'package:flutter_test/flutter_test.dart';
import 'package:task_flow/models/task.dart';

void main() {
  group('Task model', () {
    test('stores its id and title and starts as pending', () {
      final Task task = Task(id: 'task-1', title: 'Review notes');

      expect(task.id, 'task-1');
      expect(task.title, 'Review notes');
      expect(task.isCompleted, isFalse);
      expect(task.isPending, isTrue);
    });

    test('generates a non-empty unique id when none is supplied', () {
      final Task first = Task(title: 'First');
      final Task second = Task(title: 'Second');

      expect(first.id, isNotEmpty);
      expect(second.id, isNotEmpty);
      expect(first.id, isNot(second.id));
    });

    test('copyWith changes completion without changing identity', () {
      final Task task = Task(id: 'task-2', title: 'Finish report');

      final Task completed = task.copyWith(isCompleted: true);

      expect(completed.id, task.id);
      expect(completed.title, task.title);
      expect(completed.isCompleted, isTrue);
      expect(completed.isPending, isFalse);

      final Task pendingAgain = completed.copyWith(isCompleted: false);
      expect(pendingAgain.isCompleted, isFalse);
      expect(task.isCompleted, isFalse);
    });

    test('copyWith can change the title', () {
      final Task task = Task(id: 'task-3', title: 'Old title');

      final Task renamed = task.copyWith(title: 'New title');

      expect(renamed.id, 'task-3');
      expect(renamed.title, 'New title');
    });
  });
}
