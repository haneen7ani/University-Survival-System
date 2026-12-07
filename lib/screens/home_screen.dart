
import 'package:flutter/material.dart';

import '../services/api_service.dart';
import '../theme/app_theme.dart';
import '../widgets/common.dart';
import '../widgets/pip.dart';
import '../widgets/profile_avatar.dart';
import 'companion_screen.dart';
import 'profile_screen.dart';

class HomeScreen extends StatefulWidget {
  const HomeScreen({super.key, required this.onNavigate});

  final ValueChanged<int> onNavigate;

  @override
  State<HomeScreen> createState() => _HomeScreenState();
}

class _Task {
  _Task({
    required this.id,
    required this.title,
    required this.course,
    required this.dueDate,
    required this.done,
  });

  final int id;
  final String title;
  final String course;
  final DateTime? dueDate;
  bool done;

  factory _Task.fromJson(Map<String, dynamic> json) {
    return _Task(
      id: (json['task_id'] ?? json['id'] ?? 0) as int,
      title: json['title']?.toString() ?? '',
      course: json['course_name']?.toString() ?? '',
      dueDate: DateTime.tryParse(json['due_date']?.toString() ?? ''),
      done: json['is_completed'] == true,
    );
  }
}

class _HomeData {
  const _HomeData({
    required this.name,
    required this.gpa,
    required this.tasks,
  });

  final String name;
  final double gpa;
  final List<_Task> tasks;
}

class _HomeScreenState extends State<HomeScreen> {
  late Future<_HomeData> _homeFuture;

  @override
  void initState() {
    super.initState();
    _homeFuture = _loadHomeData();
  }

  Future<_HomeData> _loadHomeData() async {
    final token = ApiService.accessToken;

    if (token == null) {
      throw Exception('Please login first');
    }

    final results = await Future.wait([
      ApiService.getMyStudent(token),
      ApiService.getTasks(),
    ]);

    final student = results[0] as Map<String, dynamic>;
    final tasksJson = results[1] as List<dynamic>;

    final tasks = tasksJson.map((item) {
      return _Task.fromJson(
        Map<String, dynamic>.from(item as Map),
      );
    }).toList();

    final gpa = double.tryParse(student['gpa']?.toString() ?? '') ?? 0.0;

    return _HomeData(
      name: student['name']?.toString() ?? '',
      gpa: gpa,
      tasks: tasks,
    );
  }

  void _retry() {
    setState(() {
      _homeFuture = _loadHomeData();
    });
  }

  DateTime _dateOnly(DateTime date) {
    return DateTime(date.year, date.month, date.day);
  }

  String _dateLabel() {
    final now = DateTime.now();

    const weekdays = [
      'Monday',
      'Tuesday',
      'Wednesday',
      'Thursday',
      'Friday',
      'Saturday',
      'Sunday',
    ];

    const months = [
      'January',
      'February',
      'March',
      'April',
      'May',
      'June',
      'July',
      'August',
      'September',
      'October',
      'November',
      'December',
    ];

    return '${weekdays[now.weekday - 1]}, ${now.day} ${months[now.month - 1]}';
  }

  List<_Task> _todayTasks(List<_Task> tasks) {
    final today = _dateOnly(DateTime.now());

    return tasks.where((task) {
      if (task.dueDate == null) return false;
      return _dateOnly(task.dueDate!) == today;
    }).toList();
  }

  _Task? _nextDeadline(List<_Task> tasks) {
    final pending = tasks.where((task) {
      return !task.done && task.dueDate != null;
    }).toList();

    if (pending.isEmpty) return null;

    pending.sort((a, b) => a.dueDate!.compareTo(b.dueDate!));

    return pending.first;
  }

  String _deadlineValue(_Task? task) {
    if (task == null) return '--';

    final today = _dateOnly(DateTime.now());
    final deadline = _dateOnly(task.dueDate!);
    final difference = deadline.difference(today).inDays;

    if (difference < 0) return 'Overdue';
    if (difference == 0) return 'Today';
    if (difference == 1) return '1 day';

    return '$difference days';
  }

