import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:cipher_mobile/providers/auth_notifier.dart';
import 'package:cipher_mobile/screens/cases_screen.dart';
import 'package:cipher_mobile/screens/log_intel_screen.dart';
import 'package:cipher_mobile/screens/notes_screen.dart';
import 'package:cipher_mobile/screens/alerts_screen.dart';
import 'package:cipher_mobile/theme/app_theme.dart';

class HomeScreen extends ConsumerStatefulWidget {
  const HomeScreen({super.key});

  @override
  ConsumerState<HomeScreen> createState() => _HomeScreenState();
}

class _HomeScreenState extends ConsumerState<HomeScreen> {
  int _currentIndex = 0;

  static const _tabs = [
    CasesScreen(),
    LogIntelScreen(),
    NotesScreen(),
    AlertsScreen(),
  ];

  static const _navItems = [
    BottomNavigationBarItem(icon: Icon(Icons.folder_outlined), label: 'Cases'),
    BottomNavigationBarItem(icon: Icon(Icons.add_circle_outline), label: 'Log Intel'),
    BottomNavigationBarItem(icon: Icon(Icons.lock_outline), label: 'Notes'),
    BottomNavigationBarItem(icon: Icon(Icons.notifications_outlined), label: 'Alerts'),
  ];

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('CIPHER'),
        actions: [
          IconButton(
            icon: const Icon(Icons.logout, color: CipherColors.secondary),
            tooltip: 'Sign out',
            onPressed: () => ref.read(authNotifierProvider.notifier).logout(),
          ),
        ],
      ),
      body: IndexedStack(index: _currentIndex, children: _tabs),
      bottomNavigationBar: BottomNavigationBar(
        currentIndex: _currentIndex,
        onTap: (i) => setState(() => _currentIndex = i),
        items: _navItems,
      ),
    );
  }
}
