// The viewer's page in WebF, no web view: docs/app/evidence/webf-runs-the-page.md §5. Each page in turn, its console,
// its errors and a picture written to the app's files; a finger drag on the probe's slider and pad given by Dart.
import 'dart:convert';
import 'dart:io';
import 'dart:ui' as ui;

import 'package:flutter/gestures.dart';
import 'package:flutter/material.dart';
import 'package:flutter/rendering.dart';
import 'package:path_provider/path_provider.dart';
import 'package:webf/webf.dart';

final host = Platform.isAndroid ? '10.0.2.2' : '127.0.0.1';
const bodyText = 'console.log("TEXT " + JSON.stringify(document.body.textContent.replace(/\\s+/g, " ").trim().slice(0, 600)))';
const dialling = 'series=dbts_a1&port=4433&n=96&size=512x512&bits=12&lossy=8.4.6&fp=0123456789abcdef';

class Page {
  const Page(this.name, this.url, this.seconds, {this.drags = false});
  final String name, url;
  final int seconds;
  final bool drags;
}

List<Page> pages() {
  final probe = 'probe/probe.html?host=$host&ws=8001';
  return [
    for (final (origin, base) in [('assets', 'assets:///'), ('http', 'http://$host:8000/')]) ...[
      Page('probe-$origin', '$base$probe', 16, drags: true),
      Page('viewer-$origin', '${base}client/viewer/index.html', 15),
      Page('viewer-dial-$origin', '${base}client/viewer/index.html?$dialling', 15),
      Page('list-$origin', '${base}client/viewer/list.html', 12),
    ],
  ];
}

late final Directory out;
late final IOSink log;
final clock = Stopwatch()..start();

void row(String page, String kind, Object? text, [int? level]) {
  log.writeln(jsonEncode({'page': page, 'ms': clock.elapsedMilliseconds, 'kind': kind, 'level': level, 'text': '$text'}));
}

class FlutterBox extends WidgetElement {
  FlutterBox(super.context);

  @override
  WebFWidgetElementState createState() => _FlutterBoxState(this);
}

class _FlutterBoxState extends WebFWidgetElementState {
  _FlutterBoxState(super.widgetElement);

  @override
  Widget build(BuildContext context) =>
      const ColoredBox(color: Color(0xff00c060), child: Center(child: Text('flutter', textDirection: TextDirection.ltr)));
}

Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();
  out = Directory('${(Platform.isAndroid ? await getExternalStorageDirectory() : await getApplicationDocumentsDirectory())!.path}/trial');
  if (out.existsSync()) out.deleteSync(recursive: true);
  out.createSync(recursive: true);
  log = File('${out.path}/log.jsonl').openWrite();
  WebF.defineCustomElement('flutter-box', (context) => FlutterBox(context));
  WebFControllerManager.instance.initialize(WebFControllerManagerConfig(maxAliveInstances: 1, maxAttachedInstances: 1, enableDevTools: false));
  runApp(const MaterialApp(debugShowCheckedModeBanner: false, home: Trial()));
}

class Trial extends StatefulWidget {
  const Trial({super.key});

  @override
  State<Trial> createState() => _TrialState();
}

class _TrialState extends State<Trial> {
  final picture = GlobalKey();
  Page? page;
  WebFController? shown;

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) => run());
  }

  Future<void> run() async {
    for (final p in pages()) {
      row(p.name, 'open', p.url);
      setState(() => page = p);
      if (p.drags) {
        await Future.delayed(const Duration(seconds: 4));
        await drag(p.name, 'slider', const Offset(40, 220), const Offset(300, 220));
        await Future.delayed(const Duration(seconds: 1));
        await drag(p.name, 'pad', const Offset(60, 400), const Offset(280, 400));
        await Future.delayed(const Duration(seconds: 1));
        await drag(p.name, 'area', const Offset(60, 660), const Offset(280, 660));
        await log.flush();
        await Future.delayed(Duration(seconds: p.seconds - 6));
      } else {
        await Future.delayed(Duration(seconds: p.seconds));
      }
      await shown?.view.evaluateJavaScripts(bodyText);
      await Future.delayed(const Duration(milliseconds: 500));
      await snapshot(p.name);
      if (!mounted) return;
      final view = MediaQuery.of(context);
      row(p.name, 'device', {'size': '${view.size}', 'viewPadding.top': view.viewPadding.top, 'dpr': view.devicePixelRatio});
    }
    row('app', 'done', pages().length);
    await log.flush();
    File('${out.path}/done').writeAsStringSync('done');
  }

  Future<void> drag(String name, String what, Offset from, Offset to) async {
    final pointer = what.hashCode & 0xffff;
    final binding = GestureBinding.instance;
    row(name, 'drag', '$what $from -> $to');
    binding.handlePointerEvent(PointerDownEvent(pointer: pointer, kind: PointerDeviceKind.touch, position: from));
    const steps = 12.0;
    for (var i = 1; i <= steps; i++) {
      await Future.delayed(const Duration(milliseconds: 16));
      final at = Offset.lerp(from, to, i / steps)!;
      binding.handlePointerEvent(PointerMoveEvent(pointer: pointer, kind: PointerDeviceKind.touch, position: at, delta: (to - from) / steps));
    }
    binding.handlePointerEvent(PointerUpEvent(pointer: pointer, kind: PointerDeviceKind.touch, position: to));
  }

  Future<void> snapshot(String name) async {
    try {
      final boundary = picture.currentContext!.findRenderObject()! as RenderRepaintBoundary;
      final image = await boundary.toImage(pixelRatio: 1);
      final png = await image.toByteData(format: ui.ImageByteFormat.png);
      File('${out.path}/$name.png').writeAsBytesSync(png!.buffer.asUint8List());
    } catch (e) {
      row(name, 'snapshot', e);
    }
  }

  @override
  Widget build(BuildContext context) {
    final p = page;
    return Scaffold(
      backgroundColor: Colors.black,
      body: RepaintBoundary(
        key: picture,
        child: p == null
            ? const SizedBox.expand()
            : WebF.fromControllerName(
                key: ValueKey(p.name),
                controllerName: p.name,
                bundle: WebFBundle.fromUrl(p.url),
                createController: () => WebFController(
                  onJSError: (message) => row(p.name, 'error', message),
                  onLoad: (_) => row(p.name, 'load', 'onLoad'),
                  onLoadError: (error, _) => row(p.name, 'loadError', error),
                ),
                setup: (controller) {
                  shown = controller;
                  controller.onJSLog = (level, message) => row(p.name, 'log', message, level);
                },
              ),
      ),
    );
  }
}
