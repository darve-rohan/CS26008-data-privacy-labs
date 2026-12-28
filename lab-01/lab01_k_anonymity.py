"""Lab 01 - K-Anonymization (k = 2, 3, 4) and Full Domain Generalization.
Pure Python standard library.

Usage:
    python lab01_k_anonymity.py          # run everything and save CSVs to result/
    python lab01_k_anonymity.py qi       # show quasi-identifier projection only
    python lab01_k_anonymity.py 2|3|4    # run K-Anonymization for that k
    python lab01_k_anonymity.py full     # run Full Domain Generalization
"""
import csv
import sys
from collections import Counter
from pathlib import Path

BASE = Path(__file__).resolve().parent
RESULT_DIR = BASE / "result"

with open(BASE / "healthcare_synthetic_100.csv", newline="", encoding="utf-8-sig") as f:
    DATA = list(csv.DictReader(f))

# Direct identifiers removed; quasi-identifiers (QI): age, gender, pin_code; sensitive: diagnosis
FIELDS = ["age", "gender", "pin_code", "diagnosis"]


def save_csv(name, rows):
    RESULT_DIR.mkdir(exist_ok=True)
    with open(RESULT_DIR / name, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)


def print_rows(rows, limit=6):
    print(f"{'age':<8} | {'gender':<7} | {'pin_code':<14} | diagnosis")
    print("-" * 50)
    for r in rows[:limit]:
        print(f"{r['age']:<8} | {r['gender']:<7} | {r['pin_code']:<14} | {r['diagnosis']}")
    print(f"... ({len(rows)} records in total, showing first {min(limit, len(rows))})")


def show_classes(anon, limit=6):
    groups = {}
    for r in anon:
        groups.setdefault((r["age"], r["gender"], r["pin_code"]), []).append(r["diagnosis"])
    print("Equivalence classes (QI group -> count, diagnoses in group):")
    print(f"{'age':<8} | {'gender':<7} | {'pin_code':<14} | count | diagnoses")
    print("-" * 78)
    ordered = sorted(groups, key=lambda q: (int(q[0].split("-")[0]), q[0], q[1], q[2]))
    for qi in ordered[:limit]:
        diags = groups[qi]
        print(f"{qi[0]:<8} | {qi[1]:<7} | {qi[2]:<14} | {len(diags):<5} | {', '.join(sorted(set(diags)))}")
    return groups


# ---------------------------------------------------------------------------
# Preparation: drop direct identifiers, keep QI + sensitive attribute
# ---------------------------------------------------------------------------
def project_qi(rows):
    return [{c: r[c] for c in FIELDS} for r in rows]


def run_qi():
    qi = project_qi(DATA)
    raw_qi_sizes = Counter((r["age"], r["gender"], r["pin_code"]) for r in qi)
    print(f"Loaded {len(DATA)} rows x {len(DATA[0])} columns from healthcare_synthetic_100.csv")
    print("Direct identifiers removed: patient_id, patient_name, email, record_id")
    print("Other non-QI columns left out: assigned_clinician, treatment, bill_amount, visit_date")
    print("Quasi-identifiers (QI): age, gender, pin_code | Sensitive attribute kept: diagnosis")
    print(f"Raw data has {len(raw_qi_sizes)} distinct QI combinations -> smallest group size = "
          f"{min(raw_qi_sizes.values())} (NOT k-anonymous for k >= 2)\n")
    print_rows(qi, 6)


# ---------------------------------------------------------------------------
# Part 1: K-Anonymization for k = 2, 3, 4 (local generalization per group)
# ---------------------------------------------------------------------------
def pin_common_prefix(pins):
    p = pins[0]
    for other in pins[1:]:
        while not other.startswith(p):
            p = p[:-1]
    return p + "*" * (6 - len(p))          # e.g. 500001 & 506001 -> 50****


def k_anonymize(rows, k):
    data = sorted(rows, key=lambda r: (int(r["age"]), r["pin_code"]))
    num_groups = len(data) // k                  # every group size >= k
    base, extra = divmod(len(data), num_groups)
    result, start = [], 0
    for g in range(num_groups):
        size = base + (1 if g < extra else 0)
        chunk = data[start:start + size]
        start += size
        lo, hi = min(int(r["age"]) for r in chunk), max(int(r["age"]) for r in chunk)
        age_gen = f"{lo}-{hi}" if lo != hi else str(lo)
        genders = {r["gender"] for r in chunk}
        gender_gen = next(iter(genders)) if len(genders) == 1 else "*"
        pin_gen = pin_common_prefix([r["pin_code"] for r in chunk])
        result += [{"age": age_gen, "gender": gender_gen, "pin_code": pin_gen,
                    "diagnosis": r["diagnosis"]} for r in chunk]
    return result


def run_part1(k):
    anon = k_anonymize(DATA, k)
    groups = Counter((r["age"], r["gender"], r["pin_code"]) for r in anon)
    save_csv(f"k{k}_anonymized.csv", anon)
    print(f"k = {k} -> Equivalence classes: {len(groups)}, "
          f"Min class size: {min(groups.values())}, Max class size: {max(groups.values())}")
    print(f"Check (every QI group size >= {k}): {'PASS' if min(groups.values()) >= k else 'FAIL'}\n")
    show_classes(anon, 8)
    print(f"\nAll {len(anon)} records preserved -> saved to result/k{k}_anonymized.csv")


# ---------------------------------------------------------------------------
# Part 2: Full Domain Generalization (same domain mapping for ALL records)
# ---------------------------------------------------------------------------
def full_domain_generalize(rows):
    def gen_age(a):
        low = (int(a) // 10) * 10          # domain of age -> decades
        return f"{low}-{low + 9}"

    def gen_pin(p):
        return p[:3] + "***"               # domain of pin -> 3-digit prefix

    return [{
        "age": gen_age(r["age"]),
        "gender": r["gender"],             # domain of gender kept unchanged
        "pin_code": gen_pin(r["pin_code"]),
        "diagnosis": r["diagnosis"],
    } for r in rows]


def run_part2():
    gen = full_domain_generalize(DATA)
    save_csv("full_domain_generalized.csv", gen)
    print("Domain mapping applied uniformly to EVERY record:")
    print("  age      : 50 values -> decades (20-29, 30-39, 40-49, 50-59, 60-69)")
    print("  pin_code : 20 values -> 3-digit prefix + *** (500***, 506***)")
    print("  gender   : unchanged (Female, Male)\n")
    groups = show_classes(gen, 20)
    sizes = [len(v) for v in groups.values()]
    print(f"\nEquivalence classes: {len(groups)} | Min size: {min(sizes)} | Max size: {max(sizes)}")
    print(f"Satisfies k = 2, 3, 4 simultaneously: {'PASS' if min(sizes) >= 4 else 'FAIL'}")
    print(f"Saved all {len(gen)} generalized records to result/full_domain_generalized.csv")


if __name__ == "__main__":
    arg = sys.argv[1] if len(sys.argv) > 1 else "all"
    if arg in ("qi", "all"):
        run_qi()
        if arg == "all":
            print()
    for k in (2, 3, 4):
        if arg in (str(k), "all"):
            run_part1(k)
            if arg == "all":
                print()
    if arg in ("full", "all"):
        run_part2()
