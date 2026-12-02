import 'package:material_ui/material_ui.dart';

import '../models/task.dart';
import '../utils/app_theme.dart';
import '../widgets/task_input.dart';
import '../widgets/task_summary.dart';
import '../widgets/task_tile.dart';

class TodoScreen extends StatefulWidget {
  const TodoScreen({super.key});

  @override
  State<TodoScreen> createState() => _TodoScreenState();
}

class _TodoScreenState extends State<TodoScreen> {
  final List<Task> _tasks = <Task>[];
  final TextEditingController _taskController = TextEditingController();

  String? _inputError;

  int get _completedCount =>
      _tasks.where((Task task) => task.isCompleted).length;

  int get _remainingCount => _tasks.length - _completedCount;

  double get _progress => _tasks.isEmpty ? 0 : _completedCount / _tasks.length;

  @override
  void dispose() {
    _taskController.dispose();
    super.dispose();
  }

  void _addTask() {
    final String title = _taskController.text.trim();

    if (title.isEmpty) {
      setState(() {
        _inputError = TaskInput.emptyTaskMessage;
      });
      return;
    }

    setState(() {
      _tasks.add(Task(title: title));
      _taskController.clear();
      _inputError = null;
    });
  }

  void _handleInputChanged(String value) {
    if (_inputError != null) {
      setState(() {
        _inputError = null;
      });
    }
  }

  void _toggleTask(Task task, bool isCompleted) {
    setState(() {
      final int index = _tasks.indexWhere((Task item) => item.id == task.id);
      if (index == -1) {
        return;
      }
      _tasks[index] = task.copyWith(isCompleted: isCompleted);
    });
  }

