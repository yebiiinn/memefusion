import 'package:flutter/material.dart';
import 'screens/home_screen.dart';

void main() {
  runApp(const MemeFusionApp());
}

class MemeFusionApp extends StatelessWidget {
  const MemeFusionApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'MemeFusion',
      debugShowCheckedModeBanner: false,
      theme: ThemeData(
        colorScheme: ColorScheme.fromSeed(seedColor: Colors.deepPurple),
        useMaterial3: true,
      ),
      home: const HomeScreen(),
    );
  }
}

