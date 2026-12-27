class CaseModel {
  const CaseModel({
    required this.id,
    required this.title,
    this.description,
    required this.status,
    required this.priority,
    required this.createdBy,
    this.assignedTo,
    required this.createdAt,
    required this.updatedAt,
  });

  final String id;
  final String title;
  final String? description;
  final String status;
  final String priority;
  final String createdBy;
  final String? assignedTo;
  final DateTime createdAt;
  final DateTime updatedAt;

  factory CaseModel.fromJson(Map<String, dynamic> json) => CaseModel(
        id: json['id'] as String,
        title: json['title'] as String,
        description: json['description'] as String?,
        status: json['status'] as String,
        priority: json['priority'] as String,
        createdBy: json['created_by'] as String,
        assignedTo: json['assigned_to'] as String?,
        createdAt: DateTime.parse(json['created_at'] as String),
        updatedAt: DateTime.parse(json['updated_at'] as String),
      );
}