  void _deleteTask(Task task) {
    final int index = _tasks.indexWhere((Task item) => item.id == task.id);
    if (index == -1) {
      return;
    }

    setState(() {
      _tasks.removeAt(index);
    });

    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(
        content: const Text('Task deleted'),
        action: SnackBarAction(
          label: 'Undo',
          onPressed: () {
            setState(() {
              final int restoreIndex = index < _tasks.length
                  ? index
                  : _tasks.length;
              _tasks.insert(restoreIndex, task);
            });
          },
        ),
      ),
    );
  }

  void _clearCompleted() {
    final int clearedCount = _completedCount;

    if (clearedCount == 0) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('No completed tasks to clear.')),
      );
      return;
    }

    setState(() {
      _tasks.removeWhere((Task task) => task.isCompleted);
    });

    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(
        content: Text(
          'Cleared $clearedCount completed '
          '${clearedCount == 1 ? 'task' : 'tasks'}.',
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: SafeArea(
        child: LayoutBuilder(
          builder: (BuildContext context, BoxConstraints constraints) {
            final bool isWide = constraints.maxWidth >= 800;
            final double horizontalPadding = isWide ? 32 : 16;
            final double verticalPadding = isWide ? 28 : 16;

            return Center(
              child: ConstrainedBox(
                constraints: BoxConstraints(
                  maxWidth: isWide ? 980 : double.infinity,
                ),
                child: Padding(
                  padding: EdgeInsets.symmetric(
                    horizontal: horizontalPadding,
                    vertical: verticalPadding,
                  ),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.stretch,
                    children: <Widget>[
                      _buildHeader(isWide),
                      const SizedBox(height: 20),
                      TaskInput(
                        controller: _taskController,
                        onAdd: _addTask,
                        onChanged: _handleInputChanged,
                        errorText: _inputError,
                      ),
                      const SizedBox(height: 16),
                      TaskSummary(
                        totalTasks: _tasks.length,
                        completedTasks: _completedCount,
                        remainingTasks: _remainingCount,
                        progress: _progress,
                      ),
                      const SizedBox(height: 18),
                      Row(
                        children: <Widget>[
                          const Expanded(
                            child: Text(
                              'Your tasks',
                              style: TextStyle(
                                color: AppColors.primaryText,
                                fontSize: 16,
                                fontWeight: FontWeight.w600,
                              ),
                            ),
                          ),
                          TextButton.icon(
                            key: const Key('clear-completed-button'),
                            onPressed: _clearCompleted,
                            icon: const Icon(
                              Icons.delete_sweep_rounded,
                              size: 18,
                            ),
                            label: const Text('Clear completed'),
                          ),
                        ],
                      ),
                      const SizedBox(height: 4),
                      Expanded(child: _buildTaskArea()),
                    ],
                  ),
                ),
              ),
            );
          },
        ),
      ),
    );
  }

  Widget _buildHeader(bool isWide) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: <Widget>[
        Row(
          children: <Widget>[
            Container(
              width: isWide ? 52 : 44,
              height: isWide ? 52 : 44,
              decoration: BoxDecoration(
                color: AppColors.secondarySurface,
                borderRadius: BorderRadius.circular(14),
                border: Border.all(
                  color: AppColors.accent.withValues(alpha: 0.35),
                ),
              ),
              child: Icon(
                Icons.check_circle_rounded,
                color: AppColors.accent,
                size: isWide ? 30 : 26,
              ),
            ),
            const SizedBox(width: 12),
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: <Widget>[
                  Text(
                    'TaskFlow',
                    style: TextStyle(
                      color: AppColors.primaryText,
                      fontSize: isWide ? 28 : 24,
                      fontWeight: FontWeight.w800,
                    ),
                  ),
                  const SizedBox(height: 2),
                  const Text(
                    'Daily task manager',
                    overflow: TextOverflow.ellipsis,
                    style: TextStyle(
                      color: AppColors.secondaryText,
                      fontSize: 12,
                    ),
                  ),
                ],
              ),
            ),
          ],
        ),
        const SizedBox(height: 18),
        Text(
          'Welcome back',
          style: TextStyle(
            color: AppColors.primaryText,
            fontSize: isWide ? 20 : 18,
            fontWeight: FontWeight.w600,
          ),
        ),
        const SizedBox(height: 4),
        const Text(
          'Plan your day, one task at a time.',
          style: TextStyle(color: AppColors.secondaryText, fontSize: 13),
        ),
      ],
    );
  }

  Widget _buildTaskArea() {
    if (_tasks.isEmpty) {
      return _buildEmptyState();
    }

    return ListView.builder(
      padding: const EdgeInsets.only(bottom: 8),
      itemCount: _tasks.length,
      itemBuilder: (BuildContext context, int index) {
        final Task task = _tasks[index];
        return TaskTile(
          task: task,
          onToggle: (bool value) => _toggleTask(task, value),
          onDelete: _deleteTask,
        );
      },
    );
  }

  Widget _buildEmptyState() {
    return LayoutBuilder(
      builder: (BuildContext context, BoxConstraints listConstraints) {
        return SingleChildScrollView(
          child: ConstrainedBox(
            constraints: BoxConstraints(minHeight: listConstraints.maxHeight),
            child: Center(
              child: Column(
                mainAxisSize: MainAxisSize.min,
                children: <Widget>[
                  Container(
                    width: 88,
                    height: 88,
                    decoration: BoxDecoration(
                      color: AppColors.secondarySurface,
                      shape: BoxShape.circle,
                      border: Border.all(
                        color: AppColors.accent.withValues(alpha: 0.25),
                      ),
                    ),
                    child: const Icon(
                      Icons.checklist_rounded,
                      color: AppColors.accent,
                      size: 44,
                    ),
                  ),
                  const SizedBox(height: 16),
                  const Text(
                    'No tasks yet',
                    style: TextStyle(
                      color: AppColors.primaryText,
                      fontSize: 18,
                      fontWeight: FontWeight.w700,
                    ),
                  ),
                  const SizedBox(height: 8),
                  const Text(
                    'Add your first task above to get started.',
                    textAlign: TextAlign.center,
                    style: TextStyle(
                      color: AppColors.secondaryText,
                      fontSize: 13,
                    ),
                  ),
                ],
              ),
            ),
          ),
        );
      },
    );
  }
}
