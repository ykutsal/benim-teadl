import 'package:flutter/material.dart';

class TieupPainter extends CustomPainter {
  final Map<String,dynamic> pattern;
  final double baseSize;

  @override
  TieupPainter(this.baseSize, this.pattern);

  @override
  void paint(Canvas canvas, Size size) {
    var tieup = pattern['tieups'];

    var paint = Paint()
      ..color = Colors.black..strokeWidth = 0.5;

    // Draw grid
    for (double i = 0; i <= size.width; i += baseSize) {
      canvas.drawLine(Offset(i.toDouble(), size.height), Offset(i.toDouble(), 0), paint);
    }
  for (double y = 0; y <= size.height; y += baseSize) {
      canvas.drawLine(Offset(0, y.toDouble()), Offset(size.width, y.toDouble()), paint);
    }

    for (var i = 0; i < tieup.length; i++) {
      List<dynamic>? tie = tieup[i];
      if (tie != null) {
        for (var j = 0; j < tie.length; j++) {
          canvas.drawRect(
            Offset(i.toDouble()*baseSize, size.height - (tie[j]*baseSize)) &
            Size(baseSize.toDouble(), baseSize.toDouble()),
            paint);
        }
      }
    }
  }
  @override
  bool shouldRepaint(CustomPainter oldDelegate) {
    return false;
  }
}
