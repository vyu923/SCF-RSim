// Extracted verbatim from SCF_RSim_v2_final.alp (AnyLogic 8.9.8)
// Agent: SCFNode | Element: Event dailyUpdate -> Action

// ========== 1. 中断状态处理 ==========
if (isDisrupted) {
    disruptedDaysLeft--;
    if (disruptedDaysLeft <= 0) {
        isDisrupted = false;
        traceln(getName() + " recovered at " + getTime());
    } else {
        orderFulfillmentRate = 0;
        traceln(getName() + " DISRUPTED (" + disruptedDaysLeft + " days left)");
    }
    recordData();   // 中断期间也要记录数据
    return;
}

// ========== 2. 收集下游需求 ==========
totalDemand = 0;
for (SCFNode downstream : downstreamList) {
    totalDemand += 100;   // 简化：每个下游固定需求100
}
if (downstreamList.isEmpty()) {
    totalDemand = 500 + 100 * Math.sin(getTime() / 30);   // 零售商需求波动
}

// ========== 3. 向上游发送订单（平均分配） ==========
if (totalDemand > 0 && !upstreamList.isEmpty()) {
    double orderPerUpstream = totalDemand / upstreamList.size();
    for (SCFNode u : upstreamList) {
        u.receiveOrder(orderPerUpstream);
    }
}

// ========== 4. 生产（制造商） ==========
if (productionCapacity > 0) {
    double produced = Math.min(productionCapacity, totalDemand);
    inventory += produced;
}

// ========== 5. 履行下游订单（修改版：订单履行率受有效流动性影响） ==========
double toShip = Math.min(inventory, totalDemand);
double liquidityFactor = Math.min(1.0, getEffectiveLiquidity() / normalLiquidityRatio);   // = M * (liquidityRatio / initial); capped at 1
double actualToShip = toShip * liquidityFactor;
double shipRatio = (totalDemand > 0) ? actualToShip / totalDemand : 1.0;
inventory -= actualToShip;
orderFulfillmentRate = shipRatio;

// ========== 6. 策略干预（SCF-RSim 特有） ==========
Main main = (Main) getRootAgent();
if (main.currentStrategy.equals("SCF_RSim") && !isDisrupted && getHealthScore() < 0.6) {
    liquidityRatio = Math.min(0.8, liquidityRatio + 0.1);
    if (main.DEBUG) traceln(getName() + " liquidity boosted to " + liquidityRatio);
}

// ========== 7. 输出日志（批量实验时可注释掉） ==========
if (main.DEBUG) {
    traceln(getName() + " T=" + getTime() + " H=" + String.format("%.3f", getHealthScore())
            + " F=" + String.format("%.2f", orderFulfillmentRate));
}

// ========== 8. 记录数据到文件 ==========
recordData();
