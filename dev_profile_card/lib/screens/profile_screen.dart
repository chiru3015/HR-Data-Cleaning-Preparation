import 'package:material_ui/material_ui.dart';

import '../theme/app_theme.dart';
import '../widgets/contact_tile.dart';
import '../widgets/profile_header.dart';

/// Single screen that presents the DevProfile card on phones and desktops.
class ProfileScreen extends StatelessWidget {
  const ProfileScreen({super.key});

  static const double _desktopBreakpoint = 1000.0;
  static const double _tabletMaxWidth = 520.0;
  static const double _desktopMaxWidth = 1040.0;

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: AppColors.background,
      body: SafeArea(
        child: LayoutBuilder(
          builder: (BuildContext context, BoxConstraints constraints) {
            final double screenWidth = constraints.maxWidth;
            final bool isDesktop = screenWidth >= _desktopBreakpoint;
            final bool isCompact = screenWidth < 360;

            final double horizontalPadding = isCompact
                ? 16.0
                : isDesktop
                ? 32.0
                : 24.0;
            final double verticalPadding = isCompact
                ? 18.0
                : isDesktop
                ? 32.0
                : 26.0;

            // Phones use all available width. Tablets keep the original
            // card width. Desktops grow up to a readable maximum width.
            final double availableWidth = screenWidth - (horizontalPadding * 2);
            final double contentWidth = isDesktop
                ? (availableWidth < _desktopMaxWidth
                      ? availableWidth
                      : _desktopMaxWidth)
                : screenWidth > 560
                ? _tabletMaxWidth
                : availableWidth;

            return SingleChildScrollView(
              padding: EdgeInsets.symmetric(
                horizontal: horizontalPadding,
                vertical: verticalPadding,
              ),
              child: Center(
                child: ConstrainedBox(
                  key: const Key('profile_content'),
                  constraints: BoxConstraints(maxWidth: contentWidth),
                  child: isDesktop
                      ? const _DesktopProfileLayout()
                      : const _CompactProfileLayout(),
                ),
              ),
            );
          },
        ),
      ),
    );
  }
}

/// Phone and tablet layout: identity first, contact cards underneath.
class _CompactProfileLayout extends StatelessWidget {
  const _CompactProfileLayout();

  @override
  Widget build(BuildContext context) {
    return const Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: <Widget>[
        ProfileHeader(),
        SizedBox(height: 26),
        _ContactSection(),
      ],
    );
  }
}

/// Desktop layout: the same widgets arranged in two readable columns.
class _DesktopProfileLayout extends StatelessWidget {
  const _DesktopProfileLayout();

  @override
  Widget build(BuildContext context) {
    return const Row(
      key: Key('desktop_layout'),
      crossAxisAlignment: CrossAxisAlignment.start,
      children: <Widget>[
        Expanded(
          flex: 2,
          child: Padding(
            padding: EdgeInsets.only(right: 16, top: 8),
            child: ProfileHeader(),
          ),
        ),
        Expanded(flex: 3, child: _ContactSection()),
      ],
    );
  }
}

/// Shared contact cards used by both compact and desktop layouts.
class _ContactSection extends StatelessWidget {
  const _ContactSection();

  @override
  Widget build(BuildContext context) {
    return const Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: <Widget>[
        _SectionLabel(label: 'CONTACT INFORMATION'),
        SizedBox(height: 12),
        ContactTile(
          icon: Icons.email_outlined,
          label: 'EMAIL',
          value: 'chiranjeevisai4@gmail.com',
        ),
        SizedBox(height: 10),
        ContactTile(
          icon: Icons.location_on_outlined,
          label: 'LOCATION',
          value: 'Visakhapatnam, India',
        ),
        SizedBox(height: 10),
        ContactTile(
          icon: Icons.code,
          label: 'GITHUB',
          value: 'github.com/chiru3015',
        ),
        SizedBox(height: 10),
        ContactTile(
          icon: Icons.work_outline,
          label: 'LINKEDIN',
          value: 'Uppala Sai Chiranjeevi',
        ),
        SizedBox(height: 24),
        _ProfileFooter(),
      ],
    );
  }
}

class _SectionLabel extends StatelessWidget {
  const _SectionLabel({required this.label});

  final String label;

  @override
  Widget build(BuildContext context) {
    return Row(
      children: <Widget>[
        Container(width: 18, height: 2, color: AppColors.accent),
        const SizedBox(width: 8),
        Text(
          label,
          style: const TextStyle(
            color: AppColors.secondaryText,
            fontSize: 11,
            fontWeight: FontWeight.w700,
            letterSpacing: 1.6,
          ),
        ),
      ],
    );
  }
}

class _ProfileFooter extends StatelessWidget {
  const _ProfileFooter();

  @override
  Widget build(BuildContext context) {
    return Column(
      children: const <Widget>[
        Divider(color: AppColors.surface, height: 1),
        SizedBox(height: 14),
        Text(
          'DevProfile',
          style: TextStyle(
            color: AppColors.secondaryText,
            fontSize: 12,
            fontWeight: FontWeight.w600,
            letterSpacing: 0.5,
          ),
        ),
        SizedBox(height: 3),
        Text(
          'Flutter Profile Card',
          style: TextStyle(color: AppColors.secondaryText, fontSize: 10.5),
        ),
      ],
    );
  }
}
