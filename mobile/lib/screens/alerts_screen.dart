import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:cipher_mobile/models/alert_model.dart';
import 'package:cipher_mobile/providers/cases_notifier.dart';
import 'package:cipher_mobile/providers/router_provider.dart';
import 'package:cipher_mobile/theme/app_theme.dart';
import 'package:cipher_mobile/widgets/case_picker.dart';
import 'package:cipher_mobile/widgets/status_badge.dart';

class AlertsScreen extends ConsumerStatefulWidget {
  const AlertsScreen({super.key});

  @override
  ConsumerState<AlertsScreen> createState() => _AlertsScreenState();
}

class _AlertsScreenState extends ConsumerState<AlertsScreen> {
  String? _selectedCaseId;
  List<AlertModel> _alerts = [];
  bool _loading = false;

  Future<void> _loadAlerts(String caseId) async {
    setState(() => _loading = true);
    try {
      final alerts =
          await ref.read(authenticatedApiProvider).getAlerts(caseId);
      alerts.sort((a, b) => b.createdAt.compareTo(a.createdAt));
      if (mounted) setState(() => _alerts = alerts);
    } catch (e) {
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(
            content: Text('Failed to load alerts'),
            backgroundColor: CipherColors.red),
      );
    } finally {
      if (mounted) setState(() => _loading = false);
    }
  }

  Future<void> _acknowledge(AlertModel alert) async {
    try {
      final updated =
          await ref.read(authenticatedApiProvider).acknowledgeAlert(alert.id);
      setState(() {
        final idx = _alerts.indexWhere((a) => a.id == alert.id);
        if (idx >= 0) _alerts[idx] = updated;
      });
    } catch (_) {
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(
          content: Text('Failed to acknowledge alert'),
          backgroundColor: CipherColors.red,
        ),
      );
    }
  }

  @override
  Widget build(BuildContext context) {
    final cases = ref.watch(casesProvider).valueOrNull ?? [];

    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        Padding(
          padding: const EdgeInsets.all(16),
          child: CasePicker(
            cases: cases,
            selectedCaseId: _selectedCaseId,
            onChanged: (id) {
              setState(() {
                _selectedCaseId = id;
                _alerts = [];
              });
              if (id != null) _loadAlerts(id);
            },
          ),
        ),
        Expanded(
          child: _selectedCaseId == null
              ? const Center(
                  child: Text('Select a case to view alerts',
                      style: TextStyle(color: CipherColors.secondary)),
                )
              : _loading
                  ? const Center(child: CircularProgressIndicator())
                  : _alerts.isEmpty
                      ? const Center(
                          child: Text('No alerts for this case',
                              style:
                                  TextStyle(color: CipherColors.secondary)),
                        )
                      : RefreshIndicator(
                          onRefresh: () => _loadAlerts(_selectedCaseId!),
                          child: ListView.separated(
                            padding: const EdgeInsets.symmetric(horizontal: 16),
                            itemCount: _alerts.length,
                            separatorBuilder: (_, __) =>
                                const SizedBox(height: 8),
                            itemBuilder: (_, i) => _AlertCard(
                              alert: _alerts[i],
                              onAcknowledge: () => _acknowledge(_alerts[i]),
                            ),
                          ),
                        ),
        ),
      ],
    );
  }
}

class _AlertCard extends StatelessWidget {
  const _AlertCard({required this.alert, required this.onAcknowledge});
  final AlertModel alert;
  final VoidCallback onAcknowledge;

  @override
  Widget build(BuildContext context) {
    return Opacity(
      opacity: alert.isRead ? 0.45 : 1.0,
      child: Card(
        child: Padding(
          padding: const EdgeInsets.all(12),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Row(
                children: [
                  StatusBadge(
                    label: alert.severity,
                    color: CipherColors.severityColor(alert.severity),
                  ),
                  const SizedBox(width: 8),
                  Text(
                    _fmt(alert.createdAt),
                    style: const TextStyle(
                        color: CipherColors.muted,
                        fontSize: 10,
                        fontFamily: 'monospace'),
                  ),
                  const Spacer(),
                  if (!alert.isRead)
                    TextButton(
                      onPressed: onAcknowledge,
                      child: const Text('Acknowledge',
                          style: TextStyle(
                              color: CipherColors.amber, fontSize: 12)),
                    ),
                ],
              ),
              const SizedBox(height: 8),
              Text(alert.message,
                  style: const TextStyle(color: CipherColors.primary)),
            ],
          ),
        ),
      ),
    );
  }

  String _fmt(DateTime dt) =>
      '${dt.year}-${dt.month.toString().padLeft(2, '0')}-${dt.day.toString().padLeft(2, '0')} '
      '${dt.hour.toString().padLeft(2, '0')}:${dt.minute.toString().padLeft(2, '0')}';
}
