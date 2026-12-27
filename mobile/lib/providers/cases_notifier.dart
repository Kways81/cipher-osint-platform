import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:cipher_mobile/models/case_model.dart';
import 'package:cipher_mobile/providers/router_provider.dart';

class CasesNotifier extends AsyncNotifier<List<CaseModel>> {
  @override
  Future<List<CaseModel>> build() async {
    final cases = await ref.watch(authenticatedApiProvider).getCases();
    cases.sort((a, b) => b.createdAt.compareTo(a.createdAt));
    return cases;
  }

  Future<void> refresh() async {
    ref.invalidateSelf();
    await future;
  }
}

final casesProvider =
    AsyncNotifierProvider<CasesNotifier, List<CaseModel>>(CasesNotifier.new);
