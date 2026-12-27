import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_secure_storage/flutter_secure_storage.dart';
import 'package:cipher_mobile/services/api_service.dart';

const _tokenKey = 'cipher_token';
const _storage = FlutterSecureStorage();

class AuthNotifier extends AsyncNotifier<String?> {
  @override
  Future<String?> build() async {
    return _storage.read(key: _tokenKey);
  }

  Future<void> login(String username, String password) async {
    state = const AsyncLoading();
    try {
      final rawApi = ApiService(token: null);
      final token = await rawApi.login(username, password);
      await _storage.write(key: _tokenKey, value: token);
      state = AsyncData(token);
    } catch (e, st) {
      state = AsyncError(e, st);
    }
  }

  Future<void> logout() async {
    await _storage.delete(key: _tokenKey);
    state = const AsyncData(null);
  }
}

final authNotifierProvider =
    AsyncNotifierProvider<AuthNotifier, String?>(AuthNotifier.new);
