
import 'package:flutter/material.dart';

import '../data/sample_data.dart';
import '../data/profile_store.dart';
import '../services/api_service.dart';
import '../theme/app_theme.dart';
import '../widgets/avatar_editor.dart';
import '../widgets/common.dart';
import '../widgets/profile_fields.dart';
import 'app_shell.dart';

class SetupScreen extends StatefulWidget {
  const SetupScreen({super.key});

  @override
  State<SetupScreen> createState() => _SetupScreenState();
}

class _SetupScreenState extends State<SetupScreen> {
  final _emailController = TextEditingController();
  final _passwordController = TextEditingController();

  Map<String, dynamic>? _selectedUniversity;
  Map<String, dynamic>? _selectedCollege;
  Map<String, dynamic>? _selectedProgram;

  String _level = levels.first;

  List<Map<String, dynamic>> _universities = [];
  List<Map<String, dynamic>> _colleges = [];
  List<Map<String, dynamic>> _programs = [];

  bool _isLoading = false;
  bool _isLoadingUniversities = false;
  bool _isLoadingColleges = false;
  bool _isLoadingPrograms = false;
  bool _obscurePassword = true;

  String? _errorMessage;

  int get _levelNumber => levels.indexOf(_level) + 1;

  String _recordName(Map<String, dynamic>? record) {
    if (record == null) return 'Not selected';

    return (record['name'] ?? '').toString();
  }

  int? _recordId(
    Map<String, dynamic>? record,
    String key,
  ) {
    if (record == null) return null;

    return int.tryParse(record[key].toString());
  }

  List<Map<String, dynamic>> _parseRecords(
    List<dynamic> records,
  ) {
    return records
        .whereType<Map>()
        .map((record) => Map<String, dynamic>.from(record))
        .toList();
  }

  @override
  void initState() {
    super.initState();
    _loadUniversities();
  }

  Future<void> _loadUniversities() async {
    setState(() {
      _isLoadingUniversities = true;
      _errorMessage = null;
    });

    try {
      final result = await ApiService.getUniversities();

      final records = _parseRecords(result);

      // Remove duplicate universities with the same name.
      final uniqueUniversities = <String, Map<String, dynamic>>{};

      for (final university in records) {
        final name = (university['name'] ?? '').toString().trim();

        if (name.isNotEmpty) {
          uniqueUniversities.putIfAbsent(name, () => university);
        }
      }

      if (!mounted) return;

      setState(() {
        _universities = uniqueUniversities.values.toList();
      });
    } catch (e) {
      if (!mounted) return;

      setState(() {
        _errorMessage = 'Could not load universities: $e';
      });
    } finally {
      if (mounted) {
        setState(() => _isLoadingUniversities = false);
      }
    }
  }

  Future<void> _loadColleges(int universityId) async {
    setState(() {
      _isLoadingColleges = true;
      _colleges = [];
      _programs = [];
      _selectedCollege = null;
      _selectedProgram = null;
    });

    try {
      final result = await ApiService.getColleges(
        universityId: universityId,
      );

      final records = _parseRecords(result);

      if (!mounted) return;

      setState(() {
        _colleges = records;
      });
    } catch (e) {
      if (!mounted) return;

      setState(() {
        _errorMessage = 'Could not load colleges: $e';
      });
    } finally {
      if (mounted) {
        setState(() => _isLoadingColleges = false);
      }
    }
  }

  Future<void> _loadPrograms({
    required int collegeId,
    required int studyYear,
  }) async {
    setState(() {
      _isLoadingPrograms = true;
      _programs = [];
      _selectedProgram = null;
    });

    try {
      final result = await ApiService.getPrograms(
        collegeId: collegeId,
        studyYear: studyYear,
      );

      final records = _parseRecords(result);

      if (!mounted) return;

      setState(() {
        _programs = records;
      });
    } catch (e) {
      if (!mounted) return;

      setState(() {
        _errorMessage = 'Could not load programs: $e';
      });
    } finally {
      if (mounted) {
        setState(() => _isLoadingPrograms = false);
      }
    }
  }

