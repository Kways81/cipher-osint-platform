class IntelModel {
  const IntelModel({
    required this.id,
    required this.caseId,
    this.title,
    required this.content,
    required this.source,
    required this.confidence,
    required this.createdBy,
    required this.createdAt,
  });

  final String id;
  final String caseId;
  final String? title;
  final String content;
  final String source;
  final double confidence;
  final String createdBy;
  final DateTime createdAt;

  factory IntelModel.fromJson(Map<String, dynamic> json) => IntelModel(
        id: json['id'] as String,
        caseId: json['case_id'] as String,
        title: json['title'] as String?,
        content: json['content'] as String,
        source: json['source'] as String,
        confidence: (json['confidence'] as num).toDouble(),
        createdBy: json['created_by'] as String,
        createdAt: DateTime.parse(json['created_at'] as String),
      );
}
