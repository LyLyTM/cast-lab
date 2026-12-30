"""In các bảng kiểm toán cast-lab (số liệu abstract arXiv:2612.46239)."""
from fractions import Fraction

from cast_lab import (
    CALL_REDUCTION, JOB_REDUCTION, WORKFLOWS,
    amdahl_required_elimination, implied_call_share,
    max_only_mean_floor, remaining, reported_cells,
    rounding_interval, speedup, toy_breakeven_contention,
    toy_group_latency,
)


def pct(x: Fraction) -> str:
    return f"{float(x) * 100:.2f}%"


print("Bảng 1 — Hai cực đại headline quy đổi")
for name, r in [("mean call latency", CALL_REDUCTION),
                ("mean job completion", JOB_REDUCTION)]:
    print(f"  {name}: giảm {pct(r)}, còn {pct(remaining(r))}, "
          f"tăng tốc {float(speedup(r)):.4f}x")

print("Bảng 2 — Làm tròn nguyên phần trăm")
for p in (44, 42):
    lo, hi = rounding_interval(p)
    print(f"  {p}% thuộc [{pct(lo)}, {pct(hi)}), "
          f"tăng tốc [{float(speedup(lo)):.4f}, {float(speedup(hi)):.4f})")

print("Bảng 3 — 'Up to' trên 4 workflow: trung bình nếu 3 workflow còn lại = 0")
for name, r in [("call", CALL_REDUCTION), ("job", JOB_REDUCTION)]:
    print(f"  {name}: trung bình 4 workflow chỉ còn "
          f"{pct(max_only_mean_floor(r, WORKFLOWS))}")
print(f"  ô số được báo: 2/{2 * WORKFLOWS} = {pct(reported_cells(2, WORKFLOWS))}")

print("Bảng 4 — Amdahl: tỉ lệ prefill-miss phải loại bỏ để giảm call 44%")
for share in (40, 44, 50, 60, 80, 100):
    need = amdahl_required_elimination(CALL_REDUCTION,
                                        Fraction(share, 100))
    flag = " (bất khả thi)" if need > 1 else ""
    print(f"  prefill-miss {share}% nền -> loại {pct(need)}{flag}")

print("Bảng 5 — Hàm ý ghép hai cực đại (nếu cùng workflow, overhead không đổi)")
share = implied_call_share(CALL_REDUCTION, JOB_REDUCTION)
print(f"  tỉ trọng thời gian gọi trong job: {share} = {pct(share)}, "
      f"overhead ngoài cuộc gọi {pct(1 - share)}")

print("Bảng 6 — Đồ chơi co-location: prefill-miss 60 + decode 40, reuse 75%")
solo = toy_group_latency(1, Fraction(60), Fraction(40),
                         Fraction(0), Fraction(0))
print(f"  chạy riêng: {solo}")
for g in (2, 4, 8):
    be = toy_breakeven_contention(g, Fraction(60), Fraction(40),
                                  Fraction(3, 4))
    for c in (Fraction(1, 20), Fraction(1, 5), Fraction(1, 2)):
        lat = toy_group_latency(g, Fraction(60), Fraction(40), c,
                                Fraction(3, 4))
        print(f"  nhóm {g}, contention {float(c):.2f}: {float(lat):.1f} "
              f"(hòa vốn tại contention {float(be):.4f})")
