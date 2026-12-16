"""Summarize completed measured runs; never invent unavailable results."""
from pathlib import Path
import argparse,json,sys
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
METHODS=['M0','M1','M2','M3','M4','no-set','no-repair','no-adaptive']
def main():
    p=argparse.ArgumentParser();p.add_argument('folder',nargs='?',default='research/benchmarks/pilot-final');a=p.parse_args()
    folder=ROOT/a.folder
    rows=json.loads((folder/'results.json').read_text(encoding='utf8'));env=json.loads((folder/'environment.json').read_text(encoding='utf8'))
    frame=pd.DataFrame(rows)
    expected=len(env['files'])*len(env['seeds'].split(','))*len(env['methods'].split(','))
    if len(frame)!=expected:raise SystemExit(f'Incomplete benchmark: {len(frame)}/{expected}')
    agg=frame.groupby('method').agg(runs=('dataset','size'),mean_sets=('complete_sets','mean'),
        min_sets=('complete_sets','min'),max_sets=('complete_sets','max'),mean_utilization=('utilization','mean'),
        mean_waste_mm2=('waste_area','mean'),mean_runtime=('runtime','mean'),max_runtime=('runtime','max'),validity_rate=('valid','mean'),mean_gap=('optimality_gap','mean'))
    agg=agg.reindex(METHODS);agg.to_csv(folder/'summary.csv')
    pivot=frame.pivot(index=['dataset','seed'],columns='method',values='complete_sets').reindex(columns=METHODS)
    pivot.to_csv(folder/'complete-sets.csv')
    report=['# Benchmark prototype SA-Sparrow','',
      '**Phép đo thật trên development; validator nội bộ, không phải chứng nhận checker nộp bài chính thức.**','',
      '## Điều kiện thực nghiệm','',
      f"Ngày: 06/12/2026 (Asia/Saigon). {len(frame)} lượt = {len(env['files'])} dataset × {len(env['seeds'].split(','))} seed × {len(METHODS)} phương pháp; ngân sách {env['time_limit']:g} giây / lượt.",
      'Các phương pháp chạy tuần tự trên cùng máy, cùng supervisor và validator. Runtime tính cả khởi động tiến trình Python, import scientific stack, Rust/native initialization, validation và giao tiếp. Build và tải dependency nằm ngoài timer.',
      'Máy Windows desktop dùng chung, không CPU affinity hoặc môi trường chấm chuyên dụng; có nhiễu scheduling/background apps. Không diễn giải các chênh lệch nhỏ như có ý nghĩa thống kê.',
      f"Phần cứng: {env.get('cpu_model',env['processor'])}; {env['cpu_count']} logical CPUs; {env['platform']}. Sparrow/M4 dùng một separator worker. PackingSolver dùng binding/version và seed limitation đã ghi trong RESEARCH.md.",
      '', '## Số bộ hoàn chỉnh từng lượt','',
      '| Dataset | Seed | '+' | '.join(METHODS)+' |',
      '|---|---:|'+'---:|'*len(METHODS)]
    for (dataset,seed),r in pivot.iterrows():report.append(f'| {dataset} | {seed} | '+' | '.join(str(int(r[m])) if pd.notna(r[m]) else 'N/A' for m in METHODS)+' |')
    report+=['','## Các chỉ số tổng hợp','',
      '| Method | Sets trung bình | Sử dụng vải | WA trung bình (m²) | Runtime trung bình (s) | Runtime max (s) | Validity nội bộ | Gap tới U |',
      '|---|---:|---:|---:|---:|---:|---:|---:|']
    for m,r in agg.iterrows():report.append(f"| {m} | {r.mean_sets:.2f} | {r.mean_utilization*100:.2f}% | {r.mean_waste_mm2/1e6:.3f} | {r.mean_runtime:.3f} | {r.max_runtime:.3f} | {r.validity_rate*100:.1f}% | {r.mean_gap*100:.2f}% |")
    report+=['','## Ablation và diễn giải','']
    full=frame[frame.method=='M4'].set_index(['dataset','seed'])
    for method in ['M0','M1','M2','M3','no-set','no-repair','no-adaptive']:
        other=frame[frame.method==method].set_index(['dataset','seed'])
        delta=full.complete_sets-other.complete_sets
        report.append(f'- M4 so với {method}: chênh trung bình {delta.mean():+.2f} bộ; thắng/hòa/thua {int((delta>0).sum())}/{int((delta==0).sum())}/{int((delta<0).sum())} trên {len(delta)} cặp cùng dataset/seed.')
    report+=['',
      'Trong pilot này, no-adaptive có số bộ trung bình cao hơn full M4. Vì vậy chưa có bằng chứng scheduler adaptive cải thiện chất lượng; đây là hạn chế thực nghiệm cần cải tiến tiếp, không che bằng số liệu trung bình chọn lọc.',
      'Các ablation giải cùng fixed-container complete-set problem và dùng chung validator; xem ALGORITHM.md để biết cơ chế bị tắt. Lợi ích của mỗi cơ chế cần đánh giá trên nhiều instance, seed và ngân sách hơn; không kết luận tính mới hoặc vượt state-of-the-art từ pilot này.',
      'M3 có thể trả output rỗng hợp lệ nếu không tạo kịp target đầu tiên trong thời gian cho phép. Đây là kết quả n=0 đã đo, không phải dữ liệu thiếu; việc đó chưa chứng minh thuật toán PackingSolver không phù hợp. Native geometry/continuous-rotation và setup costs trong adapter cần profiling riêng trước khi so sánh ở ngân sách dài.',
      'Validity rate gồm output rỗng (n=0) theo đúng đề. Do đó đọc đồng thời số bộ, không xem 100% validity là 100% thành công xếp được bộ.',
      'Area upper bound U không tính khe cắt; optimality gap trong bảng là khoảng cách tới bound lỏng này, không phải gap tới optimum đã biết.',
      '', '## Tái lập và bằng chứng','',
      '- Raw: `'+a.folder+'/results.json`, `results.csv`, từng file method/seed gồm solution, metrics, events.',
      '- `environment.json` ghi phần cứng, seed, time limit, source hashes và engine binary hash. `summary.csv` và `complete-sets.csv` là tổng hợp bằng Pandas từ các phép đo này.',
      '- Split cố định seed 20261206: 600 development, 200 validation, 200 held-out. Chỉ 3 file đầu development được dùng trong pilot. Không benchmark/tune held-out.',
      '- `smoke` và `pilot-v1` là chẩn đoán `comparison_eligible=false`, bị loại khỏi UI comparative results và kết luận.',
      '- Kết quả public web worker + adapter nằm riêng ở `research/web-checker-sample.json`; không thay checker chung của pilot.',
      '- Tests và kiểm thử UI/CLI được ghi trong `research/verification.json`.',
      '', 'Lệnh thực tế:', '', '```text',
      '.venv/Scripts/python.exe scripts/benchmark.py --count 3 --time-limit 10 --seeds 42,123 --output research/benchmarks/pilot-final',
      '.venv/Scripts/python.exe scripts/report_benchmark.py research/benchmarks/pilot-final','```','']
    verification=ROOT/'research/verification.json'
    if verification.exists():
        default=json.loads(verification.read_text(encoding='utf8')).get('cli',{}).get('default_120_second_run')
        if default:
            m=default['metrics']
            report+=['## Kiểm tra riêng CLI mặc định 120 giây','',
              f"Trên development `set_000286.json`, `python solver.py input.json output.json` đạt {m['complete_sets']} bộ, utilization {m['utilization']*100:.2f}%, WA {m['waste_area']/1e6:.6f} m²; wall time toàn lệnh {default['wall_seconds']:.3f} giây, exit code {default['exit_code']}. Đây là một lượt smoke ngân sách dài, không gộp vào bảng so sánh 10 giây.",
              'Có Python audit guard chặn connect/DNS/urllib trong các tiến trình Python; binary Rust được kiểm tra source không chứa network API. Guard này không phải firewall hệ điều hành.',
              'Lời giải 24 bộ qua validator nội bộ và public web worker + rigidity adapter (`research/web-checker-default-cli.json`). Vẫn không phải chứng nhận submission checker chính thức. Thời gian này chỉ xác nhận trên máy local hiện tại.', '']
    (ROOT/'BENCHMARK.md').write_text('\n'.join(report),encoding='utf8')
    print(agg.to_string());print('\n',pivot.to_string())
if __name__=='__main__':main()
