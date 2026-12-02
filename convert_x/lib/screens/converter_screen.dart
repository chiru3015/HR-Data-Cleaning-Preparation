import 'package:material_ui/material_ui.dart';
import 'package:flutter/services.dart';

import '../models/conversion_category.dart';
import '../utils/app_theme.dart';
import '../utils/conversion_logic.dart';
import '../widgets/app_card.dart';
import '../widgets/conversion_result_card.dart';
import '../widgets/unit_dropdown.dart';

class ConverterScreen extends StatefulWidget {
  const ConverterScreen({super.key, required this.category});

  final ConversionCategory category;

  @override
  State<ConverterScreen> createState() => _ConverterScreenState();
}

class _ConverterScreenState extends State<ConverterScreen> {
  late final List<ConversionUnit> _units =
      categoryUnits[widget.category] ?? <ConversionUnit>[];
  late String _sourceUnit = _units.isNotEmpty ? _units.first.symbol : '';
  late String _targetUnit = _units.length > 1
      ? _units[1].symbol
      : (_units.isNotEmpty ? _units.first.symbol : '');

  final TextEditingController _controller = TextEditingController();
  bool _touched = false;

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  void _swapUnits() {
    setState(() {
      final (String nextSource, String nextTarget) = swapUnits(
        _sourceUnit,
        _targetUnit,
      );
      _sourceUnit = nextSource;
      _targetUnit = nextTarget;
    });
  }

  void _reset() {
    setState(() {
      _controller.clear();
      _sourceUnit = _units.isNotEmpty ? _units.first.symbol : '';
      _targetUnit = _units.length > 1
          ? _units[1].symbol
          : (_units.isNotEmpty ? _units.first.symbol : '');
      _touched = false;
    });
  }

  @override
  Widget build(BuildContext context) {
    final InputValidation validation = validateForCategory(
      widget.category,
      _controller.text,
      _sourceUnit,
      showEmptyError: _touched,
    );

    final bool hasResult = validation.isValid;
    String? resultText;
    if (hasResult) {
      final double converted = convertValue(
        widget.category,
        validation.value!,
        _sourceUnit,
        _targetUnit,
      );
      resultText = formatNumber(converted);
    }

    final String sourceLabel = _labelFor(_sourceUnit);
    final String targetLabel = _labelFor(_targetUnit);

    return Scaffold(
      backgroundColor: AppColors.background,
      appBar: AppBar(
        title: Text(widget.category.title),
        leading: IconButton(
          icon: const Icon(Icons.arrow_back),
          tooltip: 'Back',
          onPressed: () => Navigator.pop(context),
        ),
      ),
      body: SafeArea(
        child: LayoutBuilder(
          builder: (BuildContext context, BoxConstraints constraints) {
            final double horizontalPadding = constraints.maxWidth < 400
                ? 16
                : 24;
            return SingleChildScrollView(
              padding: EdgeInsets.symmetric(
                horizontal: horizontalPadding,
                vertical: 16,
              ),
              keyboardDismissBehavior: ScrollViewKeyboardDismissBehavior.onDrag,
              child: Center(
                child: ConstrainedBox(
                  constraints: const BoxConstraints(maxWidth: 720),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.stretch,
                    children: <Widget>[
                      AppCard(
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: <Widget>[
                            const Text(
                              'VALUE',
                              style: TextStyle(
                                color: AppColors.mutedText,
                                fontSize: 11,
                                fontWeight: FontWeight.w700,
                                letterSpacing: 1.2,
                              ),
                            ),
                            const SizedBox(height: 8),
                            const Text(
                              'Enter the number to convert',
                              style: TextStyle(
                                color: AppColors.mutedText,
                                fontSize: 13,
                              ),
                            ),
                            const SizedBox(height: 18),
                            TextField(
                              controller: _controller,
                              onChanged: (_) => setState(() => _touched = true),
                              keyboardType:
                                  const TextInputType.numberWithOptions(
                                    decimal: true,
                                    signed: true,
                                  ),
                              inputFormatters: <TextInputFormatter>[
                                FilteringTextInputFormatter.allow(
                                  RegExp(r'^-?\d*\.?\d*$'),
                                ),
                              ],
                              autocorrect: false,
                              enableSuggestions: false,
                              cursorColor: AppColors.accent,
                              style: const TextStyle(
                                color: AppColors.text,
                                fontSize: 26,
                                fontWeight: FontWeight.w700,
                              ),
                              decoration: InputDecoration(
                                filled: true,
                                fillColor: AppColors.secondarySurface,
                                hintText: '0',
                                hintStyle: const TextStyle(
                                  color: AppColors.fadedText,
                                  fontSize: 26,
                                  fontWeight: FontWeight.w600,
                                ),
                                errorText: validation.errorText,
                                errorStyle: const TextStyle(
                                  color: AppColors.error,
                                  fontSize: 12,
                                ),
                                contentPadding: const EdgeInsets.symmetric(
                                  horizontal: 16,
                                  vertical: 16,
                                ),
                                border: _inputBorder(AppColors.border),
                                enabledBorder: _inputBorder(AppColors.border),
                                focusedBorder: _inputBorder(
                                  AppColors.accent,
                                  width: 1.6,
                                ),
                                errorBorder: _inputBorder(AppColors.error),
                                focusedErrorBorder: _inputBorder(
                                  AppColors.error,
                                  width: 1.6,
                                ),
                              ),
                            ),
                          ],
                        ),
                      ),
                      const SizedBox(height: 14),
                      AppCard(
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.stretch,
                          children: <Widget>[
                            const Text(
                              'UNITS',
                              style: TextStyle(
                                color: AppColors.mutedText,
                                fontSize: 11,
                                fontWeight: FontWeight.w700,
                                letterSpacing: 1.2,
                              ),
                            ),
                            const SizedBox(height: 14),
                            UnitDropdown(
                              label: 'From',
                              value: _sourceUnit,
                              units: _units,
                              onChanged: (String? value) {
                                if (value == null) return;
                                setState(() => _sourceUnit = value);
                              },
                            ),
                            const SizedBox(height: 12),
                            Center(
                              child: IconButton(
                                tooltip: 'Swap units',
                                onPressed: _swapUnits,
                                icon: const Icon(Icons.swap_vert),
                                style: IconButton.styleFrom(
                                  backgroundColor: AppColors.secondarySurface,
                                  foregroundColor: AppColors.accent,
                                  minimumSize: const Size(44, 44),
                                  shape: RoundedRectangleBorder(
                                    borderRadius: BorderRadius.circular(12),
                                    side: const BorderSide(
                                      color: AppColors.border,
                                    ),
                                  ),
                                ),
                              ),
                            ),
                            const SizedBox(height: 12),
                            UnitDropdown(
                              label: 'To',
                              value: _targetUnit,
                              units: _units,
                              onChanged: (String? value) {
                                if (value == null) return;
                                setState(() => _targetUnit = value);
                              },
                            ),
                          ],
                        ),
                      ),
                      const SizedBox(height: 14),
                      ConversionResultCard(
                        resultText: resultText,
                        hasResult: hasResult,
                        sourceLabel: sourceLabel,
                        targetLabel: targetLabel,
                        onReset: _reset,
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

  String _labelFor(String symbol) {
    for (final ConversionUnit unit in _units) {
      if (unit.symbol == symbol) return unit.label;
    }
    return symbol;
  }

  OutlineInputBorder _inputBorder(Color color, {double width = 1}) {
    return OutlineInputBorder(
      borderRadius: BorderRadius.circular(14),
      borderSide: BorderSide(color: color, width: width),
    );
  }
}
