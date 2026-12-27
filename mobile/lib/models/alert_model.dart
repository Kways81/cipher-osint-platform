class AlertModel {
  const AlertModel({
    required this.id,
    required this.caseId,
    this.entityId,
    required this.message,
    required this.severity,
    required this.isRead,
    required this.createdAt,
  });

  final String id;
  final String caseId;
  final String? entityId;
  final String message;
  final String severity;
  final bool isRead;
  final DateTime createdAt;

  factory AlertModel.fromJson(Map<String, dynamic> json) => AlertModel(
        id: json['id'] as String,
        caseId: json['case_id'] as String,
        entityId: json['entity_id'] as String?,
        message: json['message'] as String,
        severity: json['severity'] as String,
        isRead: json['is_read'] as bool,
        createdAt: DateTime.parse(json['created_at'] as String),
      );

  AlertModel copyWith({bool? isRead}) => AlertModel(
        id: id,
        caseId: caseId,
        entityId: entityId,
        message: message,
        severity: severity,
        isRead: isRead ?? this.isRead,
        createdAt: createdAt,
      );
}
