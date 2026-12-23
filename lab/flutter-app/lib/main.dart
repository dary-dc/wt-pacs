// The visit of docs/native/evidence/flutter-app.md §The visit: the Rust library plans, fetches, checks and paints; Dart
// asks by index, hands each painted frame to the native texture and writes the rows to the app's files for the runner.
import 'dart:async';
import 'dart:convert';
import 'dart:io';

import 'package:flutter/services.dart';
import 'package:flutter/widgets.dart';

import 'core.dart' as core;

// Device pixels painted, 1:1 with the frame's samples, so the paint compares with the reference to the code.
const side = 960;
// Device pixels kept clear above the view, below the system's status bar, so the screenshot shows the view alone.
const clear = 300;
const steps = 10;
const channel = MethodChannel('frame');

void main() {
  WidgetsFlutterBinding.ensureInitialized();
  runApp(const VisitApp());
}

class VisitApp extends StatefulWidget {
  const VisitApp({super.key});

  @override
  State<VisitApp> createState() => _VisitAppState();
}

class _VisitAppState extends State<VisitApp> {
  final _view = GlobalKey();
  int? _texture;

  @override
  void initState() {
    super.initState();
    _start();
  }

  Future<void> _start() async {
    final launch = (await channel.invokeMapMethod<String, dynamic>('launch', {'side': side}))!;
    setState(() => _texture = launch['texture'] as int);
    await WidgetsBinding.instance.endOfFrame;
    await Visit(launch['visit'] as String, launch['files'] as String, _view).run();
  }

  @override
  Widget build(BuildContext context) {
    final dpr = MediaQuery.devicePixelRatioOf(context);
    final texture = _texture;
    return ColoredBox(
      color: const Color(0xFF000000),
      child: Align(
        alignment: Alignment.topLeft,
        child: Padding(
          padding: EdgeInsets.only(top: clear / dpr),
          child: SizedBox(
            key: _view,
            width: side / dpr,
            height: side / dpr,
            child: texture == null ? null : Texture(textureId: texture, filterQuality: FilterQuality.none),
          ),
        ),
      ),
    );
  }
}

class Visit {
  Visit(this.kind, this.files, this.view);
  final String kind;
  final String files;
  final GlobalKey view;
  final clock = Stopwatch();
  final canvas = core.Canvas(side);
  final held = <int, bool>{};
  final networks = <Map<String, dynamic>>[];
  late final Map<String, dynamic> rows;
  var open = true;

  double now() => clock.elapsedMicroseconds / 1000;

  void step(String name, [Map<String, dynamic> extra = const {}]) => rows['steps'].add({'name': name, 'at': now(), ...extra});

  Future<void> until(String what, bool Function() test, Duration within) async {
    final start = now();
    while (!test()) {
      if (now() - start > within.inMilliseconds) throw StateError('$what: not within ${within.inSeconds} s');
      await Future<void>.delayed(const Duration(milliseconds: 20));
    }
  }

  /// The Rust library's events, polled without blocking: the UI isolate runs on the platform thread.
  Future<void> pump() async {
    while (open) {
      for (final e in core.events().cast<Map<String, dynamic>>()) {
        if (e['frame'] == null) {
          rows['native'].add(e);
          if (e['network'] != null) networks.add(e);
          continue;
        }
        if (!(rows['native'] as List).any((x) => x['collectThread'] != null)) rows['native'].add({'collectThread': e['thread']});
        held[e['frame'] as int] = e['exact'] == true;
      }
      await Future<void>.delayed(const Duration(milliseconds: 20));
    }
  }

  /// Frame `i` shown: asked, awaited, painted by the Rust library and handed to the texture.
  Future<void> display(int i, Map<int, String> keep, {bool alone = false}) async {
    core.show(i, alone: alone);
    await until('frame $i', () => held.containsKey(i), const Duration(seconds: 120));
    final name = keep[i];
    final r = canvas.paint(i, name == null ? '' : '$files/$name.samples');
    final shown = await channel.invokeMapMethod<String, dynamic>('present', {'rgba': canvas.rgba});
    if (name != null) await File('$files/$name.rgba').writeAsBytes(canvas.rgba, flush: true);
    rows['paints'].add({'i': i, 'ms': r['ms'], 'thread': r['thread'], 'main': r['main'], 'renderer': r['renderer'], 'presentThread': shown?['thread'],
      if (name != null) 'display': r['display']});
    rows['shown'].add({'i': i, 'exact': held[i], 'at': now()});
  }

  Future<void> save() => File('$files/$kind.json').writeAsString(jsonEncode(rows), flush: true);

  Future<void> run() async {
    final visit = jsonDecode(await rootBundle.loadString('visit.json')) as Map<String, dynamic>;
    final meta = visit['metadata'] as Map<String, dynamic>;
    final n = meta['frameCount'] as int;
    final mid = n ~/ 2;
    final dpr = WidgetsBinding.instance.platformDispatcher.views.first.devicePixelRatio;
    rows = {'kind': kind, 'missing': [], 'n': n, 'dpr': dpr, 'side': side, 'steps': [], 'shown': [], 'native': [], 'paints': [], 'errors': []};
    final keep = {0: 'first', mid: 'jump', (mid + steps) % n: 'scroll'};
    channel.setMethodCallHandler((call) async {
      if (call.method == 'network') core.networkChanged();
    });
    Future<void>? pumping;
    try {
      clock.start();
      step('open');
      core.open(visit['url'] as String, visit['cert'] as String, jsonEncode(meta));
      pumping = pump();
      // The change visit asks frame 0 alone, then the rest once the runner has taken Wi-Fi away.
      await display(0, keep, alone: kind == 'change');
      step('first', {'exact': held[0]});
      await save();
      if (kind == 'change') {
        await File('$files/ready-change.json').writeAsString('{}', flush: true);
        await until("the runner's go", () => File('$files/go').existsSync(), const Duration(seconds: 120));
        step('go');
        core.show(0);
      }
      await until('fill', () => held.length == n, const Duration(seconds: 600));
      final exact = held.values.where((e) => e).length;
      step('fill', {'fillMs': now(), 'seen': {'exact': exact, 'inexact': held.length - exact}});
      if (kind == 'change') {
        await until('both changes', () => networks.length >= 2, const Duration(seconds: 120))
            .catchError((Object e) => rows['errors'].add({'scope': 'change', 'reason': '$e'}));
      }
      await display(mid, keep);
      step('jump', {'i': mid, 'lastShown': rows['shown'].last});
      for (var k = 1; k <= steps; k++) {
        await display((mid + k) % n, keep);
      }
      step('scroll', {'i': (mid + steps) % n, 'lastShown': rows['shown'].last});
      final box = view.currentContext!.findRenderObject() as RenderBox;
      final at = box.localToGlobal(Offset.zero) * dpr;
      rows['view'] = {'x': at.dx.round(), 'y': at.dy.round(), 'width': (box.size.width * dpr).round(), 'height': (box.size.height * dpr).round()};
    } catch (e) {
      rows['errors'].add({'scope': 'visit', 'reason': '$e'});
    }
    open = false;
    await pumping?.catchError((Object e) => rows['errors'].add({'scope': 'events', 'reason': '$e'}));
    rows['done'] = now();
    await save();
    await File('$files/done-$kind.json').writeAsString('{}', flush: true);
  }
}
