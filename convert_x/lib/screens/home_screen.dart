import 'package:material_ui/material_ui.dart';

import '../models/conversion_category.dart';
import '../utils/app_theme.dart';
import '../widgets/category_card.dart';
import 'converter_screen.dart';

class HomeScreen extends StatelessWidget {
  const HomeScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: AppColors.background,
      body: SafeArea(
        child: LayoutBuilder(
          builder: (BuildContext context, BoxConstraints constraints) {
            final bool isWide = constraints.maxWidth >= 768;
            final double horizontalPadding = constraints.maxWidth < 400
                ? 16
                : 24;

            return SingleChildScrollView(
              padding: EdgeInsets.symmetric(
                horizontal: horizontalPadding,
                vertical: 24,
              ),
              child: Center(
                child: ConstrainedBox(
                  constraints: const BoxConstraints(maxWidth: 1100),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.stretch,
                    children: <Widget>[
                      _buildHeader(),
                      const SizedBox(height: 12),
                      const Text(
                        'Convert anything, instantly.',
                        style: TextStyle(
                          color: AppColors.text,
                          fontSize: 26,
                          fontWeight: FontWeight.w800,
                        ),
                      ),
                      const SizedBox(height: 6),
                      const Text(
                        'Choose a category to convert between units with live, '
                        'accurate results.',
                        style: TextStyle(
                          color: AppColors.mutedText,
                          fontSize: 14,
                        ),
                      ),
                      const SizedBox(height: 24),
                      if (isWide)
                        Row(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: <Widget>[
                            Expanded(
                              child: CategoryCard(
                                category: ConversionCategory.length,
                                onTap: () =>
                                    _open(context, ConversionCategory.length),
                              ),
                            ),
                            const SizedBox(width: 16),
                            Expanded(
                              child: CategoryCard(
                                category: ConversionCategory.weight,
                                onTap: () =>
                                    _open(context, ConversionCategory.weight),
                              ),
                            ),
                            const SizedBox(width: 16),
                            Expanded(
                              child: CategoryCard(
                                category: ConversionCategory.temperature,
                                onTap: () => _open(
                                  context,
                                  ConversionCategory.temperature,
                                ),
                              ),
                            ),
                          ],
                        )
                      else
                        Column(
                          crossAxisAlignment: CrossAxisAlignment.stretch,
                          children: <Widget>[
                            CategoryCard(
                              category: ConversionCategory.length,
                              onTap: () =>
                                  _open(context, ConversionCategory.length),
                            ),
                            const SizedBox(height: 12),
                            CategoryCard(
                              category: ConversionCategory.weight,
                              onTap: () =>
                                  _open(context, ConversionCategory.weight),
                            ),
                            const SizedBox(height: 12),
                            CategoryCard(
                              category: ConversionCategory.temperature,
                              onTap: () => _open(
                                context,
                                ConversionCategory.temperature,
                              ),
                            ),
                          ],
                        ),
                      const SizedBox(height: 24),
                      const Text(
                        'ConvertX keeps conversions accurate and easy to read.',
                        textAlign: TextAlign.center,
                        style: TextStyle(
                          color: AppColors.fadedText,
                          fontSize: 11,
                        ),
                      ),
                    ],
                  ),
                ),
              ),
            );
          },
        ),
      ),
    );
  }

  void _open(BuildContext context, ConversionCategory category) {
    Navigator.push(
      context,
      MaterialPageRoute<void>(
        builder: (BuildContext context) => ConverterScreen(category: category),
      ),
    );
  }

  Widget _buildHeader() {
    return Row(
      children: <Widget>[
        Container(
          width: 46,
          height: 46,
          decoration: BoxDecoration(
            color: AppColors.secondarySurface,
            borderRadius: BorderRadius.circular(14),
            border: Border.all(color: AppColors.accentBorder),
          ),
          child: const Icon(
            Icons.swap_horiz,
            color: AppColors.accent,
            size: 24,
          ),
        ),
        const SizedBox(width: 12),
        const Expanded(
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: <Widget>[
              Text(
                'ConvertX',
                style: TextStyle(
                  color: AppColors.text,
                  fontSize: 22,
                  fontWeight: FontWeight.w800,
                  letterSpacing: 0.3,
                ),
              ),
              SizedBox(height: 2),
              Text(
                'Unit converter',
                style: TextStyle(color: AppColors.mutedText, fontSize: 12),
              ),
            ],
          ),
        ),
      ],
    );
  }
}
