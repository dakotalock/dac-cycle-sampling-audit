"""Dry product impurity accounting on a common standard-volume basis."""
from math import isfinite

P_STD_MBAR = 1013.25
T_STD_K = 273.15


def budget(carbon, purity):
    if not isfinite(carbon) or carbon <= 0 or not 0 < purity <= 1:
        raise ValueError("invalid product")
    return carbon*(1/purity-1)


def residual_std(void_ml, dry_mbar, temp_k):
    if not all(isfinite(x) and x >= 0 for x in (void_ml,dry_mbar)) or not isfinite(temp_k) or temp_k <= 0:
        raise ValueError("invalid void conditions")
    return void_ml*dry_mbar/P_STD_MBAR*T_STD_K/temp_k


def leak_headroom(carbon, purity, void_ml, dry_mbar, temp_k, minutes):
    if not isfinite(minutes) or minutes <= 0:
        raise ValueError("invalid collection time")
    return (budget(carbon,purity)-residual_std(void_ml,dry_mbar,temp_k))/minutes


def retrofit(y, residual_share, target):
    """Required reduction holding delivered CO2 and initial residual air fixed."""
    if not 0 < y < target <= 1 or not 0 <= residual_share < 1-y:
        raise ValueError("invalid existing composition split")
    cap = budget(1,target)
    total = (1-y)/y
    residual = residual_share/y
    return 1-cap/total, residual/cap if cap else float("inf"), 1-(cap-residual)/(total-residual)


if __name__ == "__main__":
    c = 8.976*.90
    print(f"90% retained fiber CO2: {c:.4f} std cm3; 95% air budget: {budget(c,.95):.4f} std cm3")
    print("void_ml,dry_mbar,residual_std_cm3,remaining_mean_leak_sccm")
    for v in (5,10,20):
        for p in (10,25,50):
            print(f"{v},{p},{residual_std(v,p,298.15):.4f},{leak_headroom(c,.95,v,p,298.15,13):.5f}")
    print("Pilot, fixed CO2 and 2% existing product from residual air:")
    for y in (.50,.55):
        total, share, leak = retrofit(y,.02,.95)
        print(f"{y:.0%} existing purity: overall air cut {total:.2%}; residual uses {share:.2%} of new budget; leak cut {leak:.2%}")
