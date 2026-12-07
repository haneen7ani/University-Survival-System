
import 'package:flutter/material.dart';

import '../services/api_service.dart';
import '../theme/app_theme.dart';
import '../widgets/common.dart';

class _GuideData {
  const _GuideData({
    required this.universityName,
    required this.categories,
    required this.faqs,
  });

  final String universityName;
  final List<Map<String, dynamic>> categories;
  final List<Map<String, dynamic>> faqs;
}

class GuideScreen extends StatefulWidget {
  const GuideScreen({super.key});

  @override
  State<GuideScreen> createState() => _GuideScreenState();
}

class _GuideScreenState extends State<GuideScreen> {
  late Future<_GuideData> _guideFuture;

  final TextEditingController _searchController =
      TextEditingController();

  int? _selectedCategoryId;
  int? _openFaqId;

  String _searchQuery = '';

  @override
  void initState() {
    super.initState();
    _guideFuture = _loadGuideData();
  }

  @override
  void dispose() {
    _searchController.dispose();
    super.dispose();
  }

  int _toInt(dynamic value) {
    if (value is num) return value.toInt();

    return int.tryParse(value?.toString() ?? '') ?? 0;
  }

  Map<String, dynamic> _toMap(dynamic value) {
    return Map<String, dynamic>.from(value as Map);
  }

  // Load university, categories and FAQs
  Future<_GuideData> _loadGuideData() async {
    final token = ApiService.accessToken;

    if (token == null) {
      throw Exception('Please login first');
    }

    // 1. Get current student
    final student = await ApiService.getMyStudent(token);

    final programId = _toInt(student['program_id']);

    if (programId == 0) {
      throw Exception('Student program not found');
    }

    // 2. Get student's program
    final program = await ApiService.getProgram(programId);

    final collegeId = _toInt(program['college_id']);

    if (collegeId == 0) {
      throw Exception('College not found');
    }

    // 3. Get college
    final college = await ApiService.getCollege(collegeId);

    final universityId = _toInt(college['university_id']);

    if (universityId == 0) {
      throw Exception('University not found');
    }

    // 4. Get university and its guide content
    final results = await Future.wait([
      ApiService.getUniversity(universityId),
      ApiService.getFaqCategoriesForUniversity(universityId),
      ApiService.getFaqs(),
    ]);

    final university = results[0] as Map<String, dynamic>;

    final categories = (results[1] as List<dynamic>)
        .map(_toMap)
        .toList();

    final allFaqs = (results[2] as List<dynamic>)
        .map(_toMap)
        .toList();

    // Keep only FAQs belonging to this university's categories
    final categoryIds = categories
        .map((category) => _toInt(category['faq_category_id']))
        .toSet();

    final faqs = allFaqs.where((faq) {
      return categoryIds.contains(
        _toInt(faq['faq_category_id']),
      );
    }).toList();

    return _GuideData(
      universityName:
          university['name']?.toString() ?? 'University guide',
      categories: categories,
      faqs: faqs,
    );
  }

  void _retry() {
    setState(() {
      _guideFuture = _loadGuideData();
    });
  }

  // Match an icon to the category name
  IconData _categoryIcon(String name) {
    final label = name.toLowerCase();

    if (label.contains('registration')) {
      return Icons.assignment_outlined;
    }

    if (label.contains('fee') ||
        label.contains('payment')) {
      return Icons.credit_card_outlined;
    }

    if (label.contains('student') ||
        label.contains('affair')) {
      return Icons.groups_outlined;
    }

    if (label.contains('library')) {
      return Icons.account_balance_outlined;
    }

    if (label.contains('exam') ||
        label.contains('result')) {
      return Icons.fact_check_outlined;
    }

    if (label.contains('map') ||
        label.contains('campus') ||
        label.contains('location')) {
      return Icons.place_outlined;
    }

    return Icons.category_outlined;
  }

  String _categoryName(_GuideData data, int categoryId) {
    for (final category in data.categories) {
      if (_toInt(category['faq_category_id']) == categoryId) {
        return category['name']?.toString() ?? '';
      }
    }

    return '';
  }