  Future<void> _toggleTask(_Task task, bool value) async {
    final previousValue = task.done;

    setState(() {
      task.done = value;
    });

    try {
      await ApiService.updateTask(
        taskId: task.id,
        isCompleted: value,
      );
    } catch (e) {
      if (!mounted) return;

      setState(() {
        task.done = previousValue;
      });

      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(
          content: Text('Could not update task. Please try again.'),
        ),
      );
    }
  }

  @override
  Widget build(BuildContext context) {
    return FutureBuilder<_HomeData>(
      future: _homeFuture,
      builder: (context, snapshot) {
        if (snapshot.connectionState == ConnectionState.waiting) {
          return const ScreenPage(
            children: [
              SizedBox(
                height: 300,
                child: Center(child: CircularProgressIndicator()),
              ),
            ],
          );
        }

        if (snapshot.hasError) {
          return ScreenPage(
            children: [
              const SizedBox(height: 100),
              const Center(
                child: Text(
                  'Could not load your dashboard.',
                  textAlign: TextAlign.center,
                ),
              ),
              const SizedBox(height: 12),
              Center(
                child: FilledButton(
                  onPressed: _retry,
                  child: const Text('Try again'),
                ),
              ),
            ],
          );
        }

        final data = snapshot.data!;
        final todayTasks = _todayTasks(data.tasks);
        final completedToday =
            todayTasks.where((task) => task.done).length;
        final nextTask = _nextDeadline(data.tasks);

        return ScreenPage(
          children: [
            Row(
              children: [
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        _dateLabel(),
                        style: const TextStyle(
                          fontSize: 13,
                          color: AppColors.muted,
                        ),
                      ),
                      const SizedBox(height: 2),
                      Text(
                        data.name.trim().isEmpty
                            ? 'Good evening'
                            : 'Good evening, ${data.name}',
                        maxLines: 1,
                        overflow: TextOverflow.ellipsis,
                        style: AppTheme.heading(26),
                      ),
                    ],
                  ),
                ),
                HeaderIconButton(
                  icon: Icons.notifications_none,
                  tooltip: 'Notifications',
                  onPressed: () {},
                ),
                const SizedBox(width: 8),
                Semantics(
                  button: true,
                  label: 'Open profile',
                  child: InkWell(
                    customBorder: const CircleBorder(),
                    onTap: () => Navigator.of(context).push(
                      MaterialPageRoute<void>(
                        builder: (_) => const ProfileScreen(),
                      ),
                    ),
                    child: const ProfileAvatar(size: 44),
                  ),
                ),
              ],
            ),

            const SizedBox(height: 16),

            _CompanionCard(
              completedTasks: completedToday,
              totalTasks: todayTasks.length,
              onTap: () => Navigator.of(context).push(
                MaterialPageRoute<void>(
                  builder: (_) => const CompanionScreen(),
                ),
              ),
            ),

            const SizedBox(height: 16),

            Row(
              children: [
                Expanded(
                  child: _StatCard(
                    label: 'Cumulative GPA',
                    value: data.gpa.toStringAsFixed(2),
                    caption: 'out of 4.00',
                    onTap: () => widget.onNavigate(3),
                  ),
                ),
                const SizedBox(width: 12),
                Expanded(
                  child: _StatCard(
                    label: 'Next deadline',
                    value: _deadlineValue(nextTask),
                    caption: nextTask == null
                        ? 'No pending tasks'
                        : '${nextTask.course} · ${nextTask.title}',
                    onTap: () => widget.onNavigate(2),
                  ),
                ),
              ],
            ),

            const SizedBox(height: 20),

            Row(
              children: [
                const Expanded(child: SectionTitle('Today')),
                TextButton(
                  onPressed: () => widget.onNavigate(2),
                  child: const Text(
                    'See planner',
                    style: TextStyle(
                      fontWeight: FontWeight.w600,
                      color: Color.fromARGB(255, 56, 50, 112),
                    ),
                  ),
                ),
              ],
            ),

            const SizedBox(height: 4),

            if (todayTasks.isEmpty)
              const AppCard(
                child: Text(
                  'No tasks due today. Enjoy your free time!',
                  style: TextStyle(
                    fontSize: 14,
                    color: AppColors.muted,
                  ),
                ),
              )
            else
              for (final task in todayTasks) ...[
                AppCard(
                  padding: EdgeInsets.zero,
                  child: CheckboxListTile(
                    value: task.done,
                    onChanged: (value) {
                      if (value != null) {
                        _toggleTask(task, value);
                      }
                    },
                    controlAffinity: ListTileControlAffinity.leading,
                    activeColor: const Color.fromARGB(255, 51, 48, 112),
                    title: Text(
                      task.title,
                      style: TextStyle(
                        fontSize: 15,
                        fontWeight: FontWeight.w600,
                        color: task.done ? AppColors.muted : AppColors.ink,
                        decoration:
                            task.done ? TextDecoration.lineThrough : null,
                      ),
                    ),
                    subtitle: Text(
                      task.course,
                      style: const TextStyle(
                        fontSize: 12,
                        color: AppColors.muted,
                      ),
                    ),
                  ),
                ),
                const SizedBox(height: 8),
              ],

            const SizedBox(height: 8),

            AppCard(
              radius: 20,
              onTap: () => widget.onNavigate(4),
              child: Row(
                children: [
                  Container(
                    width: 40,
                    height: 40,
                    decoration: BoxDecoration(
                      color: AppColors.primarySoft,
                      borderRadius: BorderRadius.circular(12),
                    ),
                    child: const Icon(
                      Icons.explore_outlined,
                      color: Color.fromARGB(255, 51, 48, 112),
                    ),
                  ),
                  const SizedBox(width: 12),
                  const Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          'University guide',
                          style: TextStyle(
                            fontSize: 15,
                            fontWeight: FontWeight.w600,
                          ),
                        ),
                        Text(
                          'Registration, fees and common questions',
                          style: TextStyle(
                            fontSize: 12,
                            color: AppColors.muted,
                          ),
                        ),
                      ],
                    ),
                  ),
                  const Icon(
                    Icons.chevron_right,
                    color: AppColors.muted,
                  ),
                ],
              ),
            ),
          ],
        );
      },
    );
  }
}

