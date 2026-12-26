// Extracted verbatim from SCF_RSim_v2_final.alp (AnyLogic 8.9.8)
// Agent: SCFNode | Element: Function getHealthScore

Main main = (Main) getRootAgent();
double invRatio = Math.min(1.0, inventory / 1000.0); // 请根据实际库存量级调整
return 0.4 * orderFulfillmentRate + 0.3 * invRatio + 0.3 * getEffectiveLiquidity();
