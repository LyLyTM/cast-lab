"""Kiểm toán định lượng abstract arXiv:2612.46239 (Cast).

Chỉ dùng số liệu trong abstract chính thức; mọi suy luận ghi rõ là
hàm ý số học hoặc mô hình đồ chơi. Số hữu tỉ chính xác bằng Fraction.
"""
from fractions import Fraction

WORKFLOWS = 4
CALL_REDUCTION = Fraction(44, 100)   # "up to 44%" mean call latency
JOB_REDUCTION = Fraction(42, 100)    # "up to 42%" mean job completion


def remaining(reduction: Fraction) -> Fraction:
    """Phần thời gian còn lại sau khi giảm `reduction`."""
    return 1 - reduction


def speedup(reduction: Fraction) -> Fraction:
    """Hệ số tăng tốc tương đương của một mức giảm thời gian."""
    return 1 / remaining(reduction)


def rounding_interval(percent: int) -> tuple[Fraction, Fraction]:
    """Khoảng làm tròn [p-0,5; p+0,5) điểm phần trăm, dạng tỉ lệ."""
    return Fraction(2 * percent - 1, 200), Fraction(2 * percent + 1, 200)


def max_only_mean_floor(max_reduction: Fraction, n: int) -> Fraction:
    """Trung bình giảm tối thiểu nếu n-1 workflow còn lại giảm 0%.

    Abstract chỉ báo giá trị lớn nhất ("up to") trên 4 workflow; ba
    workflow còn lại có thể ở bất cứ đâu, kể cả âm.
    """
    return max_reduction / n


def amdahl_required_elimination(reduction: Fraction,
                               component_share: Fraction) -> Fraction:
    """Tỉ lệ của thành phần phải loại bỏ để đạt mức giảm tổng.

    Nếu chỉ một thành phần chiếm `component_share` thời gian nền bị
    tác động, cần loại bỏ reduction/component_share của nó. Giá trị
    > 1 nghĩa là bất khả thi chỉ bằng thành phần đó.
    """
    return reduction / component_share


def implied_call_share(call_reduction: Fraction,
                       job_reduction: Fraction) -> Fraction:
    """Tỉ trọng thời gian gọi trong job suy ra nếu cùng một workflow
    đạt cả hai cực đại và phần overhead ngoài cuộc gọi không đổi:
    job_reduction = share * call_reduction."""
    return job_reduction / call_reduction


def reported_cells(metrics: int, workflows: int) -> Fraction:
    """Tỉ lệ ô (metric x workflow) được báo số: chỉ cực đại mỗi metric."""
    return Fraction(metrics, metrics * workflows)


def toy_group_latency(group_size: int, miss_prefill: Fraction,
                      decode: Fraction, contention: Fraction,
                      reuse: Fraction) -> Fraction:
    """Mô hình đồ chơi một cuộc gọi khi co-locate `group_size` agent.

    latency = miss_prefill * (1 - reuse) + decode * (1 + contention*(g-1))
    reuse: tỉ lệ prefill tránh được nhờ prefix KV còn sống trong nhóm.
    contention: decode chậm thêm theo mỗi agent cùng instance.
    """
    if group_size < 1:
        raise ValueError("group_size >= 1")
    return (miss_prefill * (1 - reuse)
            + decode * (1 + contention * (group_size - 1)))


def toy_breakeven_contention(group_size: int, miss_prefill: Fraction,
                             decode: Fraction, reuse: Fraction) -> Fraction:
    """Contention tại đó lợi ích reuse bị ăn hết so với chạy riêng (g=1,
    reuse=0). Trên ngưỡng này co-location làm chậm hơn."""
    if group_size < 2:
        raise ValueError("group_size >= 2")
    saved = miss_prefill * reuse
    return saved / (decode * (group_size - 1))
