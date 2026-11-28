"""Mission 13: static PNG + JSON copies of the signature and model charts (for the report and slides)."""
import pandas as pd

from . import app_figures as af
from .charts import save
from .config import PROCESSED


def main():
    b = pd.read_parquet(PROCESSED / "region_board.parquet")
    p = pd.read_parquet(PROCESSED / "panel.parquet")
    ce = pd.read_parquet(PROCESSED / "country_efficiency.parquet")
    ex = int(b.loc[b.system_code == "GBR-R10", "system_id"].iloc[0])
    out = [save(af.signature_ownership(width=900), "S1_signature_ownership"),
           save(af.efficiency_scatter(ce, "United Kingdom", width=900), "Q3_efficiency_frontier"),
           save(af.recovery_distribution(b, None, width=900), "Q2_recovery_distribution"),
           save(af.strain_components(b, ex, width=900), "Q1_strain_components_GBR-R10"),
           save(af.region_trajectory(p, ex, "ed_4hr_pct", "ED patients seen within 4 hours, %", width=900), "R_trajectory_ed_GBR-R10")]
    print("\n".join(out))


if __name__ == "__main__":
    main()
