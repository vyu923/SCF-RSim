import pandas as pd
import numpy as np
from scipy import stats

# ============================================================
# 1. 配置文件路径
# ============================================================
PATHS = {
    "A1+S0": "data/A1_S0_30runs.csv",
    "A1+SCF-RSim": "data/A1_SCFRSim_30runs2.csv",
    "A1_Hub+S0": "data/A1_Hub_S0_30runs.csv",
    "A1_Hub+SCF-RSim": "data/A1_Hub_SCFRSim_30runs.csv",
    "A1_Multi+S0": "data/A1_Multi_S0_30runs.csv",
    "A1_Multi+SCF-RSim": "data/A1_Multi_SCFRSim_30runs.csv",
    "C1+S0": "data/C1_S0_30runs2.csv",
    "C1+SCF-RSim": "data/C1_SCFRSim_30runs2.csv",
    "C1_Plus+S0": "data/C1_Plus_S0_30runs.csv",
    "C1_Plus+SCF-RSim": "data/C1_Plus_SCFRSim_30runs.csv",
}

# ============================================================
# 2. 固定参数
# ============================================================
DISRUPTION_DAY = 10  # 中断开始时间
SIM_END = 100  # 仿真结束时间
RECOVERY_THRESHOLD = 0.95  # 恢复阈值（基线水平的95%）
N_RUNS = 30  # 每组重复次数

# ============================================================
# 3. 核心计算函数
# ============================================================


def trapz(y, x):
    """梯形积分（兼容不同 numpy 版本）"""
    if hasattr(np, "trapezoid"):
        return np.trapezoid(y, x)
    else:
        return np.trapz(y, x)


def calc_metrics(run_data):
    """
    计算单次运行的韧性损失和恢复时间
    - run_data: 某一次运行（runId）的所有节点数据
    - 返回: (韧性损失, 恢复时间)
    """
    # 计算网络整体平均履行率（所有节点）
    net = run_data.groupby("time")["orderFulfillmentRate"].mean().reset_index()
    t = net["time"].values
    perf = net["orderFulfillmentRate"].values

    # 基线：中断前（0~9天）的平均履行率
    baseline = perf[(t >= 0) & (t <= 9)].mean()
    target = baseline * RECOVERY_THRESHOLD

    # 恢复时间：首次达到 target 的时间
    rec_time = SIM_END
    for i in range(len(t)):
        if t[i] >= DISRUPTION_DAY and perf[i] >= target:
            # 线性插值，精确计算恢复时刻
            if i > 0 and perf[i - 1] < target:
                slope = (perf[i] - perf[i - 1]) / (t[i] - t[i - 1])
                rec_time = (
                    t[i - 1] + (target - perf[i - 1]) / slope if slope > 0 else t[i]
                )
            else:
                rec_time = t[i]
            break
    rec_duration = rec_time - DISRUPTION_DAY

    # 韧性损失：基线到实际履行率之间的积分面积
    mask = (t >= DISRUPTION_DAY) & (t <= rec_time)
    t_sub = t[mask].copy()
    perf_sub = perf[mask].copy()
    if rec_time not in t_sub:
        t_sub = np.append(t_sub, rec_time)
        perf_sub = np.append(perf_sub, target)
    loss = trapz(baseline - perf_sub, t_sub)
    loss = max(0, loss)  # 防止负值

    return loss, rec_duration


def analyze_scenario(path):
    """
    分析单个场景的30次重复运行
    - 返回 DataFrame: 包含 runId, loss, recovery
    """
    df = pd.read_csv(path)
    results = []
    for rid in range(1, N_RUNS + 1):
        run_data = df[df["runId"] == rid]
        loss, rec = calc_metrics(run_data)
        results.append([rid, loss, rec])
    return pd.DataFrame(results, columns=["runId", "loss", "recovery"])


# ============================================================
# 4. 执行全部场景分析
# ============================================================
print("=" * 80)
print("全部10组实验韧性指标统计")
print("=" * 80)

stats_table = []  # 用于存储最终汇总数据

for name, path in PATHS.items():
    res = analyze_scenario(path)
    loss_mean = res["loss"].mean()
    loss_std = res["loss"].std()
    rec_mean = res["recovery"].mean()
    rec_std = res["recovery"].std()
    stats_table.append([name, loss_mean, loss_std, rec_mean, rec_std])

    print(f"\n{name}:")
    print(f"  韧性损失: {loss_mean:.4f} ± {loss_std:.4f}")
    print(f"  恢复时间: {rec_mean:.1f} ± {rec_std:.1f} 天")

# ============================================================
# 5. 输出论文表格
# ============================================================
print("\n" + "=" * 80)
print("论文表格（可直接使用）")
print("=" * 80)
print("| Scenario | Resilience Loss (Mean ± Std) | Recovery Time (Mean ± Std) |")
print("|----------|------------------------------|----------------------------|")
for row in stats_table:
    print(f"| {row[0]} | {row[1]:.4f} ± {row[2]:.4f} | {row[3]:.1f} ± {row[4]:.1f} |")
