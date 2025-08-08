import pandas as pd, numpy as np, statsmodels.api as sm, matplotlib.pyplot as plt
from pathlib import Path

def run_analysis(csv_path: str, out_dir: str = "analysis"):
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(csv_path)
    df = df[df["winner"] != -1].copy()
    df["hs_diff_v1"] = df["team0_hs_v1"] - df["team1_hs_v1"]
    skill_map = {"beginner": 0, "intermediate": 1, "advanced": 2}
    df["skill_gap"] = df["p0"].map(skill_map).fillna(0) + df["p2"].map(skill_map).fillna(0) -                       (df["p1"].map(skill_map).fillna(0) + df["p3"].map(skill_map).fillna(0))
    y = (df["winner"] == 0).astype(int).values
    X = sm.add_constant(df[["hs_diff_v1","skill_gap"]])
    res = sm.Logit(y, X).fit(disp=False)
    res.summary2().tables[1].to_csv(out/"logit_summary_v1.csv")

    # Plots
    hs_grid = np.linspace(df["hs_diff_v1"].quantile(0.01), df["hs_diff_v1"].quantile(0.99), 120)
    X_hs = sm.add_constant(pd.DataFrame({"hs_diff_v1": hs_grid, "skill_gap": 0}))
    p_hs = res.predict(X_hs)
    plt.figure(); plt.plot(hs_grid, p_hs); plt.xlabel("HS v1 diff"); plt.ylabel("P(team0 wins)"); plt.title("Win prob vs HS v1 diff")
    plt.savefig(out/"p_vs_hs_diff_v1.png", bbox_inches="tight"); plt.close()

    sg_grid = np.arange(int(df["skill_gap"].min()), int(df["skill_gap"].max())+1)
    X_sg = sm.add_constant(pd.DataFrame({"hs_diff_v1": 0, "skill_gap": sg_grid}))
    p_sg = res.predict(X_sg)
    plt.figure(); plt.plot(sg_grid, p_sg, marker="o"); plt.xlabel("Skill gap"); plt.ylabel("P(team0 wins)"); plt.title("Win prob vs skill gap (HS v1)")
    plt.savefig(out/"p_vs_skill_gap_v1.png", bbox_inches="tight"); plt.close()
    return str(out)

if __name__ == "__main__":
    print("Usage: from simulate.run_batch import run_pool; then call run_analysis(csv_path)")
