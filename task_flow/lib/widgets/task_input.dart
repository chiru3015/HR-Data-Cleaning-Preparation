import 'package:material_ui/material_ui.dart';

import '../utils/app_theme.dart';

class TaskInput extends StatelessWidget {
  const TaskInput({
    super.key,
    required this.controller,
    required this.onAdd,
    required this.onChanged,
    this.errorText,
  });

  static const String emptyTaskMessage = 'Enter a task before adding it.';

  final TextEditingController controller;
  final VoidCallback onAdd;
  final ValueChanged<String> onChanged;
  final String? errorText;

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.all(12),
      decoration: BoxDecoration(
        color: AppColors.surface,
        borderRadius: BorderRadius.circular(16),
        border: Border.all(
          color: AppColors.secondaryText.withValues(alpha: 0.12),
        ),
      ),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: <Widget>[
          Expanded(
            child: TextField(
              key: const Key('task-input-field'),
              controller: controller,
              onChanged: onChanged,
              onSubmitted: (_) => onAdd(),
              textInputAction: TextInputAction.done,
              decoration: InputDecoration(
                hintText: 'What needs to be done?',
                errorText: errorText,
                prefixIcon: const Icon(
                  Icons.add_task_rounded,
                  color: AppColors.accent,
                  size: 20,
                ),
              ),
            ),
          ),
          const SizedBox(width: 8),
          SizedBox(
            width: 92,
            child: ElevatedButton.icon(
              key: const Key('add-task-button'),
              onPressed: onAdd,
              icon: const Icon(Icons.add_rounded, size: 18),
              label: const Text('Add'),
              style: ElevatedButton.styleFrom(
                padding: const EdgeInsets.symmetric(vertical: 14),
              ),
            ),
          ),
        ],
      ),
    );
  }
}
