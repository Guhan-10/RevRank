import pytest

from catalog.units import power_to_bhp, price_to_inr, torque_to_nm


def test_plan_conversion_factors():
    assert power_to_bhp("1 PS") == pytest.approx(1.0, abs=0.05)  # 0.986, rounded to 1 decimal
    assert power_to_bhp("100 PS") == 98.6
    assert torque_to_nm("1 kgm") == 9.8
    assert torque_to_nm("10 kgm") == 98.1


@pytest.mark.parametrize("published, brochure_bhp", [
    # Brochures that print both units: the conversion must land within 1 bhp of theirs.
    ("83 PS", 82), ("120 PS", 118), ("90 kW", 121),
])
def test_power_matches_brochure_conversions(published, brochure_bhp):
    assert abs(power_to_bhp(published) - brochure_bhp) <= 1


@pytest.mark.parametrize("published, brochure_nm", [("11.5 kgm", 113), ("20.4 kgm", 200), ("25.5 kgm", 250)])
def test_torque_matches_brochure_conversions(published, brochure_nm):
    assert abs(torque_to_nm(published) - brochure_nm) <= 1


@pytest.mark.parametrize("text, bhp", [
    ("88.5 bhp", 88.5), ("88.5bhp", 88.5), ("118 PS @ 6000 rpm", 116.3), ("100 hp", 100.0), ("BHP 80", None),
])
def test_power_formats(text, bhp):
    if bhp is None:
        with pytest.raises(ValueError):
            power_to_bhp(text)
    else:
        assert power_to_bhp(text) == bhp


def test_torque_with_rpm_and_nm():
    assert torque_to_nm("113 Nm @ 4,400 rpm") == 113.0


@pytest.mark.parametrize("text", ["118", "118 kgm", "", "fast"])
def test_power_needs_a_known_unit(text):
    with pytest.raises(ValueError, match="power"):
        power_to_bhp(text)


def test_torque_rejects_power_units():
    with pytest.raises(ValueError, match="torque unit"):
        torque_to_nm("118 PS")


@pytest.mark.parametrize("text, rupees", [
    ("849000", 849000), ("₹8,49,000", 849000), ("8.49 lakh", 849000), ("8.49 Lakh", 849000),
    ("1.2 crore", 12000000), ("Rs. 6,49,000", 649000),
])
def test_price_formats(text, rupees):
    assert price_to_inr(text) == rupees


@pytest.mark.parametrize("text", ["8.49 lac", "eight lakh", "8.49 L"])
def test_bad_prices(text):
    with pytest.raises(ValueError, match="price"):
        price_to_inr(text)
