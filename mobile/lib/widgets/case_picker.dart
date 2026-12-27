import 'package:flutter/material.dart';
import 'package:cipher_mobile/models/case_model.dart';
import 'package:cipher_mobile/theme/app_theme.dart';

class CasePicker extends StatelessWidget {
  const CasePicker({
    required this.cases,
    required this.selectedCaseId,
    required this.onChanged,
    super.key,
  });

  final List<CaseModel> cases;
  final String? selectedCaseId;
  final void Function(String?) onChanged;

  @override
  Widget build(BuildContext context) {
    return DropdownButtonFormField<String>(
      value: selectedCaseId,
      decoration: const InputDecoration(labelText: 'Case'),
      dropdownColor: CipherColors.surface,
      style: const TextStyle(color: CipherColors.primary, fontSize: 14),
      hint: const Text('Select case', style: TextStyle(color: CipherColors.secondary)),
      items: cases
          .map((c) => DropdownMenuItem(value: c.id, child: Text(c.title)))
          .toList(),
      onChanged: onChanged,
    );
  }
}