  Future<void> _selectUniversity() async {
    if (_universities.isEmpty) return;

    final choice = await _pickRecord(
      title: 'University',
      options: _universities,
      current: _selectedUniversity,
      idKey: 'university_id',
    );

    if (choice == null || !mounted) return;

    final universityId = _recordId(choice, 'university_id');

    if (universityId == null) return;

    setState(() {
      _selectedUniversity = choice;
      _selectedCollege = null;
      _selectedProgram = null;
      _colleges = [];
      _programs = [];
      _errorMessage = null;
    });

    await _loadColleges(universityId);
  }

  Future<void> _selectCollege() async {
    if (_colleges.isEmpty) return;

    final choice = await _pickRecord(
      title: 'Faculty',
      options: _colleges,
      current: _selectedCollege,
      idKey: 'college_id',
    );

    if (choice == null || !mounted) return;

    final collegeId = _recordId(choice, 'college_id');

    if (collegeId == null) return;

    setState(() {
      _selectedCollege = choice;
      _selectedProgram = null;
      _programs = [];
      _errorMessage = null;
    });

    await _loadPrograms(
      collegeId: collegeId,
      studyYear: _levelNumber,
    );
  }

  Future<void> _selectLevel() async {
    final choice = await _pickString(
      title: 'Academic level',
      options: levels,
      current: _level,
    );

    if (choice == null || !mounted) return;

    setState(() {
      _level = choice;
      _selectedProgram = null;
      _programs = [];
      _errorMessage = null;
    });

    final collegeId = _recordId(
      _selectedCollege,
      'college_id',
    );

    if (collegeId != null) {
      await _loadPrograms(
        collegeId: collegeId,
        studyYear: _levelNumber,
      );
    }
  }

  Future<void> _selectProgram() async {
    if (_programs.isEmpty) return;

    final choice = await _pickRecord(
      title: 'Program',
      options: _programs,
      current: _selectedProgram,
      idKey: 'program_id',
    );

    if (choice == null || !mounted) return;

    setState(() {
      _selectedProgram = choice;
      _errorMessage = null;
    });
  }

  Future<Map<String, dynamic>?> _pickRecord({
    required String title,
    required List<Map<String, dynamic>> options,
    required Map<String, dynamic>? current,
    required String idKey,
  }) async {
    return showModalBottomSheet<Map<String, dynamic>>(
      context: context,
      showDragHandle: true,
      builder: (context) => SafeArea(
        child: ListView(
          shrinkWrap: true,
          children: [
            Padding(
              padding: const EdgeInsets.fromLTRB(24, 0, 24, 8),
              child: Text(title, style: AppTheme.heading(18)),
            ),
            for (final option in options)
              ListTile(
                title: Text(_recordName(option)),
                trailing: option[idKey] == current?[idKey]
                    ? const Icon(
                        Icons.check,
                        color: Color.fromARGB(255, 51, 48, 112),
                      )
                    : null,
                onTap: () => Navigator.pop(context, option),
              ),
          ],
        ),
      ),
    );
  }

  Future<String?> _pickString({
    required String title,
    required List<String> options,
    required String current,
  }) async {
    return showModalBottomSheet<String>(
      context: context,
      showDragHandle: true,
      builder: (context) => SafeArea(
        child: ListView(
          shrinkWrap: true,
          children: [
            Padding(
              padding: const EdgeInsets.fromLTRB(24, 0, 24, 8),
              child: Text(title, style: AppTheme.heading(18)),
            ),
            for (final option in options)
              ListTile(
                title: Text(option),
                trailing: option == current
                    ? const Icon(
                        Icons.check,
                        color: Color.fromARGB(255, 51, 48, 112),
                      )
                    : null,
                onTap: () => Navigator.pop(context, option),
              ),
          ],
        ),
      ),
    );
  }