class _CompanionCard extends StatelessWidget {
  const _CompanionCard({
    required this.completedTasks,
    required this.totalTasks,
    required this.onTap,
  });

  final int completedTasks;
  final int totalTasks;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) {
    final progress = totalTasks == 0
        ? 0.0
        : (completedTasks / totalTasks).clamp(0.0, 1.0);

    return Material(
      color: const Color.fromARGB(255, 51, 48, 112),
      borderRadius: BorderRadius.circular(20),
      clipBehavior: Clip.antiAlias,
      child: InkWell(
        onTap: onTap,
        child: Padding(
          padding: const EdgeInsets.all(16),
          child: Row(
            children: [
              const Pip(size: 64),
              const SizedBox(width: 14),
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      'Pip · Level 3',
                      style: AppTheme.heading(17, color: Colors.white),
                    ),
                    const SizedBox(height: 6),
                    Text(
                      '$completedTasks of $totalTasks tasks done today',
                      style: const TextStyle(
                        fontSize: 13,
                        color: AppColors.onPrimarySoft,
                      ),
                    ),
                    const SizedBox(height: 6),
                    ClipRRect(
                      borderRadius: BorderRadius.circular(4),
                      child: LinearProgressIndicator(
                        value: progress,
                        minHeight: 8,
                        backgroundColor: const Color(0x47FFFFFF),
                        valueColor:
                            const AlwaysStoppedAnimation<Color>(
                          AppColors.amber,
                        ),
                      ),
                    ),
                    const SizedBox(height: 6),
                    const Text(
                      '120 / 200 XP',
                      style: TextStyle(
                        fontSize: 12,
                        color: AppColors.onPrimarySoft,
                      ),
                    ),
                  ],
                ),
              ),
              const Icon(
                Icons.chevron_right,
                color: Colors.white,
              ),
            ],
          ),
        ),
      ),
    );
  }
}

class _StatCard extends StatelessWidget {
  const _StatCard({
    required this.label,
    required this.value,
    required this.caption,
    required this.onTap,
  });

  final String label;
  final String value;
  final String caption;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) {
    return AppCard(
      radius: 20,
      onTap: onTap,
      child: SizedBox(
        height: 80,
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              label,
              style: const TextStyle(
                fontSize: 12,
                fontWeight: FontWeight.w600,
                color: AppColors.muted,
              ),
            ),
            const SizedBox(height: 6),
            Text(value, style: AppTheme.heading(32)),
            const SizedBox(height: 6),
            Text(
              caption,
              maxLines: 1,
              overflow: TextOverflow.ellipsis,
              style: const TextStyle(
                fontSize: 12,
                color: AppColors.muted,
              ),
            ),
          ],
        ),
      ),
    );
  }
}
