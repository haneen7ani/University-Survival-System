
import 'package:flutter/material.dart';

import '../services/api_service.dart';
import '../theme/app_theme.dart';
import '../widgets/common.dart';

class _PlannerEntry {
  _PlannerEntry({
    this.id,
    required this.title,
    required this.course,
    required this.date,
    required this.isDeadline,
    this.completed = false,
  });

  final int? id;
  final String title;
  final String course;
  final DateTime date;
  final bool isDeadline;
  bool completed;

  factory _PlannerEntry.fromJson(Map<String, dynamic> json) {
    return _PlannerEntry(
      id: json['task_id'] as int,
      title: json['title']?.toString() ?? '',
      course: json['course_name']?.toString() ?? '',
      date: DateTime.tryParse(json['due_date']?.toString() ?? '') ??
          DateTime.now(),
      isDeadline: json['task_type'] == 'deadline',
      completed: json['is_completed'] == true,
    );
  }
}

class PlannerScreen extends StatefulWidget {
  const PlannerScreen({super.key});

  @override
  State<PlannerScreen> createState() => _PlannerScreenState();
}

class _PlannerScreenState extends State<PlannerScreen> {
  final List<_PlannerEntry> _entries = [];

  bool _isLoading = true;

  @override
  void initState() {
    super.initState();
    _loadTasks();
  }

  Future<void> _loadTasks() async {
    try {
      final tasks = await ApiService.getTasks();

      if (!mounted) return;

      setState(() {
        _entries
          ..clear()
          ..addAll(
            tasks.map(
              (task) => _PlannerEntry.fromJson(
                task as Map<String, dynamic>,
              ),
            ),
          );
        _isLoading = false;
      });
    } catch (e) {
      if (!mounted) return;

      setState(() {
        _isLoading = false;
      });

      _showMessage('Could not load tasks: $e');
    }
  }

  void _showMessage(String message) {
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(content: Text(message)),
    );
  }

  Future<void> _addEntry() async {
    final entry = await showDialog<_PlannerEntry>(
      context: context,
      builder: (_) => const _TaskFormDialog(),
    );

    if (entry == null || !mounted) return;

    try {
      final result = await ApiService.createTask(
        title: entry.title,
        courseName: entry.course,
        taskType: entry.isDeadline ? 'deadline' : 'study',
        dueDate: entry.date,
      );

      if (!mounted) return;

      setState(() {
        _entries.add(_PlannerEntry.fromJson(result));
      });

      _showMessage('Task added successfully!');
    } catch (e) {
      if (!mounted) return;
      _showMessage('Could not add task: $e');
    }
  }

  Future<void> _toggleEntry(
    _PlannerEntry entry,
    bool completed,
  ) async {
    if (entry.id == null) return;

    try {
      await ApiService.updateTask(
        taskId: entry.id!,
        isCompleted: completed,
      );

      if (!mounted) return;

      setState(() {
        entry.completed = completed;
      });
    } catch (e) {
      if (!mounted) return;
      _showMessage('Could not update task: $e');
    }
  }

  Future<void> _deleteEntry(_PlannerEntry entry) async {
    if (entry.id == null) return;

    try {
      await ApiService.deleteTask(entry.id!);

      if (!mounted) return;

      setState(() {
        _entries.removeWhere((item) => item.id == entry.id);
      });

      _showMessage('Task deleted successfully!');
    } catch (e) {
      if (!mounted) return;
      _showMessage('Could not delete task: $e');
    }
  }

  @override
  Widget build(BuildContext context) {
    final today = DateTime.now();

    final deadlines = _entries
        .where((entry) => entry.isDeadline && !entry.completed)
        .toList()
      ..sort((a, b) => a.date.compareTo(b.date));

    final studyTasks = _entries
        .where((entry) => !entry.isDeadline)
        .toList()
      ..sort((a, b) => a.date.compareTo(b.date));

    return ScreenPage(
      children: [
        ScreenHeader(
          title: 'Study planner',
          subtitle: '${today.day}/${today.month}/${today.year}',
          trailing: HeaderIconButton(
            icon: Icons.notifications_active_outlined,
            tooltip: 'Reminders',
            onPressed: () {},
          ),
        ),

        const SizedBox(height: 20),

        const SectionTitle('Upcoming deadlines'),
        const SizedBox(height: 12),

        if (_isLoading)
          const Center(child: CircularProgressIndicator())
        else if (deadlines.isEmpty)
          const _EmptySection(
            message: 'No upcoming deadlines yet.',
          )
        else
          for (final entry in deadlines) ...[
            _EntryCard(
              entry: entry,
              onChanged: (value) {
                if (value != null) {
                  _toggleEntry(entry, value);
                }
              },
              onDelete: () => _deleteEntry(entry),
            ),
            const SizedBox(height: 8),
          ],

        const SizedBox(height: 20),

        const SectionTitle('My tasks'),
        const SizedBox(height: 12),

        if (_isLoading)
          const Center(child: CircularProgressIndicator())
        else if (studyTasks.isEmpty)
          const _EmptySection(
            message: 'No tasks added yet. Start planning your studies!',
          )
        else
          for (final entry in studyTasks) ...[
            _EntryCard(
              entry: entry,
              onChanged: (value) {
                if (value != null) {
                  _toggleEntry(entry, value);
                }
              },
              onDelete: () => _deleteEntry(entry),
            ),
            const SizedBox(height: 8),
          ],

        const SizedBox(height: 16),

        SizedBox(
          width: double.infinity,
          child: FilledButton.icon(
            onPressed: _addEntry,
            icon: const Icon(Icons.add),
            label: const Text('Add task or deadline'),
          ),
        ),
      ],
    );
  }
}

