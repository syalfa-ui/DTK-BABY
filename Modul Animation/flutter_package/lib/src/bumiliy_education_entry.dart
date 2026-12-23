import 'package:flutter/material.dart';

import 'data/education_repository.dart';
import 'host/education_host.dart';
import 'services/progress_service.dart';
import 'widgets/education_center_page.dart';

/// Public entry point of the Education module.
///
/// ```dart
/// Navigator.of(context).push(BumiliyEducation.route());            // full page
/// BumiliyEducation.center(showAppBar: false)                       // as a tab body
/// MaterialApp(routes: {...BumiliyEducation.routes()})              // named route
/// ```
class BumiliyEducation {
  BumiliyEducation._();

  static const String packageName = 'bumiliy_education';
  static const String routeName = '/bumiliy-education';

  /// The Education Center wrapped in its scope. [host] adapts theme, navigation
  /// and the research-participant flag; defaults keep the host app untouched.
  static Widget center({
    EducationHost? host,
    String? initialModule,
    bool showAppBar = true,
    EducationRepository? repository,
    EducationProgress? progress,
  }) {
    return BumiliyEducationScope(
      host: host,
      repository: repository,
      progress: progress,
      child: EducationCenterPage(initialModule: initialModule, showAppBar: showAppBar),
    );
  }

  static Route<void> route({EducationHost? host, String? initialModule}) => MaterialPageRoute<void>(
        settings: const RouteSettings(name: routeName),
        builder: (_) => center(host: host, initialModule: initialModule),
      );

  static Map<String, WidgetBuilder> routes({EducationHost? host}) => <String, WidgetBuilder>{
        routeName: (_) => center(host: host),
      };
}
