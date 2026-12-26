// Extracted verbatim from SCF_RSim_v2_final.alp (AnyLogic 8.9.8)
// Agent: SCFNode | Element: Function recordData

Main main = (Main) getRootAgent();
int runId = main.runId;
String scenario = main.currentScenario;
String strategy = main.currentStrategy;
try (java.io.FileWriter fw = new java.io.FileWriter(main.csvPath, true)) {
    fw.write(runId + "," + scenario + "," + strategy + "," 
             + getTime() + "," + getName() + "," 
             + getHealthScore() + "," + orderFulfillmentRate + "," 
             + isDisrupted + "," + liquidityRatio + "," 
             + getEffectiveLiquidity() + "," + main.financialShockMultiplier + "," 
             + degree() + "\n");
} catch (Exception e) {
    traceln("写入CSV失败: " + e.getMessage());
}