class _EmptySection extends StatelessWidget {
  const _EmptySection({required this.message});

  final String message;

  @override
  Widget build(BuildContext context) {
    return AppCard(
      child: Center(
        child: Padding(
          padding: const EdgeInsets.all(16),
          child: Text(
            message,
            textAlign: TextAlign.center,
            style: const TextStyle(
              color: AppColors.muted,
              fontSize: 13,
            ),
          ),
        ),
      ),
    );
  }
}

class _TaskFormDialog extends StatefulWidget {
  const _TaskFormDialog();

  @override
  State<_TaskFormDialog> createState() => _TaskFormDialogState();
}

class _TaskFormDialogState extends State<_TaskFormDialog> {
  final _formKey = GlobalKey<FormState>();
  final _titleController = TextEditingController();
  final _courseController = TextEditingController();

  DateTime _selectedDate = DateTime.now();
  bool _isDeadline = false;

  @override
  void dispose() {
    _titleController.dispose();
    _courseController.dispose();
    super.dispose();
  }

  Future<void> _pickDate() async {
    final picked = await showDatePicker(
      context: context,
      initialDate: _selectedDate,
      firstDate: DateTime(2020),
      lastDate: DateTime(2035),
    );

    if (picked != null) {
      setState(() {
        _selectedDate = picked;
      });
    }
  }

  void _save() {
    if (!_formKey.currentState!.validate()) return;

    Navigator.pop(
      context,
      _PlannerEntry(
        title: _titleController.text.trim(),
        course: _courseController.text.trim(),
        date: _selectedDate,
        isDeadline: _isDeadline,
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    return AlertDialog(
      title: const Text('Add new task'),
      content: SingleChildScrollView(
        child: Form(
          key: _formKey,
          child: Column(
            mainAxisSize: MainAxisSize.min,
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              TextFormField(
                controller: _titleController,
                decoration: const InputDecoration(
                  labelText: 'Task title',
                  hintText: 'e.g. Study chapter 3',
                  border: OutlineInputBorder(),
                ),
                validator: (value) {
                  if (value == null || value.trim().isEmpty) {
                    return 'Please enter a task title';
                  }
                  return null;
                },
              ),
              const SizedBox(height: 16),
              TextFormField(
                controller: _courseController,
                decoration: const InputDecoration(
                  labelText: 'Course name',
                  hintText: 'e.g. Data Structures',
                  border: OutlineInputBorder(),
                ),
              ),
              const SizedBox(height: 16),
              const Text(
                'Task type',
                style: TextStyle(fontWeight: FontWeight.w600),
              ),
              const SizedBox(height: 8),
              DropdownButtonFormField<bool>(
                initialValue: _isDeadline,
                decoration: const InputDecoration(
                  border: OutlineInputBorder(),
                ),
                items: const [
                  DropdownMenuItem(
                    value: false,
                    child: Text('Study task'),
                  ),
                  DropdownMenuItem(
                    value: true,
                    child: Text('Deadline'),
                  ),
                ],
                onChanged: (value) {
                  if (value != null) {
                    setState(() {
                      _isDeadline = value;
                    });
                  }
                },
              ),
              const SizedBox(height: 16),
              const Text(
                'Due date',
                style: TextStyle(fontWeight: FontWeight.w600),
              ),
              const SizedBox(height: 8),
              OutlinedButton.icon(
                onPressed: _pickDate,
                icon: const Icon(Icons.calendar_month),
                label: Text(
                  '${_selectedDate.day}/${_selectedDate.month}/${_selectedDate.year}',
                ),
              ),
            ],
          ),
        ),
      ),
      actions: [
        TextButton(
          onPressed: () => Navigator.pop(context),
          child: const Text('Cancel'),
        ),
        FilledButton(
          onPressed: _save,
          child: const Text('Save'),
        ),
      ],
    );
  }
}

class _EntryCard extends StatelessWidget {
  const _EntryCard({
    required this.entry,
    required this.onChanged,
    required this.onDelete,
  });

  final _PlannerEntry entry;
  final ValueChanged<bool?> onChanged;
  final VoidCallback onDelete;

  @override
  Widget build(BuildContext context) {
    return AppCard(
      child: Row(
        children: [
          Checkbox(
            value: entry.completed,
            onChanged: onChanged,
          ),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  entry.title,
                  style: TextStyle(
                    fontSize: 15,
                    fontWeight: FontWeight.w600,
                    decoration:
                        entry.completed ? TextDecoration.lineThrough : null,
                    color: entry.completed ? AppColors.muted : AppColors.ink,
                  ),
                ),
                const SizedBox(height: 4),
                Text(
                  entry.course.isEmpty ? 'General' : entry.course,
                  style: const TextStyle(
                    fontSize: 12,
                    color: AppColors.muted,
                  ),
                ),
                const SizedBox(height: 4),
                Text(
                  'Due: ${entry.date.day}/${entry.date.month}/${entry.date.year}',
                  style: const TextStyle(
                    fontSize: 12,
                    color: AppColors.muted,
                  ),
                ),
                const SizedBox(height: 4),
                Text(
                  entry.isDeadline ? 'Deadline' : 'Study task',
                  style: const TextStyle(
                    fontSize: 12,
                    fontWeight: FontWeight.w600,
                    color: AppColors.primary,
                  ),
                ),
              ],
            ),
          ),
          IconButton(
            onPressed: onDelete,
            tooltip: 'Delete task',
            icon: const Icon(
              Icons.delete_outline,
              color: Colors.red,
            ),
          ),
        ],
      ),
    );
  }
}
