// ===== C1 流动性冲击强度扫描（纯金融，无物理中断） =====
financialShockMultiplier = shockMultiplierValue;
shockEndTime = time() + 90;

traceln("C1 冲击触发 @t=" + time()
        + " | multiplier=" + financialShockMultiplier
        + " | endTime=" + shockEndTime);
