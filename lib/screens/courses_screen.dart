
import 'package:flutter/material.dart';

import '../services/api_service.dart';
import '../theme/app_theme.dart';
import '../widgets/common.dart';

class CoursesScreen extends StatefulWidget {
  const CoursesScreen({super.key});

  @override
  State<CoursesScreen> createState() => _CoursesScreenState();
}

class _CoursesScreenState extends State<CoursesScreen> {
  bool _fullPlan = false;

  late Future<List<dynamic>> _coursesFuture;

  @override
  void initState() {
    super.initState();
    _loadCourses();
  }

  void _loadCourses() {
    _coursesFuture = _fullPlan
        ? ApiService.getCourses()
        : ApiService.getMyEnrollments();
  }

  void _changeView(bool fullPlan) {
    setState(() {
      _fullPlan = fullPlan;
      _loadCourses();
    });
  }

  void _retry() {
    setState(() {
      _loadCourses();
    });
  }

  int _toInt(dynamic value) {
    if (value is num) return value.toInt();
    return int.tryParse(value?.toString() ?? '') ?? 0;
  }

  String _courseCode(Map<String, dynamic> course) {
    return (course[_fullPlan ? 'code' : 'course_code'] ?? '')
        .toString();
  }

  String _courseName(Map<String, dynamic> course) {
    return (course[_fullPlan ? 'name' : 'course_name'] ?? '')
        .toString();
  }

  int _creditHours(Map<String, dynamic> course) {
    return _toInt(course['credit_hour']);
  }

  @override
  Widget build(BuildContext context) {
    return ScreenPage(
      children: [
        const ScreenHeader(
          title: 'My courses',
          subtitle: 'Courses connected to your university database',
        ),
        const SizedBox(height: 16),

        Container(
          padding: const EdgeInsets.all(4),
          decoration: BoxDecoration(
            color: const Color(0xFFE9E9F4),
            borderRadius: BorderRadius.circular(14),
          ),
          child: Row(
            children: [
              Expanded(
                child: _SegmentButton(
                  label: 'This semester',
                  selected: !_fullPlan,
                  onTap: () => _changeView(false),
                ),
              ),
              const SizedBox(width: 4),
              Expanded(
                child: _SegmentButton(
                  label: 'Full study plan',
                  selected: _fullPlan,
                  onTap: () => _changeView(true),
                ),
              ),
            ],
          ),
        ),

        const SizedBox(height: 16),

        FutureBuilder<List<dynamic>>(
          future: _coursesFuture,
          builder: (context, snapshot) {
            if (snapshot.connectionState == ConnectionState.waiting) {
              return const Center(
                child: Padding(
                  padding: EdgeInsets.all(32),
                  child: CircularProgressIndicator(),
                ),
              );
            }

            if (snapshot.hasError) {
              return AppCard(
                child: Column(
                  children: [
                    const Icon(
                      Icons.wifi_off,
                      size: 36,
                      color: AppColors.muted,
                    ),
                    const SizedBox(height: 12),
                    Text(
                      _fullPlan
                          ? 'Could not load the study plan.'
                          : 'Could not load your enrolled courses.',
                      textAlign: TextAlign.center,
                    ),
                    const SizedBox(height: 12),
                    FilledButton(
                      onPressed: _retry,
                      child: const Text('Try again'),
                    ),
                  ],
                ),
              );
            }

            final courses = snapshot.data ?? [];

            if (courses.isEmpty) {
              return AppCard(
                child: Text(
                  _fullPlan
                      ? 'No courses found in the study plan.'
                      : 'You are not enrolled in any courses yet.',
                  textAlign: TextAlign.center,
                ),
              );
            }

            final totalCredits = courses.fold<int>(
              0,
              (sum, item) {
                final course = Map<String, dynamic>.from(item as Map);
                return sum + _creditHours(course);
              },
            );

            return Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  '${courses.length} courses · $totalCredits credit hours',
                  style: const TextStyle(
                    fontSize: 13,
                    color: AppColors.muted,
                  ),
                ),
                const SizedBox(height: 12),

                for (final item in courses) ...[
                  Builder(
                    builder: (context) {
                      final course =
                          Map<String, dynamic>.from(item as Map);

                      final code = _courseCode(course);
                      final name = _courseName(course);
                      final credits = _creditHours(course);

                      final semesterName =
                          course['semester_name']?.toString();

                      final status =
                          course['status']?.toString();

                      return AppCard(
                        child: Row(
                          children: [
                            Expanded(
                              child: Column(
                                crossAxisAlignment:
                                    CrossAxisAlignment.start,
                                children: [
                                  Text(
                                    code,
                                    style: const TextStyle(
                                      fontSize: 12,
                                      fontWeight: FontWeight.w700,
                                      letterSpacing: 0.5,
                                      color: Color.fromARGB(
                                        255,
                                        51,
                                        48,
                                        112,
                                      ),
                                    ),
                                  ),
                                  const SizedBox(height: 3),
                                  Text(
                                    name,
                                    style: const TextStyle(
                                      fontSize: 15,
                                      fontWeight: FontWeight.w600,
                                    ),
                                  ),
                                  const SizedBox(height: 3),
                                  Text(
                                    '$credits credit hours',
                                    style: const TextStyle(
                                      fontSize: 12,
                                      color: AppColors.muted,
                                    ),
                                  ),

                                  if (!_fullPlan &&
                                      semesterName != null) ...[
                                    const SizedBox(height: 3),
                                    Text(
                                      semesterName,
                                      style: const TextStyle(
                                        fontSize: 12,
                                        color: AppColors.muted,
                                      ),
                                    ),
                                  ],

                                  if (!_fullPlan &&
                                      status != null) ...[
                                    const SizedBox(height: 3),
                                    Text(
                                      'Status: $status',
                                      style: const TextStyle(
                                        fontSize: 12,
                                        color: AppColors.muted,
                                      ),
                                    ),
                                  ],
                                ],
                              ),
                            ),
                            const Icon(
                              Icons.menu_book_outlined,
                              color: AppColors.muted,
                            ),
                          ],
                        ),
                      );
                    },
                  ),
                  const SizedBox(height: 8),
                ],
              ],
            );
          },
        ),
      ],
    );
  }
}

class _SegmentButton extends StatelessWidget {
  const _SegmentButton({
    required this.label,
    required this.selected,
    required this.onTap,
  });

  final String label;
  final bool selected;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) {
    return Semantics(
      button: true,
      selected: selected,
      child: Material(
        color: selected ? Colors.white : Colors.transparent,
        borderRadius: BorderRadius.circular(10),
        child: InkWell(
          borderRadius: BorderRadius.circular(10),
          onTap: onTap,
          child: SizedBox(
            height: 44,
            child: Center(
              child: Text(
                label,
                style: TextStyle(
                  fontSize: 14,
                  fontWeight:
                      selected ? FontWeight.w700 : FontWeight.w600,
                  color: selected
                      ? AppColors.ink
                      : const Color(0xFF4A4A6A),
                ),
              ),
            ),
          ),
        ),
      ),
    );
  }
}
