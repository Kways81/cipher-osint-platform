import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:cipher_mobile/models/case_model.dart';
import 'package:cipher_mobile/providers/cases_notifier.dart';
import 'package:cipher_mobile/theme/app_theme.dart';
import 'package:cipher_mobile/widgets/status_badge.dart';

class CasesScreen extends ConsumerWidget {
  const CasesScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final casesAsync = ref.watch(casesProvider);
    return casesAsync.when(
      loading: () => const Center(child: CircularProgressIndicator()),
      error: (e, _) => Center(
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            const Text('Failed to load cases',
                style: TextStyle(color: CipherColors.secondary)),
            const SizedBox(height: 12),
            ElevatedButton(
              onPressed: () => ref.read(casesProvider.notifier).refresh(),
              child: const Text('Retry'),
            ),
          ],
        ),
      ),
      data: (cases) => RefreshIndicator(
        onRefresh: () => ref.read(casesProvider.notifier).refresh(),
        child: cases.isEmpty
            ? const Center(
                child: Text('No cases found',
                    style: TextStyle(color: CipherColors.secondary)),
              )
            : ListView.separated(
                padding: const EdgeInsets.all(16),
                itemCount: cases.length,
                separatorBuilder: (_, __) => const SizedBox(height: 8),
                itemBuilder: (_, i) => _CaseCard(case_: cases[i]),
              ),
      ),
    );
  }
}

class _CaseCard extends StatelessWidget {
  const _CaseCard({required this.case_});
  final CaseModel case_;

  @override
  Widget build(BuildContext context) {
    return Card(
      child: InkWell(
        borderRadius: BorderRadius.circular(8),
        onTap: () => context.push('/cases/${case_.id}'),
        child: Padding(
          padding: const EdgeInsets.all(16),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(
                case_.title,
                style: const TextStyle(
                  color: CipherColors.primary,
                  fontWeight: FontWeight.w600,
                  fontSize: 15,
                ),
              ),
              const SizedBox(height: 8),
              Row(
                children: [
                  StatusBadge(
                    label: case_.status,
                    color: CipherColors.statusColor(case_.status),
                  ),
                  const SizedBox(width: 8),
                  StatusBadge(
                    label: case_.priority,
                    color: CipherColors.priorityColor(case_.priority),
                  ),
                ],
              ),
            ],
          ),
        ),
      ),
    );
  }
}
