import 'package:flutter/foundation.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:cipher_mobile/providers/auth_notifier.dart';
import 'package:cipher_mobile/screens/login_screen.dart';
import 'package:cipher_mobile/screens/home_screen.dart';
import 'package:cipher_mobile/screens/case_detail_screen.dart';
import 'package:cipher_mobile/services/api_service.dart';

class _GoRouterNotifier extends ChangeNotifier {
  _GoRouterNotifier(Ref ref) {
    ref.listen(authNotifierProvider, (_, __) => notifyListeners());
  }
}

final routerProvider = Provider<GoRouter>((ref) {
  final notifier = _GoRouterNotifier(ref);
  return GoRouter(
    refreshListenable: notifier,
    initialLocation: '/',
    redirect: (context, state) {
      final authAsync = ref.read(authNotifierProvider);
      if (authAsync.isLoading) return null;
      final token = authAsync.valueOrNull;
      final onLogin = state.matchedLocation == '/login';
      if (token == null && !onLogin) return '/login';
      if (token != null && onLogin) return '/';
      return null;
    },
    routes: [
      GoRoute(path: '/login', builder: (_, __) => const LoginScreen()),
      GoRoute(
        path: '/',
        builder: (_, __) => const HomeScreen(),
        routes: [
          GoRoute(
            path: 'cases/:caseId',
            builder: (_, state) => CaseDetailScreen(
              caseId: state.pathParameters['caseId']!,
            ),
          ),
        ],
      ),
    ],
  );
});

final authenticatedApiProvider = Provider<ApiService>((ref) {
  final token = ref.watch(authNotifierProvider).valueOrNull;
  return ApiService(token: token);
});
