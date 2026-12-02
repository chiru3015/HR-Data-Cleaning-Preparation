import 'package:material_ui/material_ui.dart';

import '../utils/app_theme.dart';
import '../utils/calculator_logic.dart';
import '../widgets/bill_input_card.dart';
import '../widgets/calculation_result_card.dart';
import '../widgets/people_counter.dart';
import '../widgets/tip_slider.dart';

class CalculatorScreen extends StatefulWidget {
  const CalculatorScreen({super.key});

  @override
  State<CalculatorScreen> createState() => _CalculatorScreenState();
}

class _CalculatorScreenState extends State<CalculatorScreen> {
  final TextEditingController _billController = TextEditingController();

  double _tipPercent = defaultTipPercent;
  int _peopleCount = minPeopleCount;
  bool _billAmountTouched = false;

  @override
  void dispose() {
    _billController.dispose();
    super.dispose();
  }

  void _onBillChanged(String _) {
    setState(() => _billAmountTouched = true);
  }

  void _onTipChanged(double value) {
    final double roundedValue = value.roundToDouble();
    if (roundedValue == _tipPercent) {
      return;
    }
    setState(() => _tipPercent = roundedValue);
  }

  void _changePeopleCount(int amount) {
    final int nextCount = (_peopleCount + amount).clamp(
      minPeopleCount,
      maxPeopleCount,
    );
    if (nextCount == _peopleCount) {
      return;
    }
    setState(() => _peopleCount = nextCount);
  }

  void _resetCalculator() {
    setState(() {
      _billController.clear();
      _tipPercent = defaultTipPercent;
      _peopleCount = minPeopleCount;
      _billAmountTouched = false;
    });
  }

  @override
  Widget build(BuildContext context) {
    final BillAmountValidation validation = validateBillAmount(
      _billController.text,
      showEmptyError: _billAmountTouched,
    );
    final double billAmount = validation.amount ?? 0;
    final CalculationResult result = calculateBill(
      billAmount: billAmount,
      tipPercent: _tipPercent,
      peopleCount: _peopleCount,
    );

    return Scaffold(
      backgroundColor: AppColors.background,
      body: SafeArea(
        child: LayoutBuilder(
          builder: (BuildContext context, BoxConstraints constraints) {
            final bool isWide = constraints.maxWidth >= 900;
            final double horizontalPadding = constraints.maxWidth < 400
                ? 16
                : 24;

            return SingleChildScrollView(
              padding: EdgeInsets.symmetric(
                horizontal: horizontalPadding,
                vertical: 24,
              ),
              keyboardDismissBehavior: ScrollViewKeyboardDismissBehavior.onDrag,
              child: Center(
                child: ConstrainedBox(
                  constraints: const BoxConstraints(maxWidth: 1160),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.stretch,
                    children: <Widget>[
                      _buildHeader(),
                      const SizedBox(height: 24),
                      if (isWide)
                        Row(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: <Widget>[
                            Expanded(
                              flex: 11,
                              child: _buildInputColumn(validation),
                            ),
                            const SizedBox(width: 24),
                            Expanded(
                              flex: 9,
                              child: CalculationResultCard(
                                result: result,
                                billAmount: billAmount,
                                tipPercent: _tipPercent,
                                peopleCount: _peopleCount,
                                hasValidBill: validation.isValid,
                                onReset: _resetCalculator,
                              ),
                            ),
                          ],
                        )
                      else
                        Column(
                          crossAxisAlignment: CrossAxisAlignment.stretch,
                          children: <Widget>[
                            _buildInputColumn(validation),
                            const SizedBox(height: 14),
                            CalculationResultCard(
                              result: result,
                              billAmount: billAmount,
                              tipPercent: _tipPercent,
                              peopleCount: _peopleCount,
                              hasValidBill: validation.isValid,
                              onReset: _resetCalculator,
                            ),
                          ],
                        ),
                      const SizedBox(height: 16),
                      const Text(
                        'All amounts are shown in Indian Rupees (₹).',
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
            Icons.account_balance_wallet_outlined,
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
                'TipMate',
                style: TextStyle(
                  color: AppColors.text,
                  fontSize: 22,
                  fontWeight: FontWeight.w800,
                  letterSpacing: 0.3,
                ),
              ),
              SizedBox(height: 2),
              Text(
                'Bill and tip calculator',
                style: TextStyle(color: AppColors.mutedText, fontSize: 12),
              ),
            ],
          ),
        ),
      ],
    );
  }

  Widget _buildInputColumn(BillAmountValidation validation) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: <Widget>[
        BillInputCard(
          controller: _billController,
          errorText: validation.errorText,
          onChanged: _onBillChanged,
        ),
        const SizedBox(height: 14),
        TipSliderCard(value: _tipPercent, onChanged: _onTipChanged),
        const SizedBox(height: 14),
        PeopleCounterCard(
          value: _peopleCount,
          onDecrease: () => _changePeopleCount(-1),
          onIncrease: () => _changePeopleCount(1),
        ),
      ],
    );
  }
}
