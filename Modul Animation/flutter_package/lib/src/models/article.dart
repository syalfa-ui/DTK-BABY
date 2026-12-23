import 'json_utils.dart';

/// One block of an editorial article page.
sealed class ArticleBlock {
  const ArticleBlock();

  static ArticleBlock? fromJson(Json j) {
    switch (jStr(j, 'type')) {
      case 'lead':
        return LeadBlock(jStr(j, 'text'));
      case 'heading':
        return HeadingBlock(jStr(j, 'text'), jInt(j, 'level', 2));
      case 'paragraph':
        return ParagraphBlock(jStr(j, 'text'));
      case 'callout':
        return CalloutBlock(jStr(j, 'text'), jStrOrNull(j, 'title'));
      case 'list':
        return ListBlock(jStrList(j, 'items'), jStrOrNull(j, 'title'));
      case 'checklist':
        return ChecklistBlock(jStrList(j, 'items'), jStrOrNull(j, 'title') ?? 'Daftar periksa');
      case 'figure':
        final f = jStrOrNull(j, 'file');
        if (f == null) return null;
        return FigureBlock(f, jStr(j, 'alt'), jStr(j, 'caption'), jStr(j, 'credit'));
      case 'interactive':
        return InteractiveBlock(jStr(j, 'widget'));
      default:
        return null;
    }
  }
}

class LeadBlock extends ArticleBlock {
  const LeadBlock(this.text);
  final String text;
}

class HeadingBlock extends ArticleBlock {
  const HeadingBlock(this.text, this.level);
  final String text;
  final int level;
}

class ParagraphBlock extends ArticleBlock {
  const ParagraphBlock(this.text);
  final String text;
}

class CalloutBlock extends ArticleBlock {
  const CalloutBlock(this.text, this.title);
  final String text;
  final String? title;
}

class ListBlock extends ArticleBlock {
  const ListBlock(this.items, this.title);
  final List<String> items;
  final String? title;
}

class ChecklistBlock extends ArticleBlock {
  const ChecklistBlock(this.items, this.title);
  final List<String> items;
  final String title;
}

class FigureBlock extends ArticleBlock {
  const FigureBlock(this.file, this.alt, this.caption, this.credit);
  final String file;
  final String alt;
  final String caption;
  final String credit;
}

/// A module widget placed inside an article (jaundice timeline, body map).
class InteractiveBlock extends ArticleBlock {
  const InteractiveBlock(this.widget);
  final String widget;
}

class GlossaryTerm {
  const GlossaryTerm({required this.term, required this.definition, required this.id});

  /// Reads both article glossary items (term, definition, glossary_id) and
  /// GLS-01 entries (term, plain_definition, term_id).
  factory GlossaryTerm.fromJson(Json j) => GlossaryTerm(
        term: jStr(j, 'term'),
        definition: jStr(j, 'definition', jStr(j, 'plain_definition')),
        id: jStr(j, 'glossary_id', jStr(j, 'term_id', jStr(j, 'id'))),
      );

  final String term;
  final String definition;
  final String id;
}

class SourceReference {
  const SourceReference({required this.id, required this.author, required this.title, required this.year, required this.url});

  factory SourceReference.fromJson(Json j) => SourceReference(
        id: jStr(j, 'id'),
        author: jStr(j, 'author'),
        title: jStr(j, 'title'),
        year: jStr(j, 'year'),
        url: jStr(j, 'url'),
      );

  final String id;
  final String author;
  final String title;
  final String year;
  final String url;
}

class ImageRef {
  const ImageRef({required this.file, required this.credit});

  static ImageRef? fromJson(Json j) {
    final f = jStrOrNull(j, 'file');
    return f == null ? null : ImageRef(file: f, credit: jStr(j, 'credit'));
  }

  final String file;
  final String credit;
}

class Article {
  const Article({
    required this.id,
    required this.title,
    required this.question,
    required this.deck,
    required this.readMinutes,
    required this.hero,
    required this.blocks,
    required this.glossary,
    required this.references,
    required this.related,
    required this.narrationId,
    required this.reviewStatus,
  });

  factory Article.fromJson(Json j) {
    final audio = jObj(j, 'audio');
    return Article(
      id: jStr(j, 'article_id'),
      title: jStr(j, 'title'),
      question: jStr(j, 'alt_title'),
      deck: jStr(j, 'deck'),
      readMinutes: jInt(j, 'read_minutes', 3),
      hero: ImageRef.fromJson(jObj(j, 'hero')),
      blocks: jObjList(j, 'content_blocks').map(ArticleBlock.fromJson).whereType<ArticleBlock>().toList(growable: false),
      glossary: jObjList(j, 'glossary_terms').map(GlossaryTerm.fromJson).toList(growable: false),
      references: jObjList(j, 'references').map(SourceReference.fromJson).toList(growable: false),
      related: jStrList(j, 'related'),
      narrationId: jStr(audio, 'mode') == 'narration' ? jStrOrNull(audio, 'narration_id') : null,
      reviewStatus: jStr(j, 'review_status'),
    );
  }

  final String id;
  final String title;
  final String question;
  final String deck;
  final int readMinutes;
  final ImageRef? hero;
  final List<ArticleBlock> blocks;
  final List<GlossaryTerm> glossary;
  final List<SourceReference> references;
  final List<String> related;
  final String? narrationId;

  /// Internal metadata only; the article page never displays it.
  final String reviewStatus;
}
