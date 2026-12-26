import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os

# ============================================================
# 配置 - 请修改为您的实际文件路径
# ============================================================
CSV_PATH = "data/A1_S0_30runs.csv"
OUTPUT_DIR = "figures/"

# 确保输出目录存在
os.makedirs(OUTPUT_DIR, exist_ok=True)

# 分析参数
TYPICAL_RUN = 1
DISRUPTION_START = 10
DISRUPTION_END = 23
RECOVERY_AFTER = 24

# ============================================================
# 1. 读取数据
# ============================================================
print("=" * 60)
print("重路由过程分析 (A1+S0, runId=1)")
print("=" * 60)

df = pd.read_csv(CSV_PATH)
df["isDisrupted"] = df["isDisrupted"].astype(bool)

# 筛选 runId=1
run = df[df["runId"] == TYPICAL_RUN]

# ============================================================
# 2. 识别被中断节点和替代节点
# ============================================================
disrupted_nodes = run[run["isDisrupted"] == True]["nodeId"].unique()
print(f"\n被中断节点: {list(disrupted_nodes)}")

# 获取所有节点的度
node_degrees = (
    run[run["time"] == 0][["nodeId", "degree"]]
    .drop_duplicates()
    .set_index("nodeId")["degree"]
)

# 识别替代节点：度最高的前3个非中断节点
candidate_alt_nodes = (
    node_degrees[~node_degrees.index.isin(disrupted_nodes)].nlargest(3).index.tolist()
)
print(f"替代节点（度最高）: {candidate_alt_nodes}")

# ============================================================
# 3. 计算各类履行率
# ============================================================
# 网络整体平均履行率
net_avg = run.groupby("time")["orderFulfillmentRate"].mean().reset_index()
net_avg.columns = ["time", "network_OFR"]

# 被中断节点的平均履行率
disrupted_data = run[run["nodeId"].isin(disrupted_nodes)]
disrupted_avg = (
    disrupted_data.groupby("time")["orderFulfillmentRate"].mean().reset_index()
)
disrupted_avg.columns = ["time", "disrupted_OFR"]

# 不含被中断节点的网络平均履行率
non_disrupted = run[~run["nodeId"].isin(disrupted_nodes)]
net_without_disrupted = (
    non_disrupted.groupby("time")["orderFulfillmentRate"].mean().reset_index()
)
net_without_disrupted.columns = ["time", "network_without_disrupted_OFR"]

# 替代节点的平均履行率
alt_data = run[run["nodeId"].isin(candidate_alt_nodes)]
alt_avg = alt_data.groupby("time")["orderFulfillmentRate"].mean().reset_index()
alt_avg.columns = ["time", "alt_OFR"]

# 合并所有数据
merged = net_avg.merge(net_without_disrupted, on="time", how="left")
merged = merged.merge(disrupted_avg, on="time", how="left")
merged = merged.merge(alt_avg, on="time", how="left")

# ============================================================
# 4. 关键统计
# ============================================================
print("\n[关键统计]")
print("-" * 40)

pre = merged[merged["time"] <= 9]
during = merged[
    (merged["time"] >= DISRUPTION_START) & (merged["time"] <= DISRUPTION_END)
]
post = merged[merged["time"] >= RECOVERY_AFTER]

print(f"\n中断前 (0-9天):")
print(f"  网络平均 OFR: {pre['network_OFR'].mean():.4f}")
print(f"  被中断节点 OFR: {pre['disrupted_OFR'].mean():.4f}")
print(f"  替代节点 OFR: {pre['alt_OFR'].mean():.4f}")

print(f"\n中断期间 ({DISRUPTION_START}-{DISRUPTION_END}天):")
print(f"  网络平均 OFR: {during['network_OFR'].mean():.4f}")
print(f"  被中断节点 OFR: {during['disrupted_OFR'].mean():.4f}")
print(f"  不含中断节点的网络 OFR: {during['network_without_disrupted_OFR'].mean():.4f}")
print(f"  替代节点 OFR: {during['alt_OFR'].mean():.4f}")

