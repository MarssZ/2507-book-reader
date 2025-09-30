"""
多因子收益率分解模型 (公式 3-16) 的完整演示

公式: r_n(t) = Σ_k X_{n,k}(t) · b_k(t) + u_n(t)

其中:
- r_n(t): 股票n的超额收益率
- X_{n,k}(t): 股票n对因子k的暴露度 (事前可知)
- b_k(t): 因子k的收益率 (事后通过回归估计)
- u_n(t): 股票n的特异收益率 (无法被因子解释的部分)
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression
import seaborn as sns

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei']
plt.rcParams['axes.unicode_minus'] = False


class MultiFactorModel:
    """多因子风险模型"""

    def __init__(self, n_stocks=100, n_factors=5, factor_names=None):
        """
        初始化模型

        参数:
        - n_stocks: 股票数量
        - n_factors: 因子数量
        - factor_names: 因子名称列表
        """
        self.n_stocks = n_stocks
        self.n_factors = n_factors

        if factor_names is None:
            self.factor_names = [
                "大盘股因子", "银行业因子", "价值因子",
                "动量因子", "波动率因子"
            ][:n_factors]
        else:
            self.factor_names = factor_names

        self.stock_names = [f"股票{i+1}" for i in range(n_stocks)]

    def generate_factor_exposures(self, seed=42):
        """
        生成因子暴露度矩阵 X (事前可观测)

        返回: X (n_stocks × n_factors)

        设计思路:
        - 第1个因子(规模): 标准化的市值排名
        - 第2个因子(行业): 0/1变量,假设40%的股票属于某行业
        - 第3-5个因子(风格): 标准化的连续变量
        """
        np.random.seed(seed)
        X = np.zeros((self.n_stocks, self.n_factors))

        # 因子1: 规模因子 (标准化)
        market_caps = np.random.lognormal(10, 2, self.n_stocks)
        X[:, 0] = (market_caps - market_caps.mean()) / market_caps.std()

        # 因子2: 行业因子 (0/1变量)
        X[:, 1] = np.random.choice([0, 1], size=self.n_stocks, p=[0.6, 0.4])

        # 因子3-5: 风格因子 (标准化)
        for i in range(2, self.n_factors):
            raw_exposure = np.random.randn(self.n_stocks)
            X[:, i] = (raw_exposure - raw_exposure.mean()) / raw_exposure.std()

        self.X = pd.DataFrame(X,
                             columns=self.factor_names,
                             index=self.stock_names)
        return self.X

    def generate_factor_returns(self, seed=43):
        """
        生成因子收益率 b_k(t)

        注意: 这是"真实"的因子收益率,实际中需要通过回归估计
        """
        np.random.seed(seed)

        # 不同因子有不同的预期收益和波动率
        factor_means = np.array([0.02, 0.05, 0.01, 0.03, -0.01])[:self.n_factors]
        factor_stds = np.array([0.03, 0.08, 0.04, 0.06, 0.05])[:self.n_factors]

        self.b_true = np.random.normal(factor_means, factor_stds)

        return pd.Series(self.b_true,
                        index=self.factor_names,
                        name="因子收益率(真实)")

    def generate_specific_returns(self, seed=44):
        """
        生成特异收益率 u_n(t)

        假设: 特异收益率相互独立,均值为0
        """
        np.random.seed(seed)

        # 不同股票有不同的特异波动率
        specific_vols = np.random.uniform(0.05, 0.15, self.n_stocks)
        self.u = np.random.normal(0, specific_vols)

        return pd.Series(self.u,
                        index=self.stock_names,
                        name="特异收益率")

    def calculate_stock_returns(self):
        """
        计算股票收益率: r_n = Σ X_{n,k} · b_k + u_n
        """
        # 矩阵乘法: (n_stocks × n_factors) @ (n_factors,) = (n_stocks,)
        factor_component = self.X.values @ self.b_true

        self.r = factor_component + self.u

        return pd.DataFrame({
            "因子贡献": factor_component,
            "特异贡献": self.u,
            "总收益率": self.r
        }, index=self.stock_names)

    def estimate_factor_returns(self):
        """
        从股票收益率反推因子收益率 (横截面回归)

        这是实际应用中的核心步骤:
        已知: r_n, X_{n,k}
        求解: b_k (使得 Σ(r_n - Σ X_{n,k}·b_k)^2 最小)
        """
        # 使用最小二乘回归
        model = LinearRegression(fit_intercept=False)
        model.fit(self.X.values, self.r)

        self.b_estimated = model.coef_
        self.u_estimated = self.r - self.X.values @ self.b_estimated

        # 对比真实值和估计值
        comparison = pd.DataFrame({
            "真实值": self.b_true,
            "估计值": self.b_estimated,
            "误差": self.b_estimated - self.b_true
        }, index=self.factor_names)

        return comparison

    def decompose_single_stock(self, stock_idx=0):
        """
        分解单只股票的收益率来源
        """
        stock_name = self.stock_names[stock_idx]
        exposures = self.X.iloc[stock_idx]

        # 计算每个因子的贡献
        contributions = exposures * self.b_true

        result = pd.DataFrame({
            "暴露度 X": exposures,
            "因子收益率 b": self.b_true,
            "贡献 (X·b)": contributions
        }, index=self.factor_names)

        result.loc["特异收益", :] = [np.nan, np.nan, self.u[stock_idx]]
        result.loc["总收益率", :] = [np.nan, np.nan, self.r[stock_idx]]

        return result


def visualize_results(model, stock_idx=0):
    """可视化结果"""

    # 1. 因子收益率估计精度
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))

    # 子图1: 因子收益率对比
    comparison = model.estimate_factor_returns()
    ax = axes[0, 0]
    x = np.arange(len(model.factor_names))
    width = 0.35
    ax.bar(x - width/2, comparison["真实值"], width, label="真实值", alpha=0.8)
    ax.bar(x + width/2, comparison["估计值"], width, label="估计值", alpha=0.8)
    ax.set_xlabel("因子")
    ax.set_ylabel("收益率")
    ax.set_title("因子收益率: 真实值 vs 估计值")
    ax.set_xticks(x)
    ax.set_xticklabels(model.factor_names, rotation=30, ha="right")
    ax.legend()
    ax.grid(axis='y', alpha=0.3)

    # 子图2: 单只股票收益率分解
    ax = axes[0, 1]
    decomp = model.decompose_single_stock(stock_idx)
    contributions = decomp.loc[model.factor_names, "贡献 (X·b)"]
    specific = decomp.loc["特异收益", "贡献 (X·b)"]

    colors = plt.cm.Set3(np.linspace(0, 1, len(contributions)))
    bars = ax.bar(range(len(contributions)), contributions, color=colors, alpha=0.8)
    ax.bar(len(contributions), specific, color='red', alpha=0.6, label="特异收益")

    ax.set_xlabel("因子")
    ax.set_ylabel("收益率贡献")
    ax.set_title(f"{model.stock_names[stock_idx]} 的收益率分解")
    ax.set_xticks(range(len(contributions) + 1))
    ax.set_xticklabels(list(contributions.index) + ["特异"], rotation=30, ha="right")
    ax.axhline(y=0, color='k', linestyle='-', linewidth=0.5)
    ax.legend()
    ax.grid(axis='y', alpha=0.3)

    # 子图3: 收益率散点图 (因子贡献 vs 总收益)
    ax = axes[1, 0]
    returns_df = model.calculate_stock_returns()
    ax.scatter(returns_df["因子贡献"], returns_df["总收益率"], alpha=0.6)
    ax.plot([-0.2, 0.3], [-0.2, 0.3], 'r--', label="y=x")
    ax.set_xlabel("因子贡献部分")
    ax.set_ylabel("总收益率")
    ax.set_title("因子贡献 vs 总收益率")
    ax.legend()
    ax.grid(alpha=0.3)

    # 子图4: 特异收益率分布
    ax = axes[1, 1]
    ax.hist(model.u, bins=30, alpha=0.7, edgecolor='black')
    ax.axvline(x=0, color='r', linestyle='--', linewidth=2, label="均值=0")
    ax.set_xlabel("特异收益率")
    ax.set_ylabel("频数")
    ax.set_title("特异收益率分布 (应该接近均值为0)")
    ax.legend()
    ax.grid(axis='y', alpha=0.3)

    plt.tight_layout()
    plt.savefig("D:/MarssPython/2507-book-reader/tests/factor_model_results.png", dpi=150)
    print("\n图表已保存至: tests/factor_model_results.png")
    plt.show()


def main():
    """主函数"""
    print("=" * 60)
    print("多因子收益率分解模型 (公式 3-16) 演示")
    print("=" * 60)

    # 创建模型
    model = MultiFactorModel(n_stocks=100, n_factors=5)

    # 步骤1: 生成因子暴露度 (事前可知)
    print("\n[步骤1] 生成因子暴露度矩阵 X")
    X = model.generate_factor_exposures()
    print(X.head())
    print(f"\n形状: {X.shape} (100只股票 × 5个因子)")

    # 步骤2: 生成因子收益率 (真实值, 实际中未知)
    print("\n[步骤2] 生成因子收益率 b_k (真实值)")
    b_true = model.generate_factor_returns()
    print(b_true)

    # 步骤3: 生成特异收益率
    print("\n[步骤3] 生成特异收益率 u_n")
    u = model.generate_specific_returns()
    print(f"特异收益率统计: 均值={u.mean():.4f}, 标准差={u.std():.4f}")

    # 步骤4: 计算股票收益率
    print("\n[步骤4] 计算股票收益率 r_n = Σ X·b + u")
    returns = model.calculate_stock_returns()
    print(returns.head(10))

    # 步骤5: 从收益率反推因子收益率 (横截面回归)
    print("\n[步骤5] 从股票收益率估计因子收益率 (横截面回归)")
    comparison = model.estimate_factor_returns()
    print(comparison)
    print(f"\n估计精度: 平均绝对误差 = {comparison['误差'].abs().mean():.4f}")

    # 步骤6: 分解单只股票
    print("\n[步骤6] 分解 '股票1' 的收益率来源")
    decomp = model.decompose_single_stock(stock_idx=0)
    print(decomp)

    # 可视化
    print("\n[步骤7] 生成可视化图表...")
    visualize_results(model, stock_idx=0)

    print("\n" + "=" * 60)
    print("演示完成!")
    print("=" * 60)


if __name__ == "__main__":
    main()