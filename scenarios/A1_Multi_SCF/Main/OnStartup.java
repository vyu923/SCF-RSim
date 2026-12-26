// ===== Scenario: A1_Multi | strategy: SCF_RSim =====
// Output path and identifiers for this batch. Replace the directory only.
csvPath = "/path/to/simulation_results/A1_Multi_SCFRSim_30runs.csv";
currentScenario = "A1_Multi";
currentStrategy = "SCF_RSim";

// Reset state so a previous run cannot leak in
financialShockMultiplier = 1.0;
shockEndTime = -1.0;

// ============================
// 1. 无标度网络生成 (Barabási-Albert)
// ============================
int m0 = 5;          // 初始节点数
int m = 2;           // 每个新节点连接数
int totalNodes = 100;

java.util.List<SCFNode> network = new java.util.ArrayList<>();

// 创建初始 m0 个节点
for (int i = 0; i < m0; i++) {
    SCFNode n = add_SCFNode();
    network.add(n);
}

// 初始节点全连接
for (int i = 0; i < m0; i++) {
    for (int j = i + 1; j < m0; j++) {
        connect(network.get(i), network.get(j));
    }
}

// 添加剩余节点（优先连接）
for (int i = m0; i < totalNodes; i++) {
    SCFNode newNode = add_SCFNode();
    // 计算当前网络总度数
    double sumDegree = 0;
    for (SCFNode n : network) {
        sumDegree += n.degree();
    }
    // 选择 m 个不同的目标节点
    java.util.List<SCFNode> targets = new java.util.ArrayList<>();
    for (int k = 0; k < m; k++) {
        double r = uniform(0, sumDegree);
        double cum = 0;
        SCFNode selected = null;
        for (SCFNode n : network) {
            cum += n.degree();
            if (cum >= r) {
                selected = n;
                break;
            }
        }
        if (selected != null && !targets.contains(selected)) {
            targets.add(selected);
            sumDegree -= selected.degree();
        }
    }
    // 建立连接
    for (SCFNode t : targets) {
        connect(newNode, t);
    }
    network.add(newNode);
}
traceln("无标度网络生成完成，节点总数：" + network.size());

// ============================
// 2. 写入 CSV 表头（仅当文件不存在时）
// ============================
java.io.File f = new java.io.File(csvPath);
if (!f.exists()) {
    try (java.io.FileWriter fw = new java.io.FileWriter(csvPath, false)) {
        fw.write("runId,scenario,strategy,time,nodeId,healthScore,orderFulfillmentRate,isDisrupted,liquidityRatio,effectiveLiquidity,financialShockMultiplier,degree\n");
        traceln("CSV 表头写入成功：" + csvPath);
    } catch (Exception e) {
        traceln("写入表头失败：" + e.getMessage());
    }
}
