
import 'package:flutter/material.dart';

import '../services/api_service.dart';
import '../theme/app_theme.dart';
import '../widgets/common.dart';

class _Entry {
  const _Entry({
    required this.name,
    required this.credits,
    required this.score,
    required this.letterGrade,
    required this.gradePoints,
    required this.semesterId,
    required this.semesterName,
  });

  final String name;
  final int credits;
  final double? score;
  final String? letterGrade;
  final double? gradePoints;
  final int semesterId;
  final String semesterName;
}

class GpaScreen extends StatefulWidget {
  const GpaScreen({super.key});

  @override
  State<GpaScreen> createState() => _GpaScreenState();
}

class _GpaScreenState extends State<GpaScreen> {
  List<_Entry> _allEntries = [];
  double _cumulativeGpa = 0;
  int? _selectedSemesterId;
  bool _loading = true;
  String? _error;

  double? _toDouble(dynamic value) {
    if (value == null) return null;
    return double.tryParse(value.toString());
  }

  int _toInt(dynamic value) {
    if (value == null) return 0;
    return int.tryParse(value.toString()) ??
        double.tryParse(value.toString())?.toInt() ??
        0;
  }

  List<_Entry> get _entries => _allEntries
      .where((entry) => entry.semesterId == _selectedSemesterId)
      .toList();

  Map<int, String> get _semesters {
    final result = <int, String>{};

    for (final entry in _allEntries) {
      result[entry.semesterId] = entry.semesterName;
    }

    return result;
  }

  @override
  void initState() {
    super.initState();
    _loadData();
  }

  Future<void> _loadData() async {
    if (!mounted) return;

    setState(() {
      _loading = true;
      _error = null;
    });

    try {
      final token = ApiService.accessToken;

      if (token == null) {
        throw Exception('Please login again.');
      }

      final results = await Future.wait([
        ApiService.getMyEnrollments(),
        ApiService.getMyStudent(token),
      ]);

      final enrollments = results[0] as List<dynamic>;
      final student = results[1] as Map<String, dynamic>;

      final entries = enrollments.map((item) {
        final enrollment = item as Map<String, dynamic>;
        final rawGrade = enrollment['grade'];

        final grade =
            rawGrade is Map<String, dynamic> ? rawGrade : <String, dynamic>{};

        final semesterId = _toInt(enrollment['semester_id']);

        return _Entry(
          name: enrollment['course_name']?.toString() ?? 'Unknown course',
          credits: _toInt(enrollment['credit_hour']),
          score: _toDouble(grade['score']),
          letterGrade: grade['letter_grade']?.toString(),
          gradePoints: _toDouble(grade['grade_points']),
          semesterId: semesterId,
          semesterName: 'Semester $semesterId',
        );
      }).toList();

      if (!mounted) return;

      final availableSemesters = entries.map((e) => e.semesterId).toSet();

      setState(() {
        _allEntries = entries;
        _cumulativeGpa = _toDouble(student['gpa']) ?? 0;

        // Select the latest semester automatically.
        if (!availableSemesters.contains(_selectedSemesterId)) {
          _selectedSemesterId = availableSemesters.isNotEmpty
              ? availableSemesters.reduce((a, b) => a > b ? a : b)
              : null;
        }

        _loading = false;
      });
    } catch (e) {
      if (!mounted) return;

      setState(() {
        _error = e.toString();
        _loading = false;
      });
    }
  }

  int get _credits => _entries.fold<int>(
        0,
        (sum, entry) => sum + entry.credits,
      );

  double get _semesterGpa {
    final gradedEntries = _entries.where(
      (entry) => entry.gradePoints != null,
    );

    final totalCredits = gradedEntries.fold<int>(
      0,
      (sum, entry) => sum + entry.credits,
    );

    if (totalCredits == 0) return 0;

    final totalPoints = gradedEntries.fold<double>(
      0,
      (sum, entry) => sum + entry.gradePoints! * entry.credits,
    );

    return totalPoints / totalCredits;
  }

