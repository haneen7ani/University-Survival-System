
import 'dart:convert';
import 'package:http/http.dart' as http;

class ApiService {
  static const String baseUrl = 'http://127.0.0.1:8000';
  static String? accessToken;
  static Map<String, dynamic>? currentStudent;

  // Login
  static Future<Map<String, dynamic>> login({
    required String email,
    required String password,
  }) async {
    final response = await http.post(
      Uri.parse('$baseUrl/auth/auth/login'),
      headers: {'Content-Type': 'application/json'},
      body: jsonEncode({
        'email': email,
        'password': password,
      }),
    );

    if (response.statusCode == 200) {
      final data = jsonDecode(response.body) as Map<String, dynamic>;
      accessToken = data['access_token'] as String?;
      return data;
    }

    throw Exception('Login failed: ${response.body}');
  }

  // Register a new student
  static Future<Map<String, dynamic>> register({
    required String name,
    required String email,
    required String password,
    required int level,
    required int programId,
  }) async {
    final response = await http.post(
      Uri.parse('$baseUrl/students/'),
      headers: {'Content-Type': 'application/json'},
      body: jsonEncode({
        'name': name,
        'email': email,
        'password': password,
        'level': level,
        'gpa': 0.0,
        'program_id': programId,
      }),
    );

    if (response.statusCode == 200 || response.statusCode == 201) {
      return jsonDecode(response.body) as Map<String, dynamic>;
    }

    throw Exception('Registration failed: ${response.body}');
  }

  // Get current student
  static Future<Map<String, dynamic>> getMyStudent(
    String token,
  ) async {
    final response = await http.get(
      Uri.parse('$baseUrl/students/me'),
      headers: {
        'Authorization': 'Bearer $token',
      },
    );

    if (response.statusCode == 200) {
      final studentData =
          jsonDecode(response.body) as Map<String, dynamic>;
      currentStudent = studentData;
      return studentData;
    }

    throw Exception('Could not get student: ${response.body}');
  }

  // Get all universities
  static Future<List<dynamic>> getUniversities() async {
    final response = await http.get(
      Uri.parse('$baseUrl/universities/'),
    );

    if (response.statusCode == 200) {
      return jsonDecode(response.body) as List<dynamic>;
    }

    throw Exception('Could not load universities: ${response.body}');
  }

  // Get colleges, optionally filtered by university
  static Future<List<dynamic>> getColleges({
    int? universityId,
  }) async {
    final uri = Uri.parse('$baseUrl/colleges/').replace(
      queryParameters: {
        if (universityId != null)
          'university_id': universityId.toString(),
      },
    );

    final response = await http.get(uri);

    if (response.statusCode == 200) {
      return jsonDecode(response.body) as List<dynamic>;
    }

    throw Exception('Could not load colleges: ${response.body}');
  }

  // Get registration programs, optionally filtered by college and level
  static Future<List<dynamic>> getPrograms({
    int? collegeId,
    int? studyYear,
  }) async {
    final uri = Uri.parse('$baseUrl/programs/').replace(
      queryParameters: {
        if (collegeId != null)
          'college_id': collegeId.toString(),
        if (studyYear != null)
          'study_year': studyYear.toString(),
      },
    );

    final response = await http.get(uri);

    if (response.statusCode == 200) {
      return jsonDecode(response.body) as List<dynamic>;
    }

    throw Exception('Could not load programs: ${response.body}');
  }

  // Update current student's profile
  static Future<Map<String, dynamic>> updateMyProfile({
    required String name,
  }) async {
    if (accessToken == null) {
      throw Exception('Please login first');
    }

    final response = await http.patch(
      Uri.parse('$baseUrl/students/me'),
      headers: {
        'Content-Type': 'application/json',
        'Authorization': 'Bearer $accessToken',
      },
      body: jsonEncode({
        'name': name,
      }),
    );

    if (response.statusCode == 200) {
      final studentData =
          jsonDecode(response.body) as Map<String, dynamic>;

      currentStudent = studentData;
      return studentData;
    }

    throw Exception('Could not update profile: ${response.body}');
  }

  // Get a program by ID
  static Future<Map<String, dynamic>> getProgram(
    int programId,
  ) async {
    final response = await http.get(
      Uri.parse('$baseUrl/programs/$programId'),
    );

    if (response.statusCode == 200) {
      return jsonDecode(response.body) as Map<String, dynamic>;
    }

    throw Exception('Could not get program: ${response.body}');
  }

  // Get a college by ID
  static Future<Map<String, dynamic>> getCollege(
    int collegeId,
  ) async {
    final response = await http.get(
      Uri.parse('$baseUrl/colleges/$collegeId'),
    );

    if (response.statusCode == 200) {
      return jsonDecode(response.body) as Map<String, dynamic>;
    }

    throw Exception('Could not get college: ${response.body}');
  }

  // Get a university by ID
  static Future<Map<String, dynamic>> getUniversity(
    int universityId,
  ) async {
    final response = await http.get(
      Uri.parse('$baseUrl/universities/$universityId'),
    );

    if (response.statusCode == 200) {
      return jsonDecode(response.body) as Map<String, dynamic>;
    }

    throw Exception('Could not get university: ${response.body}');
  }

  // Get FAQ categories for a specific university
  static Future<List<dynamic>> getFaqCategoriesForUniversity(
    int universityId,
  ) async {
    final response = await http.get(
      Uri.parse('$baseUrl/faq-categories/university/$universityId'),
    );

    if (response.statusCode == 200) {
      return jsonDecode(response.body) as List<dynamic>;
    }

    throw Exception('Could not get FAQ categories: ${response.body}');
  }