  Future<void> _continue() async {
    final name = ProfileStore.instance.name.trim();
    final email = _emailController.text.trim();
    final password = _passwordController.text;

    final programId = _recordId(
      _selectedProgram,
      'program_id',
    );

    if (name.isEmpty) {
      setState(() => _errorMessage = 'Please enter your name.');
      return;
    }

    if (email.isEmpty || !email.contains('@')) {
      setState(() => _errorMessage = 'Please enter a valid email.');
      return;
    }

    if (password.length < 8) {
      setState(() {
        _errorMessage = 'Password must be at least 8 characters.';
      });
      return;
    }

    if (_selectedUniversity == null) {
      setState(() => _errorMessage = 'Please select a university.');
      return;
    }

    if (_selectedCollege == null) {
      setState(() => _errorMessage = 'Please select a faculty.');
      return;
    }

    if (_selectedProgram == null || programId == null) {
      setState(() => _errorMessage = 'Please select a valid program.');
      return;
    }

    setState(() {
      _isLoading = true;
      _errorMessage = null;
    });

    try {
      await ApiService.register(
        name: name,
        email: email,
        password: password,
        level: _levelNumber,
        programId: programId,
      );

      final loginResult = await ApiService.login(
        email: email,
        password: password,
      );

      final token = loginResult['access_token'] as String;
      final student = await ApiService.getMyStudent(token);

      ApiService.accessToken = token;
      ApiService.currentStudent = student;

      if (!mounted) return;

      Navigator.pushReplacement(
        context,
        MaterialPageRoute<void>(
          builder: (_) => const AppShell(),
        ),
      );
    } catch (e) {
      if (!mounted) return;

      setState(() {
        _errorMessage = e.toString().replaceFirst('Exception: ', '');
      });
    } finally {
      if (mounted) {
        setState(() => _isLoading = false);
      }
    }
  }

