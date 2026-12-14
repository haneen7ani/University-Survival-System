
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
  bool _secondSemester = false;
  late Future<List<dynamic>> _coursesFuture;

  final Set<int> _registeringCourses = {};

  @override
  void initState() {
    super.initState();
    _loadCourses();
  }

  int _toInt(dynamic value) {
    if (value is num) return value.toInt();
    return int.tryParse(value?.toString() ?? '') ?? 0;
  }

  Future<List<dynamic>> _fetchCurriculum() async {
    var student = ApiService.currentStudent;

    if (student == null) {
      final token = ApiService.accessToken;

      if (token == null) {
        throw Exception('Please login first');
      }

      student = await ApiService.getMyStudent(token);
    }

    final level = _toInt(student['level']);

    if (level < 1 || level > 4) {
      throw Exception('Invalid student level');
    }

    final semesterId =
        (level - 1) * 2 + (_secondSemester ? 2 : 1);

    return ApiService.getMyCurriculum(semesterId);
  }

  void _loadCourses() {
    _coursesFuture = _fetchCurriculum();
  }

  void _changeSemester(bool secondSemester) {
    setState(() {
      _secondSemester = secondSemester;
      _loadCourses();
    });
  }

  void _retry() {
    setState(() {
      _loadCourses();
    });
  }

  Future<void> _registerCourse(
    Map<String, dynamic> course,
  ) async {
    final offeringId = _toInt(course['course_offering_id']);

    if (offeringId == 0) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(
          content: Text(
            'Course offering ID is missing. Please check the curriculum API.',
          ),
        ),
      );
      return;
    }

    setState(() {
      _registeringCourses.add(offeringId);
    });

    try {
      await ApiService.registerCourse(
        courseOfferingId: offeringId,
      );

      if (!mounted) return;

      setState(() {
        _loadCourses();
      });

      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(
          content: Text('Course registered successfully!'),
          backgroundColor: Colors.green,
        ),
      );
    } catch (e) {
      if (!mounted) return;

      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          content: Text(
            'Registration failed: ${e.toString()}',
          ),
          backgroundColor: Colors.red,
        ),
      );
    } finally {
      if (mounted) {
        setState(() {
          _registeringCourses.remove(offeringId);
        });
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    return ScreenPage(
      children: [
        const ScreenHeader(
          title: 'My courses',
          subtitle: 'Your courses based on your study level',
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
                  label: 'Semester one',
                  selected: !_secondSemester,
                  onTap: () => _changeSemester(false),
                ),
              ),
              const SizedBox(width: 4),
              Expanded(
                child: _SegmentButton(
                  label: 'Semester two',
                  selected: _secondSemester,
                  onTap: () => _changeSemester(true),
                ),
              ),
            ],
          ),
        ),

        const SizedBox(height: 16),

        FutureBuilder<List<dynamic>>(
          future: _coursesFuture,
          builder: (context, snapshot) {
            if (snapshot.connectionState ==
                ConnectionState.waiting) {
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
                    const Text(
                      'Could not load your semester courses.',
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
              return const AppCard(
                child: Text(
                  'No courses found for this semester.',
                  textAlign: TextAlign.center,
                ),
              );
            }

            final totalCredits = courses.fold<int>(
              0,
              (sum, item) {
                final course =
                    Map<String, dynamic>.from(item as Map);

                return sum + _toInt(course['credit_hour']);
              },
            );

            return Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  '${courses.length} courses · '
                  '$totalCredits credit hours',
                  style: const TextStyle(
                    fontSize: 13,
                    color: AppColors.muted,
                  ),
                ),
                const SizedBox(height: 12),

                for (final item in courses) ...[
                  _buildCourseCard(
                    Map<String, dynamic>.from(item as Map),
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

  Widget _buildCourseCard(Map<String, dynamic> course) {
    final code = course['code']?.toString() ?? '';
    final name = course['name']?.toString() ?? '';
    final credits = _toInt(course['credit_hour']);

    final isEnrolled = course['is_enrolled'] == true;
    final status = course['enrollment_status']?.toString();

    final isCompleted = status == 'completed';

    final offeringId = _toInt(course['course_offering_id']);
    final isRegistering = _registeringCourses.contains(offeringId);

    final statusText = !isEnrolled
        ? 'Not enrolled'
        : isCompleted
            ? 'Completed'
            : 'Enrolled';

    final statusColor = !isEnrolled
        ? AppColors.muted
        : isCompleted
            ? Colors.green.shade700
            : const Color(0xFF333070);

    final statusBackground = !isEnrolled
        ? const Color(0xFFF0F0F3)
        : isCompleted
            ? const Color(0xFFE5F4E9)
            : const Color(0xFFE9E9F4);

    return AppCard(
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.center,
        children: [
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  code,
                  style: const TextStyle(
                    fontSize: 12,
                    fontWeight: FontWeight.w700,
                    letterSpacing: 0.5,
                    color: Color.fromARGB(255, 51, 48, 112),
                  ),
                ),
                const SizedBox(height: 4),
                Text(
                  name,
                  style: const TextStyle(
                    fontSize: 15,
                    fontWeight: FontWeight.w600,
                  ),
                ),
                const SizedBox(height: 5),
                Text(
                  '$credits credit hours',
                  style: const TextStyle(
                    fontSize: 12,
                    color: AppColors.muted,
                  ),
                ),
                const SizedBox(height: 9),

                Container(
                  padding: const EdgeInsets.symmetric(
                    horizontal: 10,
                    vertical: 5,
                  ),
                  decoration: BoxDecoration(
                    color: statusBackground,
                    borderRadius: BorderRadius.circular(20),
                  ),
                  child: Text(
                    statusText,
                    style: TextStyle(
                      fontSize: 11,
                      fontWeight: FontWeight.w600,
                      color: statusColor,
                    ),
                  ),
                ),

                if (!isEnrolled) ...[
                  const SizedBox(height: 10),
                  SizedBox(
                    height: 36,
                    child: FilledButton(
                      onPressed: offeringId == 0 || isRegistering
                          ? null
                          : () => _registerCourse(course),
                      style: FilledButton.styleFrom(
                        backgroundColor: const Color(0xFF333070),
                        foregroundColor: Colors.white,
                        padding: const EdgeInsets.symmetric(
                          horizontal: 18,
                        ),
                      ),
                      child: isRegistering
                          ? const SizedBox(
                              width: 17,
                              height: 17,
                              child: CircularProgressIndicator(
                                strokeWidth: 2,
                                color: Colors.white,
                              ),
                            )
                          : const Text(
                              'Register',
                              style: TextStyle(fontSize: 12),
                            ),
                    ),
                  ),
                ],
              ],
            ),
          ),
          const SizedBox(width: 8),
          Icon(
            isCompleted
                ? Icons.check_circle_outline
                : isEnrolled
                    ? Icons.menu_book
                    : Icons.menu_book_outlined,
            color: isCompleted
                ? Colors.green.shade700
                : AppColors.muted,
          ),
        ],
      ),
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