  // Filter FAQs by selected category and search query
  List<Map<String, dynamic>> _filterFaqs(_GuideData data) {
    final query = _searchQuery.trim().toLowerCase();

    return data.faqs.where((faq) {
      final categoryId = _toInt(faq['faq_category_id']);

      if (_selectedCategoryId != null &&
          categoryId != _selectedCategoryId) {
        return false;
      }

      if (query.isEmpty) return true;

      final question =
          faq['question']?.toString().toLowerCase() ?? '';

      final answer =
          faq['answer']?.toString().toLowerCase() ?? '';

      final category =
          _categoryName(data, categoryId).toLowerCase();

      return question.contains(query) ||
          answer.contains(query) ||
          category.contains(query);
    }).toList();
  }

  @override
  Widget build(BuildContext context) {
    return FutureBuilder<_GuideData>(
      future: _guideFuture,
      builder: (context, snapshot) {
        if (snapshot.connectionState == ConnectionState.waiting) {
          return const ScreenPage(
            children: [
              SizedBox(
                height: 300,
                child: Center(
                  child: CircularProgressIndicator(),
                ),
              ),
            ],
          );
        }

        if (snapshot.hasError) {
          return ScreenPage(
            children: [
              const SizedBox(height: 80),
              const Icon(
                Icons.wifi_off,
                size: 42,
                color: AppColors.muted,
              ),
              const SizedBox(height: 12),
              const Text(
                'Could not load the university guide.',
                textAlign: TextAlign.center,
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
        final filteredFaqs = _filterFaqs(data);

        return ScreenPage(
          children: [
            ScreenHeader(
              title: 'University guide',
              subtitle: data.universityName,
            ),

            const SizedBox(height: 14),

            // Search
            TextField(
              controller: _searchController,
              onChanged: (value) {
                setState(() {
                  _searchQuery = value;
                });
              },
              decoration: InputDecoration(
                hintText: 'Search services and questions',
                prefixIcon: const Icon(
                  Icons.search,
                  color: Color.fromARGB(255, 51, 48, 112),
                ),
                suffixIcon: _searchQuery.isEmpty
                    ? null
                    : IconButton(
                        icon: const Icon(Icons.clear),
                        onPressed: () {
                          _searchController.clear();
                          setState(() {
                            _searchQuery = '';
                          });
                        },
                      ),
                filled: true,
                fillColor: Colors.white,
                contentPadding:
                    const EdgeInsets.symmetric(vertical: 16),
                enabledBorder: OutlineInputBorder(
                  borderRadius: BorderRadius.circular(16),
                  borderSide:
                      const BorderSide(color: AppColors.border),
                ),
                focusedBorder: OutlineInputBorder(
                  borderRadius: BorderRadius.circular(16),
                  borderSide: const BorderSide(
                    color: Color.fromARGB(255, 51, 48, 112),
                    width: 1.5,
                  ),
                ),
              ),
            ),

            const SizedBox(height: 20),

            // Categories
            const SectionTitle('Categories'),
            const SizedBox(height: 12),

            if (data.categories.isEmpty)
              const AppCard(
                child: Text(
                  'No guide categories available yet.',
                  style: TextStyle(
                    fontSize: 14,
                    color: AppColors.muted,
                  ),
                ),
              )
            else
              GridView.count(
                crossAxisCount: 2,
                shrinkWrap: true,
                physics: const NeverScrollableScrollPhysics(),
                mainAxisSpacing: 12,
                crossAxisSpacing: 12,
                childAspectRatio: 2.05,
                children: [
                  for (final category in data.categories)
                    Builder(
                      builder: (context) {
                        final categoryId =
                            _toInt(category['faq_category_id']);

                        final name =
                            category['name']?.toString() ?? '';

                        final selected =
                            _selectedCategoryId == categoryId;

                        return AppCard(
                          radius: 20,
                          padding: const EdgeInsets.symmetric(
                            horizontal: 12,
                          ),
                          onTap: () {
                            setState(() {
                              _selectedCategoryId = selected
                                  ? null
                                  : categoryId;

                              _openFaqId = null;
                            });
                          },
                          child: Row(
                            children: [
                              Container(
                                width: 40,
                                height: 40,
                                decoration: BoxDecoration(
                                  color: AppColors.primarySoft,
                                  borderRadius:
                                      BorderRadius.circular(12),
                                ),
                                child: Icon(
                                  _categoryIcon(name),
                                  color: selected
                                      ? AppColors.primaryDark
                                      : const Color.fromARGB(
                                          255,
                                          51,
                                          48,
                                          112,
                                        ),
                                  size: 22,
                                ),
                              ),
                              const SizedBox(width: 10),
                              Expanded(
                                child: Text(
                                  name,
                                  maxLines: 2,
                                  overflow: TextOverflow.ellipsis,
                                  style: TextStyle(
                                    fontSize: 13,
                                    fontWeight: FontWeight.w600,
                                    color: selected
                                        ? AppColors.primaryDark
                                        : AppColors.ink,
                                  ),
                                ),
                              ),
                            ],
                          ),
                        );
                      },
                    ),
                ],
              ),

            const SizedBox(height: 20),

            // FAQ heading and category filter
            Row(
              children: [
                const Expanded(
                  child: SectionTitle('Common questions'),
                ),
                if (_selectedCategoryId != null)
                  TextButton(
                    onPressed: () {
                      setState(() {
                        _selectedCategoryId = null;
                        _openFaqId = null;
                      });
                    },
                    child: const Text('Show all'),
                  ),
              ],
            ),

            if (_selectedCategoryId != null)
              Padding(
                padding: const EdgeInsets.only(bottom: 8),
                child: Text(
                  'Category: ${_categoryName(data, _selectedCategoryId!)}',
                  style: const TextStyle(
                    fontSize: 13,
                    color: AppColors.muted,
                  ),
                ),
              ),

            const SizedBox(height: 8),

            if (filteredFaqs.isEmpty)
              AppCard(
                child: Text(
                  _searchQuery.isNotEmpty
                      ? 'No questions match your search.'
                      : 'No questions available in this category yet.',
                  style: const TextStyle(
                    fontSize: 14,
                    color: AppColors.muted,
                  ),
                ),
              )
            else
              for (final faq in filteredFaqs) ...[
                _FaqTile(
                  question: faq['question']?.toString() ?? '',
                  answer: faq['answer']?.toString() ?? '',
                  open: _openFaqId == _toInt(faq['faq_id']),
                  onTap: () {
                    final faqId = _toInt(faq['faq_id']);

                    setState(() {
                      _openFaqId =
                          _openFaqId == faqId ? null : faqId;
                    });
                  },
                ),
                const SizedBox(height: 8),
              ],
          ],
        );
      },
    );
  }
}

class _FaqTile extends StatelessWidget {
  const _FaqTile({
    required this.question,
    required this.answer,
    required this.open,
    required this.onTap,
  });

  final String question;
  final String answer;
  final bool open;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) {
    return AppCard(
      onTap: onTap,
      padding: const EdgeInsets.symmetric(
        horizontal: 16,
        vertical: 14,
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              Expanded(
                child: Text(
                  question,
                  style: const TextStyle(
                    fontSize: 15,
                    fontWeight: FontWeight.w600,
                  ),
                ),
              ),
              Icon(
                open
                    ? Icons.keyboard_arrow_up
                    : Icons.keyboard_arrow_down,
                color: AppColors.muted,
              ),
            ],
          ),
          if (open) ...[
            const SizedBox(height: 8),
            Text(
              answer.isEmpty
                  ? 'No answer has been published yet.'
                  : answer,
              style: const TextStyle(
                fontSize: 13,
                height: 1.5,
                color: AppColors.muted,
              ),
            ),
          ],
        ],
      ),
    );
  }
}
