"""Educational court-fee estimator - illustrative slabs, not actual fees."""

# Illustrative slab table: (upper_limit_or_None, rate_percent)
SLABS = [(10000, 1.0), (100000, 0.8), (1000000, 0.5), (None, 0.25)]
MIN_FEE, MAX_FEE = 100, 50000

def slab_fee(claim_value, slabs=SLABS):
    """Progressive fee: each slab rate applies only to value inside it."""
    fee, prev = 0.0, 0
    breakdown = []
    for limit, rate in slabs:
        top = claim_value if limit is None else min(claim_value, limit)
        taxable = max(0, top - prev)
        if taxable:
            amount = taxable * rate / 100
            fee += amount
            breakdown.append((prev, top, rate, round(amount, 2)))
        prev = top
        if limit is not None and claim_value <= limit:
            break
    return fee, breakdown

def estimate(claim_value):
    raw, breakdown = slab_fee(claim_value)
    fee = max(MIN_FEE, min(MAX_FEE, round(raw, 2)))
    return {"claim": claim_value, "fee": fee,
            "effective_pct": round(100 * fee / claim_value, 3) if claim_value else 0,
            "breakdown": breakdown}

def sensitivity(values):
    return [estimate(v) for v in values]

def total_with_extras(claim_value, copies=2, copy_fee=50, process_fee=200):
    """Illustrative total including small fixed extras."""
    fee = estimate(claim_value)["fee"]
    extras = copies * copy_fee + process_fee
    return {"court_fee": fee, "extras": extras, "total": fee + extras}

def fee_difference(smaller_claim, larger_claim):
    return round(estimate(larger_claim)["fee"] - estimate(smaller_claim)["fee"], 2)

def affordable_claim(budget):
    """Largest sampled claim whose illustrative fee fits the budget."""
    candidates = [10**n for n in range(3, 9)]
    fitting = [c for c in candidates if estimate(c)["fee"] <= budget]
    return max(fitting) if fitting else None

def main():
    print("Court Fee Estimator (educational illustration, not actual fees)")
    for row in sensitivity([5000, 50000, 500000, 5000000, 50000000]):
        print(f"Claim Rs {row['claim']:>10,} -> fee Rs {row['fee']:>10,} "
              f"({row['effective_pct']}%)")
    detail = estimate(500000)
    print("Breakdown for Rs 5,00,000:")
    for lo, hi, rate, amount in detail["breakdown"]:
        print(f"  Rs {lo:,} to {hi:,} at {rate}% = Rs {amount}")
    print("With extras:", total_with_extras(500000), "Fee diff:", fee_difference(50000, 500000))
    assert estimate(1000)["fee"] == MIN_FEE
    assert estimate(10**9)["fee"] == MAX_FEE
    fees = [r["fee"] for r in sensitivity([10000, 100000, 1000000])]
    assert fees == sorted(fees), "fee should not decrease as claim grows"

if __name__ == "__main__":
    main()
