import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:cipher_mobile/providers/cases_notifier.dart';
import 'package:cipher_mobile/providers/router_provider.dart';
import 'package:cipher_mobile/theme/app_theme.dart';
import 'package:cipher_mobile/widgets/case_picker.dart';

class LogIntelScreen extends ConsumerStatefulWidget {
  const LogIntelScreen({super.key});

  @override
  ConsumerState<LogIntelScreen> createState() => _LogIntelScreenState();
}

class _LogIntelScreenState extends ConsumerState<LogIntelScreen> {
  final _titleCtrl = TextEditingController();
  final _contentCtrl = TextEditingController();
  String? _selectedCaseId;
  bool _submitting = false;

  @override
  void dispose() {
    _titleCtrl.dispose();
    _contentCtrl.dispose();
    super.dispose();
  }

  Future<void> _submit() async {
    if (_selectedCaseId == null) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Select a case first')),
      );
      return;
    }
    if (_contentCtrl.text.trim().isEmpty) return;

    setState(() => _submitting = true);
    try {
      await ref.read(authenticatedApiProvider).createIntel(
            caseId: _selectedCaseId!,
            title:
                _titleCtrl.text.trim().isEmpty ? null : _titleCtrl.text.trim(),
            content: _contentCtrl.text.trim(),
          );
      if (!mounted) return;
      _titleCtrl.clear();
      _contentCtrl.clear();
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(
          content: Text('Intel report logged'),
          backgroundColor: CipherColors.green,
        ),
      );
    } catch (e) {
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          content:
              Text(e.toString().replaceFirst('ApiException: ', '')),
          backgroundColor: CipherColors.red,
        ),
      );
    } finally {
      if (mounted) setState(() => _submitting = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final cases = ref.watch(casesProvider).valueOrNull ?? [];

    return SingleChildScrollView(
      padding: const EdgeInsets.all(16),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          const Text(
            'LOG INTEL REPORT',
            style: TextStyle(
              color: CipherColors.secondary,
              fontSize: 11,
              fontFamily: 'monospace',
              fontWeight: FontWeight.bold,
              letterSpacing: 1.5,
            ),
          ),
          const SizedBox(height: 16),
          CasePicker(
            cases: cases,
            selectedCaseId: _selectedCaseId,
            onChanged: (id) => setState(() => _selectedCaseId = id),
          ),
          const SizedBox(height: 16),
          TextFormField(
            controller: _titleCtrl,
            decoration: const InputDecoration(labelText: 'Title (optional)'),
            textInputAction: TextInputAction.next,
          ),
          const SizedBox(height: 16),
          TextFormField(
            controller: _contentCtrl,
            decoration: const InputDecoration(
              labelText: 'Content *',
              alignLabelWithHint: true,
            ),
            maxLines: 6,
            textInputAction: TextInputAction.newline,
          ),
          const SizedBox(height: 24),
          ElevatedButton(
            onPressed: _submitting ? null : _submit,
            child: _submitting
                ? const SizedBox(
                    height: 20,
                    width: 20,
                    child: CircularProgressIndicator(
                        strokeWidth: 2, color: CipherColors.navy),
                  )
                : const Text('Submit Intel Report'),
          ),
        ],
      ),
    );
  }
}