  @override
  void dispose() {
    _emailController.dispose();
    _passwordController.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final universityName = _recordName(_selectedUniversity);
    final collegeName = _recordName(_selectedCollege);
    final programName = _recordName(_selectedProgram);

    return Scaffold(
      body: SafeArea(
        child: ListView(
          padding: const EdgeInsets.fromLTRB(24, 32, 24, 24),
          children: [
            Row(
              children: [
                Container(
                  width: 40,
                  height: 40,
                  decoration: BoxDecoration(
                    color: const Color.fromARGB(255, 51, 48, 112),
                    borderRadius: BorderRadius.circular(12),
                  ),
                  child: const Icon(
                    Icons.school,
                    color: Colors.white,
                    size: 22,
                  ),
                ),
                const SizedBox(width: 12),
                Expanded(
                  child: Text(
                    'University Survival System',
                    style: AppTheme.heading(15),
                  ),
                ),
              ],
            ),
            const SizedBox(height: 28),
            Text('Create your account', style: AppTheme.heading(30)),
            const SizedBox(height: 8),
            const Text(
              'Tell us where you study and create your student account.',
              style: TextStyle(
                fontSize: 15,
                height: 1.5,
                color: AppColors.muted,
              ),
            ),
            const SizedBox(height: 24),
            const Center(child: AvatarEditor(size: 96)),
            const SizedBox(height: 16),
            const NameField(),
            const SizedBox(height: 12),
            const GenderPicker(),
            const SizedBox(height: 20),
            TextField(
              controller: _emailController,
              keyboardType: TextInputType.emailAddress,
              decoration: const InputDecoration(
                labelText: 'Email address',
                prefixIcon: Icon(Icons.email_outlined),
                filled: true,
                fillColor: Colors.white,
              ),
            ),
            const SizedBox(height: 12),
            TextField(
              controller: _passwordController,
              obscureText: _obscurePassword,
              decoration: InputDecoration(
                labelText: 'Password',
                prefixIcon: const Icon(Icons.lock_outline),
                filled: true,
                fillColor: Colors.white,
                suffixIcon: IconButton(
                  icon: Icon(
                    _obscurePassword
                        ? Icons.visibility_outlined
                        : Icons.visibility_off_outlined,
                  ),
                  onPressed: () {
                    setState(() {
                      _obscurePassword = !_obscurePassword;
                    });
                  },
                ),
              ),
            ),
            const SizedBox(height: 24),

            _SelectRow(
              label: 'University',
              value: _isLoadingUniversities
                  ? 'Loading universities...'
                  : _universities.isEmpty
                      ? 'No universities available'
                      : universityName == 'Not selected'
                          ? 'Select university'
                          : universityName,
              isLoading: _isLoadingUniversities,
              enabled: !_isLoadingUniversities && _universities.isNotEmpty,
              onTap: _selectUniversity,
            ),
            const SizedBox(height: 12),

            _SelectRow(
              label: 'Faculty',
              value: _isLoadingColleges
                  ? 'Loading faculties...'
                  : _selectedUniversity == null
                      ? 'Select university first'
                      : _colleges.isEmpty
                          ? 'No faculties available yet'
                          : collegeName == 'Not selected'
                              ? 'Select faculty'
                              : collegeName,
              isLoading: _isLoadingColleges,
              enabled: !_isLoadingColleges && _colleges.isNotEmpty,
              onTap: _selectCollege,
            ),
            const SizedBox(height: 12),

            _SelectRow(
              label: 'Academic level',
              value: _level,
              onTap: _selectLevel,
            ),
            const SizedBox(height: 12),

            _SelectRow(
              label: 'Program',
              value: _isLoadingPrograms
                  ? 'Loading programs...'
                  : _selectedCollege == null
                      ? 'Select faculty first'
                      : _programs.isEmpty
                          ? 'No programs available for this level'
                          : programName == 'Not selected'
                              ? 'Select program'
                              : programName,
              isLoading: _isLoadingPrograms,
              enabled: !_isLoadingPrograms && _programs.isNotEmpty,
              onTap: _selectProgram,
            ),

            const SizedBox(height: 24),
            AppCard(
              color: AppColors.primarySoft,
              borderColor: AppColors.primarySoft,
              child: Row(
                children: [
                  Container(
                    width: 36,
                    height: 36,
                    decoration: const BoxDecoration(
                      color: Color.fromARGB(255, 51, 48, 112),
                      shape: BoxShape.circle,
                    ),
                    child: const Icon(
                      Icons.check,
                      color: Colors.white,
                      size: 20,
                    ),
                  ),
                  const SizedBox(width: 12),
                  Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          '${_selectedProgram == null ? 'No program selected' : programName} · $_level',
                          style: const TextStyle(
                            fontSize: 15,
                            fontWeight: FontWeight.w700,
                            color: Color.fromARGB(255, 51, 48, 112),
                          ),
                        ),
                        const Text(
                          'Your curriculum will be loaded from your program.',
                          style: TextStyle(
                            fontSize: 13,
                            color: Color.fromARGB(255, 51, 48, 112),
                          ),
                        ),
                      ],
                    ),
                  ),
                ],
              ),
            ),

            if (_errorMessage != null) ...[
              const SizedBox(height: 16),
              Text(
                _errorMessage!,
                style: const TextStyle(color: Colors.red),
              ),
            ],

            const SizedBox(height: 32),
            FilledButton(
              onPressed: _isLoading ? null : _continue,
              child: _isLoading
                  ? const SizedBox(
                      height: 22,
                      width: 22,
                      child: CircularProgressIndicator(strokeWidth: 2),
                    )
                  : const Text('Create Account'),
            ),
            const SizedBox(height: 12),
            const Text(
              'You can change this anytime in your profile.',
              textAlign: TextAlign.center,
              style: TextStyle(
                fontSize: 13,
                color: AppColors.muted,
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class _SelectRow extends StatelessWidget {
  const _SelectRow({
    required this.label,
    required this.value,
    required this.onTap,
    this.enabled = true,
    this.isLoading = false,
  });

  final String label;
  final String value;
  final VoidCallback onTap;
  final bool enabled;
  final bool isLoading;

  @override
  Widget build(BuildContext context) {
    return AppCard(
      onTap: enabled ? onTap : null,
      padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 12),
      child: Row(
        children: [
          Expanded(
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
                const SizedBox(height: 2),
                Text(
                  value,
                  style: TextStyle(
                    fontSize: 16,
                    fontWeight: FontWeight.w600,
                    color: enabled ? null : AppColors.muted,
                  ),
                ),
              ],
            ),
          ),
          if (isLoading)
            const SizedBox(
              width: 18,
              height: 18,
              child: CircularProgressIndicator(strokeWidth: 2),
            )
          else
            const Icon(
              Icons.keyboard_arrow_down,
              color: AppColors.muted,
            ),
        ],
      ),
    );
  }
}
