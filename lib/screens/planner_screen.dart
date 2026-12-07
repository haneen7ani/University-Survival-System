import 'package:flutter/material.dart';

import '../services/api_service.dart';
import '../theme/app_theme.dart';
import '../widgets/common.dart';

class _Day {
  const _Day(this.name, this.number, this.dot);

  final String name;
  final int number;
  final Color? dot;
}

const _week = <_Day>[
  _Day('Sat', 21, AppColors.amber),
  _Day('Sun', 22, null),
  _Day('Mon', 23, Color.fromARGB(255, 55, 53, 112)),
  _Day('Tue', 24, AppColors.orange),
  _Day('Wed', 25, null),
  _Day('Thu', 26, AppColors.orange),
  _Day('Fri', 27, null),
];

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
  int _selected = 0;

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
    return ScreenPage(
      children: [
        ScreenHeader(
          title: 'Study planner',
          subtitle: 'November 2026',
          trailing: HeaderIconButton(
            icon: Icons.notifications_active_outlined,
            tooltip: 'Reminders are on',
            onPressed: () {},
          ),
        ),
        const SizedBox(height: 16),
        Row(
          children: [
            for (var i = 0; i < _week.length; i++)
              Expanded(
                child: _DayButton(
                  day: _week[i],
                  selected: i == _selected,
                  onTap: () => setState(() => _selected = i),
                ),
              ),
          ],
        ),
        const SizedBox(height: 16),
        const SectionTitle('Today'),
        const SizedBox(height: 12),
        const _SessionCard(
          time: '4:00 PM',
          length: '1 h',
          title: 'Review lecture 6',
          detail: 'Data Structures · Study session',
          tag: 'Study',
          tagBackground: AppColors.primarySoft,
          tagForeground: Color.fromARGB(255, 51, 46, 112),
        ),
        const SizedBox(height: 8),
        const _SessionCard(
          time: '6:00 PM',
          length: '45 min',
          title: 'Problem set',
          detail: 'Discrete Mathematics · Task',
          tag: 'Task',
          tagBackground: AppColors.border,
          tagForeground: Color(0xFF3A3A58),
        ),
        const SizedBox(height: 20),
        const SectionTitle('Upcoming deadlines'),
        const SizedBox(height: 12),
        const _DeadlineCard(
          title: 'Assignment 2',
          detail: 'Database Systems · Tue 24 Nov, 11:59 PM',
          reminder: 'Reminder 1 day before',
          badge: '3 days',
          badgeBackground: AppColors.amberSoft,
          badgeForeground: AppColors.amberInk,
        ),
        const SizedBox(height: 8),
        const _DeadlineCard(
          title: 'Quiz 1',
          detail: 'Probability & Statistics · Thu 26 Nov',
          reminder: 'Reminder 2 days before',
          badge: '5 days',
          badgeBackground: AppColors.primarySoft,
          badgeForeground: Color.fromARGB(255, 50, 46, 112),
        ),
        const SizedBox(height: 20),
        const SectionTitle('My tasks'),
        const SizedBox(height: 12),
        if (_isLoading)
          const Center(
            child: Padding(
              padding: EdgeInsets.all(20),
              child: CircularProgressIndicator(),
            ),
          )
        else if (_entries.isEmpty)
          const AppCard(
            child: Center(
              child: Padding(
                padding: EdgeInsets.all(12),
                child: Text(
                  'No tasks added yet. Start planning your studies!',
                  textAlign: TextAlign.center,
                  style: TextStyle(
                    color: AppColors.muted,
                    fontSize: 13,
                  ),
                ),
              ),
            ),
          )
        else
          for (final entry in _entries) ...[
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

class _DayButton extends StatelessWidget {
  const _DayButton({
    required this.day,
    required this.selected,
    required this.onTap,
  });

  final _Day day;
  final bool selected;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) {
    return Semantics(
      button: true,
      selected: selected,
      label: '${day.name} ${day.number}',
      child: Material(
        color: selected
            ? const Color.fromARGB(255, 54, 51, 110)
            : Colors.transparent,
        borderRadius: BorderRadius.circular(16),
        child: InkWell(
          borderRadius: BorderRadius.circular(16),
          onTap: onTap,
          child: SizedBox(
            height: 72,
            child: Column(
              mainAxisAlignment: MainAxisAlignment.center,
              children: [
                Text(
                  day.name,
                  style: TextStyle(
                    fontSize: 12,
                    fontWeight: FontWeight.w600,
                    color: selected ? Colors.white : AppColors.muted,
                  ),
                ),
                const SizedBox(height: 4),
                Text(
                  '${day.number}',
                  style: AppTheme.heading(
                    18,
                    color: selected ? Colors.white : AppColors.ink,
                  ),
                ),
                const SizedBox(height: 4),
                Container(
                  width: 6,
                  height: 6,
                  decoration: BoxDecoration(
                    color: day.dot ?? Colors.transparent,
                    shape: BoxShape.circle,
                  ),
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }
}

class _SessionCard extends StatelessWidget {
  const _SessionCard({
    required this.time,
    required this.length,
    required this.title,
    required this.detail,
    required this.tag,
    required this.tagBackground,
    required this.tagForeground,
  });

  final String time;
  final String length;
  final String title;
  final String detail;
  final String tag;
  final Color tagBackground;
  final Color tagForeground;

  @override
  Widget build(BuildContext context) {
    return AppCard(
      child: Row(
        children: [
          SizedBox(
            width: 62,
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  time,
                  style: const TextStyle(
                    fontSize: 14,
                    fontWeight: FontWeight.w700,
                  ),
                ),
                const SizedBox(height: 2),
                Text(
                  length,
                  style: const TextStyle(
                    fontSize: 12,
                    color: AppColors.muted,
                  ),
                ),
              ],
            ),
          ),
          const SizedBox(width: 12),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  title,
                  style: const TextStyle(
                    fontSize: 15,
                    fontWeight: FontWeight.w600,
                  ),
                ),
                const SizedBox(height: 2),
                Text(
                  detail,
                  style: const TextStyle(
                    fontSize: 12,
                    color: AppColors.muted,
                  ),
                ),
              ],
            ),
          ),
          Pill(
            tag,
            background: tagBackground,
            foreground: tagForeground,
          ),
        ],
      ),
    );
  }
}

class _DeadlineCard extends StatelessWidget {
  const _DeadlineCard({
    required this.title,
    required this.detail,
    required this.reminder,
    required this.badge,
    required this.badgeBackground,
    required this.badgeForeground,
  });

  final String title;
  final String detail;
  final String reminder;
  final String badge;
  final Color badgeBackground;
  final Color badgeForeground;

  @override
  Widget build(BuildContext context) {
    return AppCard(
      child: Row(
        children: [
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  title,
                  style: const TextStyle(
                    fontSize: 15,
                    fontWeight: FontWeight.w600,
                  ),
                ),
                const SizedBox(height: 3),
                Text(
                  detail,
                  style: const TextStyle(
                    fontSize: 12,
                    color: AppColors.muted,
                  ),
                ),
                const SizedBox(height: 3),
                Row(
                  children: [
                    const Icon(
                      Icons.notifications_none,
                      size: 14,
                      color: Color.fromARGB(255, 55, 50, 112),
                    ),
                    const SizedBox(width: 4),
                    Text(
                      reminder,
                      style: const TextStyle(
                        fontSize: 12,
                        fontWeight: FontWeight.w600,
                        color: Color.fromARGB(255, 56, 51, 112),
                      ),
                    ),
                  ],
                ),
              ],
            ),
          ),
          const SizedBox(width: 12),
          Pill(
            badge,
            background: badgeBackground,
            foreground: badgeForeground,
          ),
        ],
      ),
    );
  }
}
