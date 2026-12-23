import 'package:flutter/material.dart';

import '../data/education_repository.dart';
import '../services/progress_service.dart';

/// Colours the module borrows from the host app. [EducationPalette.fromTheme]
/// reads them from the host's [ThemeData]; the defaults are the DTK-BABY palette.
@immutable
class EducationPalette {
  const EducationPalette({
    this.primary = const Color(0xFFD94F83),
    this.background = const Color(0xFFFFF5F7),
    this.surface = const Color(0xFFFFFFFF),
    this.text = const Color(0xFF542137),
    this.soft = const Color(0xFFF8DCE7),
    this.secondary = const Color(0xFFEBA8C2),
    this.purple = const Color(0xFFA99BD8),
    this.green = const Color(0xFFB8DDB8),
    this.success = const Color(0xFF2F8A57),
    this.danger = const Color(0xFFC8384A),
  });

  factory EducationPalette.fromTheme(ThemeData theme) {
    final cs = theme.colorScheme;
    const d = EducationPalette();
    return EducationPalette(
      primary: cs.primary,
      background: theme.scaffoldBackgroundColor,
      surface: cs.surface,
      text: theme.textTheme.bodyMedium?.color ?? d.text,
      soft: d.soft,
      secondary: d.secondary,
      purple: d.purple,
      green: d.green,
      success: d.success,
      danger: d.danger,
    );
  }

  final Color primary;
  final Color background;
  final Color surface;
  final Color text;
  final Color soft;
  final Color secondary;
  final Color purple;
  final Color green;
  final Color success;
  final Color danger;
}

/// What the Education module needs from the host app. The host passes one
/// implementation (or uses [DefaultEducationHost]); the module never touches
/// the host's routing, screening, profile or history code directly.
abstract class EducationHost {
  const EducationHost();

  /// Theme adapter. Default: colours read from the host's current theme.
  EducationPalette palette(BuildContext context) => EducationPalette.fromTheme(Theme.of(context));

  /// Name used in greetings. The module default is "Bunda".
  String get parentName => 'Bunda';

  /// Research mode participant flag. Research-only content (ART-B10) is shown
  /// only when this returns true. General users never get research instructions.
  bool get isResearchParticipant => false;

  /// Clinical review mode. When true, protocol-gated (restricted) items are also
  /// listed so that reviewers can check them in the app. Default false: general users
  /// never see restricted items.
  bool get isClinicalReviewMode => false;

  /// Navigation adapter. Override to use the host's own router.
  Future<T?> push<T>(BuildContext context, Widget page, {required String name}) {
    return Navigator.of(context).push<T>(MaterialPageRoute<T>(settings: RouteSettings(name: name), builder: (_) => page));
  }

  /// Called when the user taps "Cari pertolongan" on a safety card. The default
  /// shows the module's own help sheet; a host may open its own emergency page.
  void openHelp(BuildContext context) {}
}

class DefaultEducationHost extends EducationHost {
  const DefaultEducationHost();
}

/// Makes the host adapter, the content repository and the progress store
/// available to every page of the module.
class BumiliyEducationScope extends InheritedWidget {
  BumiliyEducationScope({
    super.key,
    EducationHost? host,
    EducationRepository? repository,
    EducationProgress? progress,
    required super.child,
  })  : host = host ?? const DefaultEducationHost(),
        repository = repository ?? EducationRepository.shared,
        progress = progress ?? EducationProgress.shared;

  final EducationHost host;
  final EducationRepository repository;
  final EducationProgress progress;

  static BumiliyEducationScope of(BuildContext context) {
    final s = context.dependOnInheritedWidgetOfExactType<BumiliyEducationScope>();
    assert(s != null, 'Wrap the Education pages in BumiliyEducationScope (BumiliyEducation.center does this).');
    return s!;
  }

  @override
  bool updateShouldNotify(BumiliyEducationScope oldWidget) =>
      host != oldWidget.host || repository != oldWidget.repository || progress != oldWidget.progress;
}

extension EducationContext on BuildContext {
  BumiliyEducationScope get edu => BumiliyEducationScope.of(this);
  EducationPalette get eduPalette => BumiliyEducationScope.of(this).host.palette(this);
}

/// Pushes a module page while keeping the scope (host, repository, progress).
Future<T?> pushEducationPage<T>(BuildContext context, Widget page, {required String name}) {
  final scope = BumiliyEducationScope.of(context);
  return scope.host.push<T>(
    context,
    BumiliyEducationScope(host: scope.host, repository: scope.repository, progress: scope.progress, child: page),
    name: name,
  );
}
