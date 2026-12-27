import 'dart:convert';
import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:cipher_mobile/services/api_service.dart';
import 'package:cipher_mobile/models/case_model.dart';

http.Client _mockClient(int status, Map<String, dynamic> body) =>
    MockClient((_) async => http.Response(json.encode(body), status));

const _fakeToken = 'test.jwt.token';

void main() {
  group('ApiService.login', () {
    test('returns token on success', () async {
      final client = _mockClient(200, {
        'data': {'access_token': _fakeToken, 'token_type': 'bearer'},
        'message': 'Login successful',
        'success': true,
      });
      final svc = ApiService(client: client, token: null);
      final token = await svc.login('user', 'pass');
      expect(token, _fakeToken);
    });

    test('throws ApiException on 401', () async {
      final client = _mockClient(401, {'detail': 'Invalid credentials'});
      final svc = ApiService(client: client, token: null);
      expect(() => svc.login('user', 'wrong'), throwsA(isA<ApiException>()));
    });
  });

  group('ApiService.getCases', () {
    test('returns list of CaseModel', () async {
      final client = _mockClient(200, {
        'data': [
          {
            'id': 'aaaaaaaa-0000-0000-0000-000000000001',
            'title': 'Op Nightwatch',
            'description': null,
            'status': 'open',
            'priority': 'high',
            'created_by': 'aaaaaaaa-0000-0000-0000-000000000002',
            'assigned_to': null,
            'created_at': '2026-06-04T10:00:00',
            'updated_at': '2026-06-04T10:00:00',
          }
        ],
        'message': 'Cases retrieved',
        'success': true,
      });
      final svc = ApiService(client: client, token: _fakeToken);
      final cases = await svc.getCases();
      expect(cases, hasLength(1));
      expect(cases.first, isA<CaseModel>());
      expect(cases.first.title, 'Op Nightwatch');
    });
  });

  group('ApiService.createIntel', () {
    test('returns IntelModel on success', () async {
      final client = _mockClient(200, {
        'data': {
          'id': 'cccccccc-0000-0000-0000-000000000001',
          'case_id': 'aaaaaaaa-0000-0000-0000-000000000001',
          'title': 'Sighting',
          'content': 'Subject observed.',
          'source': 'manual',
          'confidence': 0.5,
          'created_by': 'aaaaaaaa-0000-0000-0000-000000000002',
          'created_at': '2026-06-04T12:00:00',
        },
        'message': 'Intel report created',
        'success': true,
      });
      final svc = ApiService(client: client, token: _fakeToken);
      final intel = await svc.createIntel(
        caseId: 'aaaaaaaa-0000-0000-0000-000000000001',
        title: 'Sighting',
        content: 'Subject observed.',
      );
      expect(intel.content, 'Subject observed.');
    });
  });
}
