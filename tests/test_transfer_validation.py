import pytest

from src.manager import Manager
from src.models import Parameters, Transfer


def test_validate_transfer_amounts_within_limits():
    # Przelewy mieszczące się w limitach (włącznie z wartościami granicznymi) nie powinny zgłaszać błędów.
    manager = Manager(Parameters())
    manager.set_transfer_limits(min_amount=-500.0, max_amount=5000.0)
    manager.transfers = [
        Transfer(
            amount_pln=-500.0,
            date="2025-01-10",
            settlement_year=2025,
            settlement_month=1,
            tenant="tenant-1",
            type="refund",
        ),
        Transfer(
            amount_pln=2500.0,
            date="2025-01-11",
            settlement_year=2025,
            settlement_month=1,
            tenant="tenant-2",
        ),
        Transfer(
            amount_pln=5000.0,
            date="2025-01-12",
            settlement_year=2025,
            settlement_month=1,
            tenant="tenant-3",
        ),
    ]

    invalid_transfers = manager.validate_transfer_amounts()

    assert isinstance(invalid_transfers, list)
    assert invalid_transfers == []


def test_validate_transfer_amounts_detects_outliers():
    # Metoda validate_transfer_amounts powinna zwrócić wyłącznie przelewy spoza zakresu [min_amount, max_amount].
    manager = Manager(Parameters())
    manager.set_transfer_limits(min_amount=100.0, max_amount=3000.0)

    too_low = Transfer(
        amount_pln=99.99,
        date="2025-01-10",
        settlement_year=2025,
        settlement_month=1,
        tenant="tenant-1",
    )
    negative_refund = Transfer(
        amount_pln=-200.0,
        date="2025-01-11",
        settlement_year=2025,
        settlement_month=1,
        tenant="tenant-1",
        type="refund",
    )
    valid = Transfer(
        amount_pln=1500.0,
        date="2025-01-12",
        settlement_year=2025,
        settlement_month=1,
        tenant="tenant-2",
    )
    too_high = Transfer(
        amount_pln=3000.01,
        date="2025-01-13",
        settlement_year=2025,
        settlement_month=1,
        tenant="tenant-3",
    )

    manager.transfers = [too_low, negative_refund, valid, too_high]

    invalid_transfers = manager.validate_transfer_amounts()

    assert len(invalid_transfers) == 3
    assert too_low in invalid_transfers
    assert negative_refund in invalid_transfers
    assert too_high in invalid_transfers
    assert valid not in invalid_transfers


def test_set_transfer_limits_rejects_invalid_range():
    """Ustawienie min_amount większego niż max_amount powinno rzucić ValueError."""
    manager = Manager(Parameters())

    with pytest.raises(ValueError):
        manager.set_transfer_limits(min_amount=5000.0, max_amount=100.0)