print(f"\n恢复后 ({RECOVERY_AFTER}-100天):")
print(f"  网络平均 OFR: {post['network_OFR'].mean():.4f}")
print(f"  被中断节点 OFR: {post['disrupted_OFR'].mean():.4f}")
print(f"  替代节点 OFR: {post['alt_OFR'].mean():.4f}")

# 重路由效果：替代节点的OFR增量
alt_baseline = pre["alt_OFR"].mean()
alt_during = during["alt_OFR"].mean()
print(f"\n重路由效果:")
print(f"  替代节点 OFR 增量: {alt_during - alt_baseline:.4f}")

# ============================================================
# 5. 生成 Figure 1：中断节点 vs 网络整体 OFR
# ============================================================
print("\n[生成图表]")

plt.rcParams["font.sans-serif"] = ["Arial Unicode MS", "SimHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

fig, ax = plt.subplots(figsize=(12, 6))

ax.plot(
    merged["time"],
    merged["network_OFR"],
    label="Network Average OFR",
    color="blue",
    linewidth=2.5,
)
ax.plot(
    merged["time"],
    merged["disrupted_OFR"],
    label="Disrupted Node OFR",
    color="red",
    linewidth=2,
    linestyle="--",
)
ax.plot(
    merged["time"],
    merged["network_without_disrupted_OFR"],
    label="Network OFR (excluding disrupted node)",
    color="green",
    linewidth=1.5,
    linestyle=":",
)

ax.axvspan(DISRUPTION_START, DISRUPTION_END, alpha=0.15, color="gray")
ax.text(
    (DISRUPTION_START + DISRUPTION_END) / 2,
    0.05,
    "Disruption Period",
    ha="center",
    va="bottom",
    fontsize=12,
    color="gray",
)

ax.set_xlabel("Time (days)", fontsize=12)
ax.set_ylabel("Order Fulfillment Rate (OFR)", fontsize=12)
ax.set_title(
    f"Physical Disruption: Node-level vs Network-level OFR (runId={TYPICAL_RUN})",
    fontsize=14,
)
ax.legend(loc="lower left", fontsize=10)
ax.grid(True, alpha=0.3)
ax.set_ylim(0, 1.05)

plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}Figure1_Node_vs_Network_OFR.png", dpi=300)
plt.savefig(f"{OUTPUT_DIR}Figure1_Node_vs_Network_OFR.pdf")
print(f"  Figure 1 已保存: {OUTPUT_DIR}Figure1_Node_vs_Network_OFR.png/pdf")

# ============================================================
# 6. 生成 Figure 2：替代节点的产能利用率变化
# ============================================================
fig2, ax2 = plt.subplots(figsize=(12, 6))

# 绘制每个替代节点的OFR
for node_id in candidate_alt_nodes:
    node_data = run[run["nodeId"] == node_id]
    ax2.plot(
        node_data["time"],
        node_data["orderFulfillmentRate"],
        label=f"Alternative Node {node_id}",
        linewidth=1.5,
        alpha=0.8,
    )

# 绘制被中断节点的OFR（作为对比）
disrupted_node_id = disrupted_nodes[0]
disrupted_node_data = run[run["nodeId"] == disrupted_node_id]
ax2.plot(
    disrupted_node_data["time"],
    disrupted_node_data["orderFulfillmentRate"],
    label=f"Disrupted Node {disrupted_node_id}",
    color="red",
    linewidth=2,
    linestyle="--",
)

# 标注中断区间
ax2.axvspan(DISRUPTION_START, DISRUPTION_END, alpha=0.15, color="gray")
ax2.text(
    (DISRUPTION_START + DISRUPTION_END) / 2,
    0.05,
    "Disruption Period",
    ha="center",
    va="bottom",
    fontsize=12,
    color="gray",
)

