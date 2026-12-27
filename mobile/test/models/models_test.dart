import 'package:flutter_test/flutter_test.dart';
import 'package:cipher_mobile/models/case_model.dart';
import 'package:cipher_mobile/models/alert_model.dart';
import 'package:cipher_mobile/models/intel_model.dart';
import 'package:cipher_mobile/models/note_model.dart';

void main() {
  group('CaseModel', () {
    test('parses from JSON', () {
      final json = {
        'id': 'aaaaaaaa-0000-0000-0000-000000000001',
        'title': 'Operation Nightwatch',
        'description': 'Surveillance op',
        'status': 'open',
        'priority': 'high',
        'created_by': 'aaaaaaaa-0000-0000-0000-000000000002',
        'assigned_to': null,
        'created_at': '2026-06-04T10:00:00',
        'updated_at': '2026-06-04T10:00:00',
      };
      final model = CaseModel.fromJson(json);
      expect(model.id, 'aaaaaaaa-0000-0000-0000-000000000001');
      expect(model.title, 'Operation Nightwatch');
      expect(model.status, 'open');
      expect(model.priority, 'high');
      expect(model.assignedTo, isNull);
    });
  });

  group('AlertModel', () {
    test('parses from JSON', () {
      final json = {
        'id': 'bbbbbbbb-0000-0000-0000-000000000001',
        'case_id': 'aaaaaaaa-0000-0000-0000-000000000001',
        'entity_id': null,
        'message': 'High-risk entity detected',
        'severity': 'high',
        'is_read': false,
        'created_at': '2026-06-04T11:00:00',
      };
      final model = AlertModel.fromJson(json);
      expect(model.message, 'High-risk entity detected');
      expect(model.severity, 'high');
      expect(model.isRead, false);
    });
  });

  group('IntelModel', () {
    test('parses from JSON', () {
      final json = {
        'id': 'cccccccc-0000-0000-0000-000000000001',
        'case_id': 'aaaaaaaa-0000-0000-0000-000000000001',
        'title': 'Sighting Report',
        'content': 'Subject seen at Waterloo Station.',
        'source': 'manual',
        'confidence': 0.8,
        'created_by': 'aaaaaaaa-0000-0000-0000-000000000002',
        'created_at': '2026-06-04T12:00:00',
      };
      final model = IntelModel.fromJson(json);
      expect(model.content, 'Subject seen at Waterloo Station.');
      expect(model.confidence, 0.8);
    });
  });

  group('NoteModel', () {
    test('parses from JSON', () {
      final json = {
        'id': 'dddddddd-0000-0000-0000-000000000001',
        'case_id': 'aaaaaaaa-0000-0000-0000-000000000001',
        'created_at': '2026-06-04T13:00:00',
        'updated_at': '2026-06-04T13:00:00',
      };
      final model = NoteModel.fromJson(json);
      expect(model.id, 'dddddddd-0000-0000-0000-000000000001');
      expect(model.caseId, 'aaaaaaaa-0000-0000-0000-000000000001');
    });
  });
}
