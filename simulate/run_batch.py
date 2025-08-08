import csv, random, importlib, argparse
from pathlib import Path
from typing import List, Tuple

from hokm.env import HokmEnv
from hokm.rules import DEFAULT_RULES
from hokm.hand_strength import hand_strength_v0, hand_strength_v1

# Optional progress bars
try:
    from tqdm import tqdm  # type: ignore
except Exception:
    tqdm = None

# Parse a scenario spec like "adv,adv,beg,beg; int,int,beg,beg"
# into a list of 4-tuples, one per scenario
def _parse_scenarios(spec: str):
    specs = [s.strip() for s in spec.split(";") if s.strip()]
    scenarios = []
    for s in specs:
        roles = [r.strip() for r in s.split(",") if r.strip()]
        if len(roles) != 4:
            raise ValueError(
                f"Each scenario must have exactly 4 comma-separated roles, got: {s}"
            )
        scenarios.append((roles[0], roles[1], roles[2], roles[3]))
    return scenarios

def make_agent(name: str):
    n = name.lower()
    if n.startswith('beg'):
        m = importlib.import_module('hokm.agents.beginner'); importlib.reload(m); return m.BeginnerAgent()
    if n.startswith('int'):
        m = importlib.import_module('hokm.agents.intermediate_agent'); importlib.reload(m); return m.IntermediateAgent()
    if n.startswith('adv'):
        m = importlib.import_module('hokm.agents.advanced_agent'); importlib.reload(m); return m.AdvancedAgent()
    raise ValueError(f'Unknown agent name: {name}')

def run_match(players, seed=None):
    env = HokmEnv(DEFAULT_RULES)
    env.reset(players=players, seed=seed)

    trump = getattr(env, 'trump', None)
    # HS v0
    p0_hs = hand_strength_v0(env.hands[0], trump)
    p1_hs = hand_strength_v0(env.hands[1], trump)
    p2_hs = hand_strength_v0(env.hands[2], trump)
    p3_hs = hand_strength_v0(env.hands[3], trump)
    team0_hs = p0_hs + p2_hs
    team1_hs = p1_hs + p3_hs
    # HS v1
    p0_hs1 = hand_strength_v1(env.hands[0], trump)
    p1_hs1 = hand_strength_v1(env.hands[1], trump)
    p2_hs1 = hand_strength_v1(env.hands[2], trump)
    p3_hs1 = hand_strength_v1(env.hands[3], trump)
    team0_hs_v1 = p0_hs1 + p2_hs1
    team1_hs_v1 = p1_hs1 + p3_hs1

    steps = 0
    while not env.is_match_over() and steps < 3000:
        _, _ = env.step()
        steps += 1
    t0, t1 = env.scores
    if t0 == t1:
        winner = -1
    else:
        winner = 0 if t0 > t1 else 1
    return {
        "team0_rounds": t0, "team1_rounds": t1, "winner": winner,
        "team0_hs": team0_hs, "team1_hs": team1_hs,
        "team0_hs_v1": team0_hs_v1, "team1_hs_v1": team1_hs_v1
    }

def run_pool(scenarios: List[Tuple[str,str,str,str]], n_matches: int, out_csv: str, seed: int = 1234, progress: bool = True):
    Path(out_csv).parent.mkdir(parents=True, exist_ok=True)
    rng = random.Random(seed)
    with open(out_csv, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=[
            "game_id","p0","p1","p2","p3","team0_skill","team1_skill",
            "team0_hs","team1_hs","team0_hs_v1","team1_hs_v1",
            "team0_rounds","team1_rounds","winner"
        ])
        w.writeheader()
        gid = 0
        for scenario in scenarios:
            p0, p1, p2, p3 = scenario
            iterable = range(n_matches)
            if progress and tqdm is not None:
                iterable = tqdm(iterable, desc=f"{p0},{p1},{p2},{p3}", leave=False)
            for i in iterable:
                seed_i = rng.randint(0, 10_000_000)
                players = [make_agent(p0), make_agent(p1), make_agent(p2), make_agent(p3)]
                res = run_match(players, seed=seed_i)
                row = {
                    "game_id": gid,
                    "p0": p0, "p1": p1, "p2": p2, "p3": p3,
                    "team0_skill": f"{p0}+{p2}",
                    "team1_skill": f"{p1}+{p3}",
                    "team0_hs": round(res["team0_hs"],3),
                    "team1_hs": round(res["team1_hs"],3),
                    "team0_hs_v1": round(res["team0_hs_v1"],3),
                    "team1_hs_v1": round(res["team1_hs_v1"],3),
                    "team0_rounds": res["team0_rounds"],
                    "team1_rounds": res["team1_rounds"],
                    "winner": res["winner"],
                }
                w.writerow(row)
                gid += 1
    return out_csv


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run Hokm simulation batches and write CSV results.")
    parser.add_argument(
        "--scenarios",
        type=str,
        nargs="*",
        default=[
            "advanced,advanced,beginner,beginner",
            "intermediate,intermediate,beginner,beginner",
            "advanced,intermediate,advanced,intermediate",
        ],
        help=(
            "One or more scenario strings. Each must be 4 comma-separated agent names "
            "(p0,p1,p2,p3). You can also pass a single quoted string with scenarios "
            "separated by semicolons, e.g. \"adv,adv,beg,beg; int,int,beg,beg\"."
        ),
    )
    parser.add_argument(
        "--n_matches",
        type=int,
        default=50,
        help="Number of matches to run per scenario (default: 50)",
    )
    parser.add_argument(
        "--out_csv",
        type=str,
        default="data/agg/matches_hs_v1.csv",
        help="Output CSV path (default: data/agg/matches_hs_v1.csv)",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=1234,
        help="Base RNG seed for reproducibility (default: 1234)",
    )
    parser.add_argument(
        "--no_progress",
        action="store_true",
        help="Disable tqdm progress bars (default: show if tqdm is installed)",
    )

    args = parser.parse_args()

    # Support either multiple space-separated scenario strings, or a single semicolon-delimited one
    scenario_list = []
    if len(args.scenarios) == 1 and ";" in args.scenarios[0]:
        scenario_list = _parse_scenarios(args.scenarios[0])
    else:
        for s in args.scenarios:
            scenario_list.extend(_parse_scenarios(s))

    out = run_pool(
        scenarios=scenario_list,
        n_matches=args.n_matches,
        out_csv=args.out_csv,
        seed=args.seed,
        progress=(not args.no_progress),
    )
    print("Wrote", out)
