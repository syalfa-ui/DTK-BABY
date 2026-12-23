import 'json_utils.dart';

/// Whether an item may be shown. Blocked items (protocol-gated) are never shown;
/// pending items (video not rendered yet) are hidden until their files are added;
/// research-only items are shown only to participants that the host app marks as such.
enum Availability { available, researchOnly, pending, blocked }

Availability parseAvailability(String s) {
  switch (s) {
    case 'available':
      return Availability.available;
    case 'research_only':
      return Availability.researchOnly;
    case 'pending':
      return Availability.pending;
    default:
      return Availability.blocked;
  }
}

class EducationModule {
  const EducationModule({required this.id, required this.title, required this.subtitle});

  factory EducationModule.fromJson(Json j) =>
      EducationModule(id: jStr(j, 'id'), title: jStr(j, 'title'), subtitle: jStr(j, 'subtitle'));

  final String id;
  final String title;
  final String subtitle;
}

class ArticleEntry {
  const ArticleEntry({
    required this.id,
    required this.moduleIds,
    required this.title,
    required this.question,
    required this.deck,
    required this.readMinutes,
    required this.availability,
    required this.contentStatus,
    required this.audioStatus,
    required this.file,
    required this.thumbnail,
    required this.pairedVideoIds,
    required this.narrationId,
    required this.reviewStatus,
    this.publicationStatus = '',
  });

  factory ArticleEntry.fromJson(Json j) => ArticleEntry(
        id: jStr(j, 'id'),
        moduleIds: jStrList(j, 'module_ids'),
        title: jStr(j, 'title'),
        question: jStr(j, 'question'),
        deck: jStr(j, 'deck'),
        readMinutes: jInt(j, 'read_minutes', 3),
        availability: parseAvailability(jStr(j, 'availability')),
        contentStatus: jStr(j, 'content_status'),
        audioStatus: jStr(j, 'audio_status'),
        file: jStrOrNull(j, 'file'),
        thumbnail: jStrOrNull(j, 'thumbnail'),
        pairedVideoIds: jStrList(j, 'paired_video_ids'),
        narrationId: jStrOrNull(j, 'narration_id'),
        reviewStatus: jStr(j, 'review_status'),
        publicationStatus: jStr(j, 'publication_status'),
      );

  final String id;
  final List<String> moduleIds;
  final String title;
  final String question;
  final String deck;
  final int readMinutes;
  final Availability availability;

  /// CONTENT_READY or BLOCKED. Internal; never shown as a label in the UI.
  final String contentStatus;

  /// AUDIO_READY or NONE. Internal.
  final String audioStatus;

  /// Internal clinical review status. Never shown on the article page.
  final String reviewStatus;
  final String? file;
  final String? thumbnail;
  final List<String> pairedVideoIds;
  final String? narrationId;

  /// Internal publication status (e.g. RESTRICTED_PROTOCOL_GATED). Not shown as a label.
  final String publicationStatus;
}

class VideoEntry {
  const VideoEntry({
    required this.id,
    required this.moduleIds,
    required this.title,
    required this.articleIds,
    required this.availability,
    required this.videoStatus,
    required this.durationMs,
    required this.metaFile,
    required this.poster,
    required this.reviewStatus,
    this.publicationStatus = '',
  });

  factory VideoEntry.fromJson(Json j) => VideoEntry(
        id: jStr(j, 'id'),
        moduleIds: jStrList(j, 'module_ids'),
        title: jStr(j, 'title'),
        articleIds: jStrList(j, 'article_ids'),
        availability: parseAvailability(jStr(j, 'availability')),
        videoStatus: jStr(j, 'video_status'),
        durationMs: jInt(j, 'duration_ms'),
        metaFile: jStrOrNull(j, 'meta_file'),
        poster: jStrOrNull(j, 'poster'),
        reviewStatus: jStr(j, 'review_status'),
        publicationStatus: jStr(j, 'publication_status'),
      );

  final String id;
  final List<String> moduleIds;
  final String title;
  final List<String> articleIds;
  final Availability availability;

  /// VIDEO_READY or BLOCKED. Internal.
  final String videoStatus;
  final int durationMs;
  final String? metaFile;
  final String? poster;
  final String reviewStatus;

  /// Internal publication status. Not shown as a label.
  final String publicationStatus;
}

class GreetingSet {
  const GreetingSet(this.byPeriod);

  factory GreetingSet.fromJson(Json j) => GreetingSet(j.map((k, v) => MapEntry(k, v.toString())));

  /// Keys: pagi, siang, sore, malam. Values: narration ids (e.g. GREET-PAGI).
  final Map<String, String> byPeriod;
}

class EducationCatalog {
  const EducationCatalog({
    required this.schema,
    required this.modules,
    required this.articles,
    required this.videos,
    required this.greetings,
  });

  factory EducationCatalog.fromJson(Json j) => EducationCatalog(
        schema: jStr(j, 'schema'),
        modules: jObjList(j, 'modules').map(EducationModule.fromJson).toList(growable: false),
        articles: jObjList(j, 'articles').map(ArticleEntry.fromJson).toList(growable: false),
        videos: jObjList(j, 'videos').map(VideoEntry.fromJson).toList(growable: false),
        greetings: GreetingSet.fromJson(jObj(j, 'greetings')),
      );

  final String schema;
  final List<EducationModule> modules;
  final List<ArticleEntry> articles;
  final List<VideoEntry> videos;
  final GreetingSet greetings;

  /// Available items are shown to everyone; research-only items to research participants;
  /// blocked (protocol-gated) items only in the host's clinical review mode. Pending items never.
  static bool _visible(Availability a, bool researchParticipant, bool reviewMode) =>
      a == Availability.available ||
      (a == Availability.researchOnly && (researchParticipant || reviewMode)) ||
      (a == Availability.blocked && reviewMode);

  List<ArticleEntry> visibleArticles(String moduleId, {required bool researchParticipant, bool reviewMode = false}) => articles
      .where((a) => a.moduleIds.contains(moduleId) && _visible(a.availability, researchParticipant, reviewMode) && a.file != null)
      .toList(growable: false);

  List<VideoEntry> visibleVideos(String moduleId, {required bool researchParticipant, bool reviewMode = false}) => videos
      .where((v) => v.moduleIds.contains(moduleId) && _visible(v.availability, researchParticipant, reviewMode) && v.metaFile != null)
      .toList(growable: false);

  ArticleEntry? article(String id) {
    for (final a in articles) {
      if (a.id == id) return a;
    }
    return null;
  }

  VideoEntry? video(String id) {
    for (final v in videos) {
      if (v.id == id) return v;
    }
    return null;
  }

  bool isVisibleArticle(String id, {required bool researchParticipant, bool reviewMode = false}) {
    final a = article(id);
    return a != null && a.file != null && _visible(a.availability, researchParticipant, reviewMode);
  }

  bool isVisibleVideo(String id, {required bool researchParticipant, bool reviewMode = false}) {
    final v = video(id);
    return v != null && v.metaFile != null && _visible(v.availability, researchParticipant, reviewMode);
  }
}
