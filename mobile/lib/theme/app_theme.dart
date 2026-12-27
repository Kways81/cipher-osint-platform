// mobile/lib/theme/app_theme.dart
import 'package:flutter/material.dart';

abstract final class CipherColors {
  static const navy    = Color(0xFF0a0e1a);
  static const surface = Color(0xFF111827);
  static const border  = Color(0xFF1f2937);
  static const amber   = Color(0xFFf59e0b);
  static const green   = Color(0xFF10b981);
  static const red     = Color(0xFFef4444);
  static const blue    = Color(0xFF3b82f6);
  static const primary = Color(0xFFf9fafb);
  static const secondary = Color(0xFF9ca3af);
  static const muted   = Color(0xFF4b5563);

  static Color statusColor(String status) => switch (status) {
    'open'     => green,
    'closed'   => secondary,
    'archived' => muted,
    _          => secondary,
  };

  static Color priorityColor(String priority) => switch (priority) {
    'critical' => red,
    'high'     => const Color(0xFFf97316),
    'medium'   => amber,
    'low'      => blue,
    _          => secondary,
  };

  static Color severityColor(String severity) => switch (severity) {
    'critical' => red,
    'high'     => red,
    'medium'   => amber,
    'low'      => blue,
    _          => secondary,
  };
}

abstract final class AppTheme {
  static ThemeData get dark => ThemeData(
    brightness: Brightness.dark,
    scaffoldBackgroundColor: CipherColors.navy,
    colorScheme: const ColorScheme.dark(
      surface: CipherColors.surface,
      primary: CipherColors.amber,
      onPrimary: CipherColors.navy,
      secondary: CipherColors.secondary,
      error: CipherColors.red,
    ),
    appBarTheme: const AppBarTheme(
      backgroundColor: CipherColors.surface,
      foregroundColor: CipherColors.primary,
      elevation: 0,
      titleTextStyle: TextStyle(
        fontFamily: 'monospace',
        fontSize: 16,
        fontWeight: FontWeight.bold,
        color: CipherColors.amber,
        letterSpacing: 2,
      ),
    ),
    bottomNavigationBarTheme: const BottomNavigationBarThemeData(
      backgroundColor: CipherColors.surface,
      selectedItemColor: CipherColors.amber,
      unselectedItemColor: CipherColors.secondary,
      type: BottomNavigationBarType.fixed,
      elevation: 0,
    ),
    inputDecorationTheme: InputDecorationTheme(
      filled: true,
      fillColor: CipherColors.navy,
      labelStyle: const TextStyle(color: CipherColors.secondary, fontSize: 12),
      border: OutlineInputBorder(
        borderRadius: BorderRadius.circular(6),
        borderSide: const BorderSide(color: CipherColors.border),
      ),
      enabledBorder: OutlineInputBorder(
        borderRadius: BorderRadius.circular(6),
        borderSide: const BorderSide(color: CipherColors.border),
      ),
      focusedBorder: OutlineInputBorder(
        borderRadius: BorderRadius.circular(6),
        borderSide: const BorderSide(color: CipherColors.amber),
      ),
    ),
    elevatedButtonTheme: ElevatedButtonThemeData(
      style: ElevatedButton.styleFrom(
        backgroundColor: CipherColors.amber,
        foregroundColor: CipherColors.navy,
        minimumSize: const Size(double.infinity, 44),
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(6)),
        textStyle: const TextStyle(fontWeight: FontWeight.bold, fontSize: 14),
      ),
    ),
    cardTheme: CardTheme(
      color: CipherColors.surface,
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(8),
        side: const BorderSide(color: CipherColors.border),
      ),
      elevation: 0,
      margin: EdgeInsets.zero,
    ),
    dividerColor: CipherColors.border,
    dividerTheme: const DividerThemeData(color: CipherColors.border, space: 1),
  );
}