  @override
  Widget build(BuildContext context) {
    return ScreenPage(
      children: [
        const ScreenHeader(
          title: 'GPA calculator',
          subtitle: 'Your official academic grades',
        ),
        const SizedBox(height: 14),
        if (_loading)
          const Center(
            child: Padding(
              padding: EdgeInsets.all(40),
              child: CircularProgressIndicator(),
            ),
          )
        else if (_error != null)
          AppCard(
            child: Column(
              children: [
                const Icon(
                  Icons.error_outline,
                  color: Colors.red,
                  size: 36,
                ),
                const SizedBox(height: 8),
                const Text('Could not load GPA data'),
                const SizedBox(height: 8),
                Text(
                  _error!,
                  textAlign: TextAlign.center,
                  style: const TextStyle(fontSize: 12),
                ),
                const SizedBox(height: 12),
                FilledButton(
                  onPressed: _loadData,
                  child: const Text('Try again'),
                ),
              ],
            ),
          )
        else ...[
          if (_semesters.isNotEmpty) ...[
            const SectionTitle('Select semester'),
            const SizedBox(height: 8),
            DropdownButtonFormField<int>(
              initialValue: _selectedSemesterId,
              isExpanded: true,
              decoration: InputDecoration(
                filled: true,
                fillColor: Colors.white,
                border: OutlineInputBorder(
                  borderRadius: BorderRadius.circular(12),
                ),
                contentPadding: const EdgeInsets.symmetric(
                  horizontal: 14,
                  vertical: 12,
                ),
              ),
              items: _semesters.entries.map((semester) {
                return DropdownMenuItem<int>(
                  value: semester.key,
                  child: Text(semester.value),
                );
              }).toList(),
              onChanged: (value) {
                setState(() {
                  _selectedSemesterId = value;
                });
              },
            ),
            const SizedBox(height: 14),
          ],
          Container(
            padding: const EdgeInsets.all(20),
            decoration: BoxDecoration(
              color: const Color.fromARGB(255, 54, 51, 112),
              borderRadius: BorderRadius.circular(20),
            ),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Row(
                  crossAxisAlignment: CrossAxisAlignment.end,
                  children: [
                    Expanded(
                      child: _GpaFigure(
                        label: 'Semester GPA',
                        value: _semesterGpa.toStringAsFixed(2),
                        size: 42,
                      ),
                    ),
                    Expanded(
                      child: _GpaFigure(
                        label: 'Cumulative GPA',
                        value: _cumulativeGpa.toStringAsFixed(2),
                        size: 30,
                      ),
                    ),
                  ],
                ),
                const SizedBox(height: 14),
                const Text(
                  'Semester GPA is based on the selected semester.',
                  style: TextStyle(
                    fontSize: 12,
                    color: AppColors.onPrimarySoft,
                  ),
                ),
              ],
            ),
          ),
          const SizedBox(height: 14),
          Row(
            children: [
              const Expanded(child: SectionTitle('My Grades')),
              Text(
                '$_credits credit hours',
                style: const TextStyle(
                  fontSize: 13,
                  color: AppColors.muted,
                ),
              ),
            ],
          ),
          const SizedBox(height: 12),
          if (_entries.isEmpty)
            const AppCard(
              child: Center(
                child: Text('No enrolled courses found in this semester.'),
              ),
            )
          else
            for (final entry in _entries) ...[
              AppCard(
                padding: const EdgeInsets.all(16),
                child: Row(
                  children: [
                    Expanded(
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text(
                            entry.name,
                            style: const TextStyle(
                              fontSize: 15,
                              fontWeight: FontWeight.w600,
                            ),
                          ),
                          const SizedBox(height: 4),
                          Text(
                            '${entry.credits} credit hours',
                            style: const TextStyle(
                              fontSize: 12,
                              color: AppColors.muted,
                            ),
                          ),
                          if (entry.score != null)
                            Text(
                              'Score: ${entry.score!.toStringAsFixed(2)} / 100',
                              style: const TextStyle(
                                fontSize: 12,
                                color: AppColors.muted,
                              ),
                            ),
                        ],
                      ),
                    ),
                    Column(
                      crossAxisAlignment: CrossAxisAlignment.end,
                      children: [
                        Text(
                          entry.letterGrade ?? 'Pending',
                          style: TextStyle(
                            fontSize: 17,
                            fontWeight: FontWeight.bold,
                            color: entry.letterGrade == null
                                ? AppColors.muted
                                : const Color.fromARGB(255, 54, 51, 112),
                          ),
                        ),
                        if (entry.gradePoints != null)
                          Text(
                            '${entry.gradePoints!.toStringAsFixed(2)} points',
                            style: const TextStyle(
                              fontSize: 11,
                              color: AppColors.muted,
                            ),
                          ),
                      ],
                    ),
                  ],
                ),
              ),
              const SizedBox(height: 8),
            ],
          const SizedBox(height: 8),
          OutlinedButton.icon(
            onPressed: _loadData,
            icon: const Icon(Icons.refresh),
            label: const Text('Refresh grades'),
            style: OutlinedButton.styleFrom(
              minimumSize: const Size.fromHeight(48),
            ),
          ),
        ],
      ],
    );
  }
}

class _GpaFigure extends StatelessWidget {
  const _GpaFigure({
    required this.label,
    required this.value,
    required this.size,
  });

  final String label;
  final String value;
  final double size;

  @override
  Widget build(BuildContext context) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          label,
          style: const TextStyle(
            fontSize: 13,
            fontWeight: FontWeight.w600,
            color: AppColors.onPrimarySoft,
          ),
        ),
        const SizedBox(height: 2),
        Text(
          value,
          style: AppTheme.heading(size, color: Colors.white),
        ),
      ],
    );
  }
}
