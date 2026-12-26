import pandas as pd

# ============================================================
# 配置
# ============================================================
csv_path = "data/A1_Multi_SCFRSim_30runs.csv"  # 请修改

EXPECTED_RUNS = 30
NODES = 100
DAYS = 101
EXPECTED_ROWS_PER_RUN = NODES * DAYS  # 10100
EXPECTED_TOTAL_ROWS = EXPECTED_RUNS * EXPECTED_ROWS_PER_RUN  # 303000（不含表头）

# ============================================================
# 读取数据
# ============================================================
df = pd.read_csv(csv_path)
df["isDisrupted"] = df["isDisrupted"].astype(bool)

print("=" * 60)
print("A1_Multi+SCF-RSim 数据验证")
print("=" * 60)

# ============================================================
# 1. 基本完整性检查
# ============================================================
print("\n[1] 基本完整性检查")
print(f"数据行数（不含表头）: {len(df)}")
print(f"预期数据行数: {EXPECTED_TOTAL_ROWS}")

assert len(df) == EXPECTED_TOTAL_ROWS, (
    f"❌ 数据行数异常：{len(df)}，预期 {EXPECTED_TOTAL_ROWS}"
)
print("✅ 数据行数正确（含表头共 {} 行）".format(len(df) + 1))

# ============================================================
# 2. runId 分布检查
# ============================================================
print("\n[2] runId 分布检查")
run_counts = df.groupby("runId").size()

assert len(run_counts) == EXPECTED_RUNS, (
    f"❌ runId 数量异常：{len(run_counts)}，预期 {EXPECTED_RUNS}"
)
print(f"✅ runId 数量: {len(run_counts)}（1~30 齐全）")

all_correct = True
for rid in range(1, EXPECTED_RUNS + 1):
    if rid not in run_counts.index:
        print(f"❌ runId {rid} 缺失")
        all_correct = False
    elif run_counts[rid] != EXPECTED_ROWS_PER_RUN:
        print(
            f"❌ runId {rid} 行数异常：{run_counts[rid]}，预期 {EXPECTED_ROWS_PER_RUN}"
        )
        all_correct = False

if all_correct:
    print(f"✅ 每个 runId 都有 {EXPECTED_ROWS_PER_RUN} 行数据")

# ============================================================
# 3. 重复记录检查
# ============================================================
print("\n[3] 重复记录检查")
duplicates = df.duplicated(subset=["runId", "time", "nodeId"]).sum()
if duplicates == 0:
    print("✅ 无重复记录")
else:
    print(f"❌ 存在 {duplicates} 条重复记录")

# ============================================================
# 4. 策略列检查
# ============================================================
print("\n[4] 策略列检查")
strategies = df["strategy"].unique()
if len(strategies) == 1 and strategies[0] == "SCF_RSim":
    print("✅ 策略列为 SCF_RSim")
else:
    print(f"⚠️ 策略列异常：{strategies}")

# ============================================================
# 5. 场景列检查
# ============================================================
print("\n[5] 场景列检查")
scenarios = df["scenario"].unique()
if len(scenarios) == 1 and scenarios[0] == "A1_Multi":
    print("✅ 场景列为 A1_Multi")
else:
    print(f"⚠️ 场景列异常：{scenarios}")

# ============================================================
# 6. 中断逻辑检查（每个 runId）
# ============================================================
print("\n[6] 中断逻辑检查")
errors = []

for rid in range(1, EXPECTED_RUNS + 1):
    run = df[df["runId"] == rid]
    disrupted = run[run["isDisrupted"] == True]

    # 检查是否有节点被中断
    if len(disrupted) == 0:
        errors.append(f"runId {rid}: 未找到被中断的节点")
        continue

    # 检查首次中断时间是否为 10
    first_time = disrupted["time"].min()
    if first_time != 10:
        errors.append(f"runId {rid}: 首次中断时间 {first_time}，预期 10")
        continue

    # 检查被中断的节点数量是否为 3
    nodes = disrupted["nodeId"].unique()
    if len(nodes) != 3:
        errors.append(f"runId {rid}: 被中断节点数量 {len(nodes)}，预期 3")
        continue

    # 检查每个被中断节点在中断期间履行率是否为 0
    for target in nodes:
        node_data = run[run["nodeId"] == target]
        interrupted_period = node_data[node_data["isDisrupted"] == True]
        if (interrupted_period["orderFulfillmentRate"] != 0).any():
            errors.append(f"runId {rid}: 节点 {target} 中断期间履行率不全为 0")
            break

    # 检查恢复后履行率是否与中断前最后一天一致（抽查第一个节点）
    target = nodes[0]
    node_data = run[run["nodeId"] == target]
    pre = node_data[node_data["time"] == 9]["orderFulfillmentRate"].values
    if len(pre) == 0:
        errors.append(f"runId {rid}: 未找到 time=9 的数据")
        continue
    recovered = node_data[
        (node_data["isDisrupted"] == False) & (node_data["time"] >= 24)
    ]
    if len(recovered) == 0:
        errors.append(f"runId {rid}: 未找到恢复后数据")
        continue
    recovered_avg = recovered["orderFulfillmentRate"].mean()
    if abs(recovered_avg - pre[0]) / pre[0] > 0.05:
        errors.append(
            f"runId {rid}: 恢复后履行率 {recovered_avg:.3f} 与中断前 {pre[0]:.3f} 偏差 >5%"
        )

if len(errors) == 0:
    print(
        "✅ 所有 runId 中断逻辑正常（3个节点同时中断，触发时间=10，中断期间履行率=0）"
    )
else:
    print("❌ 发现以下中断逻辑问题：")
    for err in errors:
        print(f"   {err}")

# ============================================================
# 7. 网络整体履行率趋势检查（抽查 runId=1）
# ============================================================
print("\n[7] 网络整体履行率趋势检查（抽查 runId=1）")
run = df[df["runId"] == 1]
net = run.groupby("time")["orderFulfillmentRate"].mean()
pre = net.loc[:9].mean()
during = net.loc[10:23].mean()
post = net.loc[24:30].mean()
print(f"  中断前: {pre:.4f}, 中断期间: {during:.4f}, 恢复后: {post:.4f}")
if during < pre and post > during:
    print("  ✅ 趋势正确（下降后回升）")
else:
    print("  ⚠️ 趋势异常")

# ============================================================
# 8. 汇总统计
# ============================================================
print("\n[8] 汇总统计")
print(f"文件路径: {csv_path}")
print(f"总行数（含表头）: {len(df) + 1}")
print(f"runId 范围: {df['runId'].min()} ~ {df['runId'].max()}")
print(f"时间范围: {df['time'].min()} ~ {df['time'].max()}")
print(f"节点数: {df['nodeId'].nunique()}")

# ============================================================
# 最终结论
# ============================================================
print("\n" + "=" * 60)
print("验证结论")
print("=" * 60)

if (
    len(df) == EXPECTED_TOTAL_ROWS
    and len(run_counts) == EXPECTED_RUNS
    and duplicates == 0
    and len(errors) == 0
):
    print("✅ A1_Multi+SCF-RSim 30次数据全部通过验证！")
    print("   数据可用于论文统计分析。")
else:
    print("⚠️ 部分检查未通过，请查看上述错误信息。")
