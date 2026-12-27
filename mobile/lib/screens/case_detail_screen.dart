import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:cipher_mobile/models/case_model.dart';
import 'package:cipher_mobile/providers/router_provider.dart';
import 'package:cipher_mobile/theme/app_theme.dart';
import 'package:cipher_mobile/widgets/status_badge.dart';

class CaseDetailScreen extends ConsumerWidget {
  const CaseDetailScreen({required this.caseId, super.key});
  final String caseId;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final caseAsync = ref.watch(_caseDetailProvider(caseId));
    return Scaffold(
      appBar: AppBar(title: const Text('Case Detail')),
      body: caseAsync.when(
        loading: () => const Center(child: CircularProgressIndicator()),
        error: (e, _) => const Center(
          child: Text('Failed to load case',
              style: TextStyle(color: CipherColors.red)),
        ),
        data: (c) => _CaseDetailBody(case_: c),
      ),
    );
  }
}

final _caseDetailProvider =
    FutureProvider.family<CaseModel, String>((ref, caseId) {
  return ref.watch(authenticatedApiProvider).getCase(caseId);
});

class _CaseDetailBody extends StatelessWidget {
  const _CaseDetailBody({required this.case_});
  final CaseModel case_;

  @override
  Widget build(BuildContext context) {
    return ListView(
      padding: const EdgeInsets.all(16),
      children: [
        Text(
          case_.title,
          style: const TextStyle(
            color: CipherColors.primary,
            fontSize: 20,
            fontWeight: FontWeight.bold,
          ),
        ),
        const SizedBox(height: 12),
        Row(
          children: [
            StatusBadge(
                label: case_.status,
                color: CipherColors.statusColor(case_.status)),
            const SizedBox(width: 8),
            StatusBadge(
                label: case_.priority,
                color: CipherColors.priorityColor(case_.priority)),
          ],
        ),
        if (case_.description != null) ...[
          const SizedBox(height: 16),
          Text(case_.description!,
              style: const TextStyle(color: CipherColors.secondary)),
        ],
        const SizedBox(height: 16),
        Text(
          'Opened ${_fmt(case_.createdAt)}',
          style: const TextStyle(
              color: CipherColors.muted,
              fontSize: 12,
              fontFamily: 'monospace'),
        ),
      ],
    );
  }

  String _fmt(DateTime dt) =>
      '${dt.year}-${dt.month.toString().padLeft(2, '0')}-${dt.day.toString().padLeft(2, '0')}';
}
