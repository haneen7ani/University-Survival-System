
import 'package:flutter/material.dart';

import '../data/profile_store.dart';
import '../services/api_service.dart';
import '../theme/app_theme.dart';
import '../widgets/avatar_editor.dart';
import '../widgets/common.dart';
import '../widgets/profile_fields.dart';
import 'login_screen.dart';

class ProfileScreen extends StatefulWidget {
  const ProfileScreen({super.key});

  @override
  State<ProfileScreen> createState() => _ProfileScreenState();
}

class _ProfileScreenState extends State<ProfileScreen> {
  final TextEditingController _nameController = TextEditingController();

  bool _isLoading = true;
  bool _isSaving = false;
  String? _loadError;

  @override
  void initState() {
    super.initState();
    _loadProfile();
  }

  @override
  void dispose() {
    _nameController.dispose();
    super.dispose();
  }

  // Load current student data from the backend
  Future<void> _loadProfile() async {
    final token = ApiService.accessToken;

    if (token == null) {
      if (!mounted) return;

      setState(() {
        _isLoading = false;
        _loadError = 'Please login again to view your profile.';
      });
      return;
    }

    try {
      final student = await ApiService.getMyStudent(token);
      final name = student['name']?.toString() ?? '';

      if (!mounted) return;

      _nameController.text = name;
      ProfileStore.instance.setName(name);

      setState(() {
        _isLoading = false;
        _loadError = null;
      });
    } catch (e) {
      if (!mounted) return;

      setState(() {
        _isLoading = false;
        _loadError = 'Could not load your profile. Please try again.';
      });
    }
  }

  // Retry loading profile
  void _retryLoad() {
    setState(() {
      _isLoading = true;
      _loadError = null;
    });

    _loadProfile();
  }

  // Save updated name to the backend
  Future<void> _saveName() async {
    final name = _nameController.text.trim();

    if (name.isEmpty) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(
          content: Text('Please enter your name.'),
        ),
      );
      return;
    }

    setState(() {
      _isSaving = true;
    });

    try {
      final updatedStudent =
          await ApiService.updateMyProfile(name: name);

      final savedName =
          updatedStudent['name']?.toString() ?? name;

      if (!mounted) return;

      _nameController.text = savedName;
      ProfileStore.instance.setName(savedName);

      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(
          content: Text('Profile updated successfully!'),
        ),
      );
    } catch (e) {
      if (!mounted) return;

      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(
          content: Text('Could not save your name. Please try again.'),
        ),
      );
    } finally {
      if (mounted) {
        setState(() {
          _isSaving = false;
        });
      }
    }
  }

  // Sign out
  void _signOut(BuildContext context) {
    ApiService.accessToken = null;
    ApiService.currentStudent = null;
    ProfileStore.instance.setName('');

    Navigator.of(context).pushAndRemoveUntil(
      MaterialPageRoute(
        builder: (_) => const LoginScreen(),
      ),
      (route) => false,
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Profile'),
      ),
      body: SafeArea(
        child: _isLoading
            ? const Center(
                child: CircularProgressIndicator(),
              )
            : _loadError != null
                ? Center(
                    child: Padding(
                      padding: const EdgeInsets.all(24),
                      child: Column(
                        mainAxisSize: MainAxisSize.min,
                        children: [
                          const Icon(
                            Icons.error_outline,
                            size: 42,
                            color: AppColors.muted,
                          ),
                          const SizedBox(height: 12),
                          Text(
                            _loadError!,
                            textAlign: TextAlign.center,
                          ),
                          const SizedBox(height: 16),
                          FilledButton(
                            onPressed: _retryLoad,
                            child: const Text('Try again'),
                          ),
                        ],
                      ),
                    ),
                  )
                : ListView(
                    padding: const EdgeInsets.fromLTRB(
                      20,
                      16,
                      20,
                      24,
                    ),
                    children: [
                      const Center(
                        child: AvatarEditor(size: 120),
                      ),
                      const SizedBox(height: 8),
                      const Center(
                        child: Text(
                          'Tap the camera to add a photo',
                          style: TextStyle(
                            fontSize: 13,
                            color: Color.fromARGB(255, 51, 48, 112),
                          ),
                        ),
                      ),

                      const SizedBox(height: 24),

                      const SectionTitle('Name'),
                      const SizedBox(height: 12),

                      TextField(
                        controller: _nameController,
                        textCapitalization: TextCapitalization.words,
                        textInputAction: TextInputAction.done,
                        onSubmitted: (_) => _saveName(),
                        decoration: InputDecoration(
                          labelText: 'Your name',
                          filled: true,
                          fillColor: Colors.white,
                          enabledBorder: OutlineInputBorder(
                            borderRadius: BorderRadius.circular(16),
                            borderSide: const BorderSide(
                              color: AppColors.border,
                            ),
                          ),
                          focusedBorder: OutlineInputBorder(
                            borderRadius: BorderRadius.circular(16),
                            borderSide: const BorderSide(
                              color: AppColors.primary,
                              width: 1.5,
                            ),
                          ),
                        ),
                      ),

                      const SizedBox(height: 12),

                      SizedBox(
                        height: 48,
                        child: FilledButton(
                          onPressed: _isSaving ? null : _saveName,
                          child: _isSaving
                              ? const SizedBox(
                                  width: 20,
                                  height: 20,
                                  child: CircularProgressIndicator(
                                    strokeWidth: 2,
                                    color: Colors.white,
                                  ),
                                )
                              : const Text(
                                  'Save Changes',
                                  style: TextStyle(
                                    fontSize: 15,
                                    fontWeight: FontWeight.w600,
                                  ),
                                ),
                        ),
                      ),

                      const SizedBox(height: 24),

                      const SectionTitle('Gender'),
                      const SizedBox(height: 12),
                      const GenderPicker(),

                      const SizedBox(height: 12),

                      const Text(
                        'Without a photo, your avatar shows an icon that matches your gender.',
                        style: TextStyle(
                          fontSize: 13,
                          height: 1.5,
                          color: Color.fromARGB(255, 51, 48, 112),
                        ),
                      ),

                      const SizedBox(height: 32),
                      const Divider(),
                      const SizedBox(height: 16),

                      SizedBox(
                        height: 50,
                        child: OutlinedButton.icon(
                          onPressed: () => _signOut(context),
                          icon: const Icon(Icons.logout),
                          label: const Text(
                            'Sign Out',
                            style: TextStyle(
                              fontSize: 15,
                              fontWeight: FontWeight.w600,
                            ),
                          ),
                          style: OutlinedButton.styleFrom(
                            foregroundColor: Colors.red,
                            side: const BorderSide(color: Colors.red),
                          ),
                        ),
                      ),
                    ],
                  ),
      ),
    );
  }
}
