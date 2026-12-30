# cast-lab

Kiểm toán định lượng abstract arXiv:2612.46239 — *Cast:
Locality-Aware Co-location for Efficient Multi-Agent LLM Serving*
(Seungjae Lim, Sukmin Cho, Sumin Lee, Youngjin Kwon, nộp 29/12/2026).
Chỉ đọc abstract chính thức, không chạy hệ thống gốc; số hữu tỉ chính
xác bằng `Fraction`, thư viện chuẩn thuần.

## Khẳng định gốc trong abstract

Hệ đa tác tử gọi lặp lại các agent nhận diện được trên ngữ cảnh lớn
dần, tạo cơ hội tái dùng prefix KV; cache hit hay không phụ thuộc
agent nào chia sẻ instance phục vụ (lưu lượng KV quyết định prefix
sống sót, prefix trượt gây prefill làm chậm decode cùng chỗ; trên mô
hình MoE, cách nhóm còn quyết định chia sẻ trọng số expert). Cast
chọn agent co-locate thành nhóm mức phục vụ bằng mô hình chi phí dự
đoán chung độ giữ prefix, nhu cầu prefill trượt và thời gian bước
chia sẻ từ hồ sơ agent tái dùng được; runtime thích ứng placement khi
workload đổi mà vẫn giữ KV tái dùng được. Trên **bốn workflow đa tác
tử**, Cast giảm **mean call latency tối đa 44%** và **mean job
completion time tối đa 42%** so với Agentix. Abstract không in tên
workflow/mô hình/phần cứng, latency tuyệt đối, tỉ lệ cache hit, bộ nhớ
KV, chi phí di trú/thích ứng, phân bố đuôi, hay số riêng cho chia sẻ
expert MoE.

## Phát hiện

- **Hai cực đại, không phải hai trung bình:** "up to" trên 4 workflow
  nghĩa là chỉ ô tốt nhất của mỗi metric được báo — 2/8 ô
  (metric × workflow) = 25%. Ba workflow còn lại có thể giảm 0% (khi
  đó trung bình 4 workflow chỉ còn 11,0% call / 10,5% job) hoặc thậm
  chí âm; abstract không chặn dưới.
- **Quy đổi tăng tốc:** giảm 44% là còn 56,0% thời gian, tương đương
  1,7857×; giảm 42% là còn 58,0%, tương đương 1,7241×. Tính cả làm
  tròn nguyên phần trăm, 44% ∈ [43,5%; 44,5%) nên hệ số tăng tốc call
  nằm trong [1,7699; 1,8018).
- **Ghép hai cực đại ép ra tỉ trọng overhead rất nhỏ:** nếu cùng một
  workflow đạt cả hai cực đại và overhead ngoài cuộc gọi không đổi,
  thì 42/44 = 21/22 ≈ 95,45% thời gian job phải là thời gian gọi,
  overhead chỉ 4,55%. Nếu hai cực đại thuộc hai workflow khác nhau —
  abstract không nói — phép suy này vô hiệu và không workflow nào
  nhất thiết đạt cả hai con số headline cùng lúc.
- **Amdahl đặt sàn cho cơ chế:** để giảm mean call latency 44% chỉ
  bằng cách loại prefill trượt, prefill trượt phải chiếm ít nhất 44%
  latency nền của Agentix. Nếu nó chiếm 50% nền, Cast phải loại 88%
  của nó; chiếm 60% thì loại 73,3%; chiếm 40% thì bất khả thi chỉ
  bằng thành phần này, phần còn lại phải đến từ chia sẻ expert/step
  time — mà abstract không tách đóng góp hai cơ chế.
- **Mean không nói đuôi:** cả hai metric đều là mean; p95/p99, độ
  phân tán và số cuộc gọi/job mỗi workflow không in. Mean giảm 44%
  tương thích với đuôi tệ đi (đồ chơi: 99 cuộc gọi 100→50 và 1 cuộc
  gọi 100→5.000 cho mean 100→99,5 vẫn giảm, nhưng cuộc gọi chậm nhất
  gấp 50 lần).
- **Một baseline duy nhất, không thang tuyệt đối:** mọi phần trăm đều
  so với Agentix, không latency tuyệt đối nên không biết 44% là
  44 ms hay 4,4 giây; không baseline thứ hai (ví dụ placement ngẫu
  nhiên hay round-robin) để biết Agentix mạnh/yếu ra sao trên các
  workflow này.
- **Đồ chơi co-location đổi dấu theo contention:** với prefill-miss
  60 + decode 40 và reuse 75% (tiết kiệm 45), nhóm 4 agent hòa vốn
  khi contention = 3/8 = 0,375 mỗi agent thêm; contention 0,05 cho
  latency 61,0 (giảm 39% so với 100 chạy riêng), contention 0,5 cho
  115,0 — đã chậm hơn chạy riêng 15%; nhóm 8 hòa vốn sớm hơn nhiều
  (contention 0,1607) và ở contention 0,5 cho 195,0, chậm hơn 95%. Lợi ích placement phụ thuộc
  mạnh vào kích thước nhóm và mức tranh chấp, hai thứ abstract không
  báo phân bố.

## Chạy

```bash
python3 -m unittest -v
python3 benchmark.py
```

## English summary

Quantitative audit of the arXiv:2612.46239 abstract (Cast, multi-agent
LLM serving co-location). The headline "up to 44% / 42%" reductions
report only the best of four workflows per metric (2 of 8 cells), with
no floor for the other three; they equal 1.7857x / 1.7241x speedups.
Joining both maxima implies calls are 95.45% of job time if they come
from the same workflow, and Amdahl's law requires missed prefill to be
at least 44% of baseline latency for the mechanism alone to explain
the call-latency cut. Exact rational arithmetic, stdlib only.
