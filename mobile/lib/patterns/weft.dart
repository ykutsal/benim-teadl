import 'package:flutter/material.dart';
import '../util.dart';

class WeftPainter extends CustomPainter {
  final Map<String,dynamic> pattern;
  final double baseSize;

  @override
  WeftPainter(this.baseSize, this.pattern);

  @override
  void paint(Canvas canvas, Size size) {
    var weft = pattern['weft'];

    var paint = Paint()
      ..color = Colors.black
      ..strokeWidth = 0.5;

    // Draw grid
    for (double i = 0; i <= size.width; i += baseSize) {
      canvas.drawLine(Offset(i.toDouble(), size.height), Offset(i.toDouble(), 0), paint);
    }
  for (double y = 0; y <= size.height; y += baseSize) {
      canvas.drawLine(Offset(0, y.toDouble()), Offset(size.width, y.toDouble()), paint);
    }

    for (var i = 0; i < weft['treadling'].length; i++) {
      var thread = weft['treadling'][i];
      int? treadle = thread?['treadle'];
      String? colour = weft['defaultColour'];
      double y = i.toDouble()*baseSize;
      if (treadle != null && treadle > 0) {
        canvas.drawRect(
          Offset((treadle.toDouble()-1)*baseSize, y) &
          Size(baseSize.toDouble(), baseSize.toDouble()),
          paint
        );
      }
      if (thread?['colour'] != null) {
        colour = thread!['colour'];
      }
      if (colour != null) {
        canvas.drawRect(
          Offset(size.width - baseSize, y) &
          Size(baseSize.toDouble(), baseSize.toDouble()),
          Paint()
            ..color = Util.rgb(colour)
        );
      }
    }
  }
  @override
  bool shouldRepaint(CustomPainter oldDelegate) {
    return false;
  }
}
