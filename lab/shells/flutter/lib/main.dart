import 'package:flutter/foundation.dart';
import 'package:flutter/widgets.dart';

/// The whole screen is the platform view `viewer`, the system's web view made natively: docs/app/evidence/shell-flutter.md §6.
void main() => runApp(
  Directionality(
    textDirection: TextDirection.ltr,
    child: defaultTargetPlatform == TargetPlatform.iOS
        ? const UiKitView(viewType: 'viewer')
        : const AndroidView(viewType: 'viewer'),
  ),
);
