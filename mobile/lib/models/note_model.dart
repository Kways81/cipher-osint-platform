class NoteModel {
  const NoteModel({
    required this.id,
    required this.caseId,
    required this.createdAt,
    required this.updatedAt,
  });

  final String id;
  final String caseId;
  final DateTime createdAt;
  final DateTime updatedAt;

  factory NoteModel.fromJson(Map<String, dynamic> json) => NoteModel(
        id: json['id'] as String,
        caseId: json['case_id'] as String,
        createdAt: DateTime.parse(json['created_at'] as String),
        updatedAt: DateTime.parse(json['updated_at'] as String),
      );
}
