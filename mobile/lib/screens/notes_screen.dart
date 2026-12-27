import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:cipher_mobile/providers/cases_notifier.dart';
import 'package:cipher_mobile/providers/router_provider.dart';
import 'package:cipher_mobile/theme/app_theme.dart';
import 'package:cipher_mobile/widgets/case_picker.dart';

class NotesScreen extends ConsumerStatefulWidget {
  const NotesScreen({super.key});

  @override
  ConsumerState<NotesScreen> createState() => _NotesScreenState();
}

class _NotesScreenState extends ConsumerState<NotesScreen> {
  final _bodyCtrl = TextEditingController();
  String? _selectedCaseId;
  bool _submitting = false;

  @override
  void dispose() {
    _bodyCtrl.dispose();
    super.dispose();
  }

  Future<void> _submit() async {
    if (_selectedCaseId == null) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Select a case first')),
      );
      return;
    }
    if (_bodyCtrl.text.trim().isEmpty) return;

    setState(() => _submitting = true);
    try {
      await ref.read(authenticatedApiProvider).createNote(
            caseId: _selectedCaseId!,
            body: _bodyCtrl.text.trim(),
          );
      if (!mounted) return;
      _bodyCtrl.clear();
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(
          content: Text('Encrypted note saved'),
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
            'ENCRYPTED NOTE',
            style: TextStyle(
              color: CipherColors.secondary,
              fontSize: 11,
              fontFamily: 'monospace',
              fontWeight: FontWeight.bold,
              letterSpacing: 1.5,
            ),
          ),
          const SizedBox(height: 4),
          const Text(
            'This note is encrypted on the server. Contents cannot be read without your credentials.',
            style: TextStyle(color: CipherColors.muted, fontSize: 11),
          ),
          const SizedBox(height: 16),
          CasePicker(
            cases: cases,
            selectedCaseId: _selectedCaseId,
            onChanged: (id) => setState(() => _selectedCaseId = id),
          ),
          const SizedBox(height: 16),
          TextFormField(
            controller: _bodyCtrl,
            decoration: const InputDecoration(
              labelText: 'Note *',
              alignLabelWithHint: true,
            ),
            maxLines: 8,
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
                : const Text('Save Encrypted Note'),
          ),
        ],
      ),
    );
  }
}
