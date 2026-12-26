// Extracted verbatim from SCF_RSim_v2_final.alp (AnyLogic 8.9.8)
// Agent: SCFNode | Element: On startup

// ========== 初始化：保存原始流动性（用于金融传染恢复） ==========
normalLiquidityRatio = liquidityRatio;

// 如果需要其他初始化（例如设置初始健康评分或库存），可以在此添加，
// 但请注意：不要进行需求收集、订单发送、生产、履行、策略干预等日常运营逻辑，
// 也不要调用 recordData()。
