import 'dart:convert';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:http/http.dart' as http;
import 'package:cipher_mobile/models/alert_model.dart';
import 'package:cipher_mobile/models/case_model.dart';
import 'package:cipher_mobile/models/intel_model.dart';
import 'package:cipher_mobile/models/note_model.dart';

class ApiException implements Exception {
  const ApiException(this.message);
  final String message;
  @override
  String toString() => 'ApiException: $message';
}

class ApiService {
  ApiService({
    http.Client? client,
    required String? token,
    String baseUrl = 'http://10.0.2.2:8000/api/v1',
  })  : _client = client ?? http.Client(),
        _token = token,
        _baseUrl = baseUrl;

  final http.Client _client;
  final String? _token;
  final String _baseUrl;

  Map<String, String> get _authHeaders => {
        'Content-Type': 'application/json',
        if (_token != null) 'Authorization': 'Bearer $_token',
      };

  dynamic _parse(http.Response response) {
    if (response.statusCode == 401) throw const ApiException('Unauthorized');
    Map<String, dynamic>? body;
    try {
      body = json.decode(response.body) as Map<String, dynamic>;
    } catch (_) {}
    if (response.statusCode >= 400) {
      throw ApiException(body?['detail'] as String? ?? 'Request failed (${response.statusCode})');
    }
    return body!['data'];
  }

  Future<String> login(String username, String password) async {
    final response = await _client.post(
      Uri.parse('$_baseUrl/auth/login'),
      headers: {'Content-Type': 'application/json'},
      body: json.encode({'username': username, 'password': password}),
    );
    final data = _parse(response) as Map<String, dynamic>;
    return data['access_token'] as String;
  }

  Future<List<CaseModel>> getCases() async {
    final response = await _client.get(
      Uri.parse('$_baseUrl/cases'),
      headers: _authHeaders,
    );
    final data = _parse(response) as List<dynamic>;
    return data.map((e) => CaseModel.fromJson(e as Map<String, dynamic>)).toList();
  }

  Future<CaseModel> getCase(String caseId) async {
    final response = await _client.get(
      Uri.parse('$_baseUrl/cases/$caseId'),
      headers: _authHeaders,
    );
    return CaseModel.fromJson(_parse(response) as Map<String, dynamic>);
  }

  Future<List<AlertModel>> getAlerts(String caseId) async {
    final response = await _client.get(
      Uri.parse('$_baseUrl/alerts?case_id=$caseId'),
      headers: _authHeaders,
    );
    final data = _parse(response) as List<dynamic>;
    return data.map((e) => AlertModel.fromJson(e as Map<String, dynamic>)).toList();
  }

  Future<AlertModel> acknowledgeAlert(String alertId) async {
    final response = await _client.patch(
      Uri.parse('$_baseUrl/alerts/$alertId/acknowledge'),
      headers: _authHeaders,
    );
    return AlertModel.fromJson(_parse(response) as Map<String, dynamic>);
  }

  Future<IntelModel> createIntel({
    required String caseId,
    String? title,
    required String content,
  }) async {
    final response = await _client.post(
      Uri.parse('$_baseUrl/intel'),
      headers: _authHeaders,
      body: json.encode({
        'case_id': caseId,
        'content': content,
        if (title != null && title.isNotEmpty) 'title': title,
      }),
    );
    return IntelModel.fromJson(_parse(response) as Map<String, dynamic>);
  }

  Future<NoteModel> createNote({
    required String caseId,
    required String body,
  }) async {
    final response = await _client.post(
      Uri.parse('$_baseUrl/notes'),
      headers: _authHeaders,
      body: json.encode({'case_id': caseId, 'body': body}),
    );
    return NoteModel.fromJson(_parse(response) as Map<String, dynamic>);
  }
}

final apiServiceProvider = Provider<ApiService>((ref) {
  throw UnimplementedError('apiServiceProvider must be overridden');
});
