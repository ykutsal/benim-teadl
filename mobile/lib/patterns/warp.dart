import 'package:flutter/material.dart';
import '../util.dart';

class WarpPainter extends CustomPainter {
  final Map<String,dynamic> pattern;
  final double baseSize;

  @override
  WarpPainter(this.baseSize, this.pattern);

  @override
  void paint(Canvas canvas, Size size) {
    var warp = pattern['warp'];

    var paint = Paint()
      ..color = Colors.black
      ..strokeWidth = 0.5;

    // Draw grid
    for (double i = size.width; i >= 0; i -= baseSize) {
      canvas.drawLine(Offset(i.toDouble(), size.height), Offset(i.toDouble(), 0), paint);
    }
  for (double y = 0; y <= size.height; y += baseSize) {
      canvas.drawLine(Offset(0, y.toDouble()), Offset(size.width, y.toDouble()), paint);
    }

    // Draw threads
    for (var i = 0; i < warp['threading'].length; i++) {
      var thread = warp['threading'][i];
      int? shaft = thread?['shaft'];
      String? colour = warp['defaultColour'];
      double x = size.width - (i+1)*baseSize;
      if (shaft != null) {
        if (shaft > 0) {
          canvas.drawRect(
            Offset(x, size.height - shaft*baseSize) &
            Size(baseSize.toDouble(), baseSize.toDouble()),
            paint
          );
        }
        
      }
      if (thread?['colour'] != null) {
        colour = thread!['colour'];
      }
      if (colour != null) {
        canvas.drawRect(
          Offset(x, 0) &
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