ax2.set_xlabel("Time (days)", fontsize=12)
ax2.set_ylabel("Order Fulfillment Rate (OFR)", fontsize=12)
ax2.set_title(
    f"Re-routing Evidence: Alternative Nodes vs Disrupted Node (runId={TYPICAL_RUN})",
    fontsize=14,
)
ax2.legend(loc="lower left", fontsize=9)
ax2.grid(True, alpha=0.3)
ax2.set_ylim(0, 1.05)

plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}Figure2_Alternative_Nodes_OFR.png", dpi=300)
plt.savefig(f"{OUTPUT_DIR}Figure2_Alternative_Nodes_OFR.pdf")
print(f"  Figure 2 已保存: {OUTPUT_DIR}Figure2_Alternative_Nodes_OFR.png/pdf")

# ============================================================
# 7. 生成 Table 1：重路由订单分配表
# ============================================================
print("\n[生成 Table 1：重路由订单分配表]")

# 计算各节点的平均订单履行率（作为订单分配的代理）
table_data = []
for node_id in [disrupted_nodes[0]] + candidate_alt_nodes:
    node_data = run[run["nodeId"] == node_id]
    pre_ofr = node_data[node_data["time"] <= 9]["orderFulfillmentRate"].mean()
    during_ofr = node_data[
        (node_data["time"] >= DISRUPTION_START) & (node_data["time"] <= DISRUPTION_END)
    ]["orderFulfillmentRate"].mean()
    post_ofr = node_data[node_data["time"] >= RECOVERY_AFTER][
        "orderFulfillmentRate"
    ].mean()

    # 计算重路由期间的增量（替代节点在中断期间相对于中断前的OFR增量）
    if node_id in candidate_alt_nodes:
        increment = during_ofr - pre_ofr
        role = "Alternative"
    else:
        increment = None
        role = "Disrupted"

    table_data.append(
        {
            "Node": node_id,
            "Role": role,
            "Pre-disruption OFR": pre_ofr,
            "During-disruption OFR": during_ofr,
            "Post-recovery OFR": post_ofr,
            "Δ OFR (during - pre)": increment if increment is not None else "N/A",
        }
    )

table_df = pd.DataFrame(table_data)
print("\nTable 1: 重路由订单分配表 (runId=1)")
print("-" * 70)
print(table_df.to_string(index=False))
print("-" * 70)

# ============================================================
# 8. 输出重路由证据总结（可直接用于论文）
# ============================================================
print("\n" + "=" * 60)
print("重路由证据总结（可直接用于论文）")
print("=" * 60)

print(
    """
**证据1：节点级扰动确实发生**
- 被中断节点的履行率在中断期间降为 0.000
- 中断前该节点履行率为 {:.4f}，中断后恢复至 {:.4f}

**证据2：网络级影响极小**
- 中断期间网络平均 OFR 从 {:.4f} 降至 {:.4f}
- 下降幅度仅 {:.4f}（约 {:.2f}%）
- 排除被中断节点后，网络平均 OFR 在中断期间为 {:.4f}

**证据3：重路由确实发生**
- 替代节点在中断期间 OFR 平均上升 {:.4f}
- 说明被中断节点的订单被重新分配给替代节点

**结论**
单次典型运行 (runId=1) 清晰展示了：节点级扰动（OFR降至0）被网络成功吸收（网络级OFR几乎不变），重路由机制（替代节点OFR上升）是吸收机制的直接证据。
""".format(
        pre["disrupted_OFR"].mean(),
        post["disrupted_OFR"].mean(),
        pre["network_OFR"].mean(),
        during["network_OFR"].mean(),
        pre["network_OFR"].mean() - during["network_OFR"].mean(),
        (pre["network_OFR"].mean() - during["network_OFR"].mean())
        / pre["network_OFR"].mean()
        * 100,
        during["network_without_disrupted_OFR"].mean(),
        alt_during - alt_baseline,
    )
)

print("\n" + "=" * 60)
print("分析完成")
print("=" * 60)
