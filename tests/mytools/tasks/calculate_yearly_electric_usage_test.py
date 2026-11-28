from datetime import date
from decimal import Decimal

from mytools.models import (
    AnnualEnergySummary,
    Bill,
    ElectricityBill,
    InverterDataPoint,
    SegBill,
    TariffPeriod,
)
from mytools.tasks import calculate_yearly_electric_usage


def test_calculate_yearly_electric_usage_rebuilds_one_year(db):
    TariffPeriod.objects.create(
        tp_provider_name="EDF",
        tp_tariff_name="Fixed",
        tp_start_date=date(2026, 1, 1),
        tp_end_date=None,
        tp_standard_import_rate=Decimal("0.30000"),
        tp_standard_export_rate=Decimal("0.1500"),
        tp_standing_charge_rate=Decimal("0.5000"),
    )

    bill_2026 = Bill.objects.create(b_date=date(2026, 6, 15), b_provider="EDF")
    ElectricityBill.objects.create(
        e_bill=bill_2026,
        e_from_date=date(2026, 5, 1),
        e_to_date=date(2026, 5, 31),
        e_kwh_used=Decimal("100.0000"),
        e_unit_rate=Decimal("0.3000"),
        e_total_cost=Decimal("35.00"),
        e_subtotal_before_vat=Decimal("30.00"),
        e_standing_charge_total=Decimal("5.00"),
    )
    SegBill.objects.create(
        s_bill=bill_2026,
        s_from_date=date(2026, 5, 1),
        s_to_date=date(2026, 5, 31),
        s_kwh_used=Decimal("40.0000"),
        s_unit_rate=Decimal("0.1500"),
        s_total_cost=Decimal("-6.00"),
    )
    InverterDataPoint.objects.create(
        idp_date=date(2026, 5, 15),
        idp_solar_generation_kwh=Decimal("60.0000"),
        idp_grid_export_kwh=Decimal("40.0000"),
        idp_grid_import_kwh=Decimal("100.0000"),
        idp_home_consumption_kwh=Decimal("120.0000"),
        idp_battery_charge_kwh=Decimal("0.0000"),
        idp_battery_discharge_kwh=Decimal("0.0000"),
    )

    bill_2025 = Bill.objects.create(b_date=date(2025, 6, 15), b_provider="EDF")
    ElectricityBill.objects.create(
        e_bill=bill_2025,
        e_from_date=date(2025, 5, 1),
        e_to_date=date(2025, 5, 31),
        e_kwh_used=Decimal("999.0000"),
        e_unit_rate=Decimal("0.3000"),
        e_total_cost=Decimal("300.00"),
        e_subtotal_before_vat=Decimal("280.00"),
        e_standing_charge_total=Decimal("20.00"),
    )

    calculate_yearly_electric_usage(2026)
    calculate_yearly_electric_usage(2026)

    summary = AnnualEnergySummary.objects.get(year=2026)
    assert summary.grid_import_kwh == Decimal("100.0000")
    assert summary.grid_export_kwh == Decimal("40.0000")
    assert summary.home_consumption_kwh == Decimal("120.0000")
    assert summary.total_net_cost == Decimal("25.00")
    assert summary.total_exported_revenue == Decimal("6.00")
    assert summary.total_gross_cost == Decimal("36.000000")
    assert summary.savings == Decimal("11.000000")
    assert summary.last_processed_month == 5
