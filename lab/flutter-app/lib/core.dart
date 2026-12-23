// The Rust library's C calls (lab/flutter-app/core/src/ffi.rs) through dart:ffi; each answers JSON, `{"error": …}` thrown.
import 'dart:convert';
import 'dart:ffi';
import 'dart:io';
import 'dart:typed_data';

import 'package:ffi/ffi.dart';

typedef _Text = Pointer<Utf8>;

final DynamicLibrary _lib = Platform.isAndroid ? DynamicLibrary.open('libflutter_app_core.so') : DynamicLibrary.process();

final _open = _lib.lookupFunction<_Text Function(_Text, _Text, _Text), _Text Function(_Text, _Text, _Text)>('fl_open');
final _show = _lib.lookupFunction<_Text Function(Uint32, Bool), _Text Function(int, bool)>('fl_show');
final _network = _lib.lookupFunction<_Text Function(), _Text Function()>('fl_network_changed');
final _events = _lib.lookupFunction<_Text Function(Uint32), _Text Function(int)>('fl_events');
final _paint = _lib.lookupFunction<_Text Function(Uint32, Uint32, Uint32, Double, Pointer<Uint8>, Size, _Text),
    _Text Function(int, int, int, double, Pointer<Uint8>, int, _Text)>('fl_paint');
final _free = _lib.lookupFunction<Void Function(_Text), void Function(_Text)>('fl_free');

dynamic _answer(_Text p) {
  final text = p.toDartString();
  _free(p);
  final a = jsonDecode(text);
  if (a is Map && a['error'] != null) throw StateError(a['error'] as String);
  return a;
}

void open(String url, String cert, String metadata) => using((arena) =>
    _answer(_open(url.toNativeUtf8(allocator: arena), cert.toNativeUtf8(allocator: arena), metadata.toNativeUtf8(allocator: arena))));

void show(int index, {bool alone = false}) => _answer(_show(index, alone));

void networkChanged() => _answer(_network());

List<dynamic> events() => _answer(_events(0)) as List<dynamic>;

/// One RGBA buffer of `side` × `side` the painter writes into, and Dart reads without a copy.
class Canvas {
  Canvas(this.side) : _rgba = malloc<Uint8>(side * side * 4);
  final int side;
  final Pointer<Uint8> _rgba;

  Uint8List get rgba => _rgba.asTypedList(side * side * 4);

  /// Frame `index` painted 1:1; its samples kept at `samplesPath` when not empty.
  Map<String, dynamic> paint(int index, String samplesPath) => using((arena) =>
      _answer(_paint(index, side, side, 1, _rgba, side * side * 4, samplesPath.toNativeUtf8(allocator: arena))) as Map<String, dynamic>);
}
