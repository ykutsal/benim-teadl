import 'package:flutter/material.dart';
import 'warp.dart';
import 'weft.dart';
import 'tieup.dart';
import 'drawdown.dart';

class Pattern extends StatelessWidget {
  final Map<String,dynamic> pattern;
  final Function? onUpdate;
  final double baseSize = 5;

  @override
  const Pattern(this.pattern, {super.key, this.onUpdate});

  @override
  Widget build(BuildContext context) {
    var warp = pattern['warp'];
    var weft = pattern['weft'];

    double draftWidth = warp['threading']?.length * baseSize + weft['treadles'] * baseSize + baseSize;
    double draftHeight = warp['shafts'] * baseSize + weft['treadling']?.length * baseSize + baseSize;

    double tieupTop = baseSize;
    double tieupRight = baseSize;
    double tieupWidth = weft['treadles'] * baseSize;
    double tieupHeight = warp['shafts'] * baseSize;

    double warpTop = 0;
    double warpRight = weft['treadles'] * baseSize + baseSize * 2;
    double warpWidth = warp['threading']?.length * baseSize;
    double warpHeight = warp['shafts'] * baseSize + baseSize;

    double weftRight = 0;
    double weftTop = warp['shafts'] * baseSize + baseSize * 2;
    double weftWidth = weft['treadles'] * baseSize + baseSize;
    double weftHeight = weft['treadling'].length * baseSize;

    double drawdownTop = warpHeight + baseSize;
    double drawdownRight = weftWidth + baseSize;
    double drawdownWidth = warpWidth;
    double drawdownHeight = weftHeight;

    return  SizedBox(
      width: draftWidth,
      height: draftHeight,
      child: Stack(
        children: [
          Positioned(
            right: tieupRight,
            top: tieupTop,
            child: GestureDetector(
              onTapDown: (details) {
                var tieups = pattern['tieups'];
                double dx = details.localPosition.dx;
                double dy = details.localPosition.dy;
                int tie = (dx / baseSize).toInt();
                int shaft = ((tieupHeight - dy) / baseSize).toInt() + 1;
                if (tieups[tie].contains(shaft)) {
                  tieups[tie].remove(shaft);
                } else {
                  tieups[tie].add(shaft);
                }
                if (onUpdate != null) {
                  onUpdate!({'tieups': tieups});
                }
                // Toggle tieups[tie][shaft]
              },
              child: CustomPaint(
              size: Size(tieupWidth, tieupHeight),
              painter: TieupPainter(baseSize, pattern),
            )),
          ),
          Positioned(
            right: warpRight,
            top: warpTop,
            child: CustomPaint(
              size: Size(warpWidth, warpHeight),
              painter: WarpPainter(baseSize, pattern),
            ),
          ),
          Positioned(
            right: weftRight,
            top: weftTop,
            child: CustomPaint(
              size: Size(weftWidth, weftHeight),
              painter: WeftPainter(baseSize, pattern),
            ),
          ),
          Positioned(
            right: drawdownRight,
            top: drawdownTop,
            child: CustomPaint(
              size: Size(drawdownWidth, drawdownHeight),
              painter: DrawdownPainter(baseSize, pattern),
            ),
          )
        ]
      )
    );
  }
}
