/// Small, tolerant JSON readers used by the content models.
typedef Json = Map<String, dynamic>;

String jStr(Json j, String key, [String fallback = '']) {
  final v = j[key];
  if (v == null) return fallback;
  return v is String ? v : v.toString();
}

String? jStrOrNull(Json j, String key) {
  final v = j[key];
  if (v == null) return null;
  final s = v is String ? v : v.toString();
  return s.isEmpty ? null : s;
}

int jInt(Json j, String key, [int fallback = 0]) {
  final v = j[key];
  if (v is int) return v;
  if (v is num) return v.round();
  if (v is String) return int.tryParse(v) ?? fallback;
  return fallback;
}

bool jBool(Json j, String key, [bool fallback = false]) {
  final v = j[key];
  return v is bool ? v : fallback;
}

List<String> jStrList(Json j, String key) {
  final v = j[key];
  if (v is! List) return const <String>[];
  return v.map((e) => e.toString()).toList(growable: false);
}

List<Json> jObjList(Json j, String key) {
  final v = j[key];
  if (v is! List) return const <Json>[];
  return v.whereType<Map>().map((e) => Map<String, dynamic>.from(e)).toList(growable: false);
}

Json jObj(Json j, String key) {
  final v = j[key];
  return v is Map ? Map<String, dynamic>.from(v) : <String, dynamic>{};
}