  // Get all FAQs
  static Future<List<dynamic>> getFaqs() async {
    final response = await http.get(
      Uri.parse('$baseUrl/faqs/'),
    );

    if (response.statusCode == 200) {
      return jsonDecode(response.body) as List<dynamic>;
    }

    throw Exception('Could not get FAQs: ${response.body}');
  }

  // Get all courses
  static Future<List<dynamic>> getCourses() async {
    final response = await http.get(
      Uri.parse('$baseUrl/courses/'),
    );

    if (response.statusCode == 200) {
      return jsonDecode(response.body) as List<dynamic>;
    }

    throw Exception('Could not get courses: ${response.body}');
  }

  // Get course offerings
  static Future<List<dynamic>> getCourseOfferings() async {
    final response = await http.get(
      Uri.parse('$baseUrl/course-offerings/'),
    );

    if (response.statusCode == 200) {
      return jsonDecode(response.body) as List<dynamic>;
    }

    throw Exception('Could not get course offerings: ${response.body}');
  }

  // Get enrollments for the logged-in student
  static Future<List<dynamic>> getMyEnrollments() async {
    if (accessToken == null) {
      throw Exception('Please login first');
    }

    final response = await http.get(
      Uri.parse('$baseUrl/enrollments/me'),
      headers: {
        'Authorization': 'Bearer $accessToken',
      },
    );

    if (response.statusCode == 200) {
      return jsonDecode(response.body) as List<dynamic>;
    }

    throw Exception('Could not load my enrollments: ${response.body}');
  }

  // Get the current student's curriculum for a semester
  static Future<List<dynamic>> getMyCurriculum(
    int semesterId,
  ) async {
    if (accessToken == null) {
      throw Exception('Please login first');
    }

    final response = await http.get(
      Uri.parse(
        '$baseUrl/course-offerings/my-curriculum?semester_id=$semesterId',
      ),
      headers: {
        'Authorization': 'Bearer $accessToken',
      },
    );

    if (response.statusCode == 200) {
      return jsonDecode(response.body) as List<dynamic>;
    }

    throw Exception(
      'Could not load curriculum: ${response.body}',
    );
  }

  // Register the logged-in student in a course
  static Future<Map<String, dynamic>> registerCourse({
    required int courseOfferingId,
  }) async {
    if (accessToken == null) {
      throw Exception('Please login first');
    }

    final response = await http.post(
      Uri.parse('$baseUrl/enrollments/register'),
      headers: {
        'Content-Type': 'application/json',
        'Authorization': 'Bearer $accessToken',
      },
      body: jsonEncode({
        'course_offering_id': courseOfferingId,
      }),
    );

    if (response.statusCode == 200 || response.statusCode == 201) {
      return jsonDecode(response.body) as Map<String, dynamic>;
    }

    throw Exception('Could not register course: ${response.body}');
  }

  // Get tasks for the logged-in student
  static Future<List<dynamic>> getTasks() async {
    if (accessToken == null) {
      throw Exception('Please login first');
    }

    final response = await http.get(
      Uri.parse('$baseUrl/tasks/'),
      headers: {
        'Authorization': 'Bearer $accessToken',
      },
    );

    if (response.statusCode == 200) {
      return jsonDecode(response.body) as List<dynamic>;
    }

    throw Exception('Could not load tasks: ${response.body}');
  }

  // Create a new task
  static Future<Map<String, dynamic>> createTask({
    required String title,
    required String courseName,
    required String taskType,
    required DateTime dueDate,
  }) async {
    if (accessToken == null) {
      throw Exception('Please login first');
    }

    final response = await http.post(
      Uri.parse('$baseUrl/tasks/'),
      headers: {
        'Content-Type': 'application/json',
        'Authorization': 'Bearer $accessToken',
      },
      body: jsonEncode({
        'title': title,
        'course_name': courseName,
        'task_type': taskType,
        'due_date': dueDate.toIso8601String(),
        'is_completed': false,
      }),
    );

    if (response.statusCode == 201) {
      return jsonDecode(response.body) as Map<String, dynamic>;
    }

    throw Exception('Could not create task: ${response.body}');
  }

  // Update task completion
  static Future<Map<String, dynamic>> updateTask({
    required int taskId,
    required bool isCompleted,
  }) async {
    if (accessToken == null) {
      throw Exception('Please login first');
    }

    final response = await http.patch(
      Uri.parse('$baseUrl/tasks/$taskId'),
      headers: {
        'Content-Type': 'application/json',
        'Authorization': 'Bearer $accessToken',
      },
      body: jsonEncode({
        'is_completed': isCompleted,
        'status': isCompleted ? 'completed' : 'pending',
      }),
    );

    if (response.statusCode == 200) {
      return jsonDecode(response.body) as Map<String, dynamic>;
    }

    throw Exception('Could not update task: ${response.body}');
  }

  // Delete a task
  static Future<void> deleteTask(int taskId) async {
    if (accessToken == null) {
      throw Exception('Please login first');
    }

    final response = await http.delete(
      Uri.parse('$baseUrl/tasks/$taskId'),
      headers: {
        'Authorization': 'Bearer $accessToken',
      },
    );

    if (response.statusCode != 204) {
      throw Exception('Could not delete task: ${response.body}');
    }
  }
}
