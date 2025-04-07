import 'package:flutter/material.dart';
import 'pattern.dart';

class PatternViewer extends StatefulWidget {
  final Map<String,dynamic> pattern;
  final bool withEditor;
  const PatternViewer(this.pattern, {super.key, this.withEditor = false});

  @override
  State<PatternViewer> createState() => _PatternViewerState();
}

class _PatternViewerState extends State<PatternViewer> {
  bool controllerInitialised = false;
  final controller = TransformationController();
  final double baseSize = 5;

  void updatePattern(update) {
    setState(() {
      widget.pattern.addAll(update);
    });
  }

  @override
  Widget build(BuildContext context) {
    if (!controllerInitialised) {
      var warp = widget.pattern['warp'];
      var weft = widget.pattern['weft'];
      double draftWidth = warp['threading']?.length * baseSize + weft['treadles'] * baseSize + baseSize;
      final zoomFactor = 1.0;
      final xTranslate = draftWidth - MediaQuery.of(context).size.width - 0; 
      final yTranslate = 0.0;
      controller.value.setEntry(0, 0, zoomFactor);
      controller.value.setEntry(1, 1, zoomFactor);
      controller.value.setEntry(2, 2, zoomFactor);
      controller.value.setEntry(0, 3, -xTranslate);
      controller.value.setEntry(1, 3, -yTranslate);
      setState(() => controllerInitialised = true);
    }

    return  InteractiveViewer(
      minScale: 0.5,
      maxScale: 5,
      constrained: false,
      transformationController: controller,
      child: RepaintBoundary(child: Pattern(widget.pattern))
    );
  }
}
