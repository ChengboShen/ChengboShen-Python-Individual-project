
import math
from datetime import datetime
from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.dates as mdates


# ==================================================
# BasketVisualisation Class
# 购物篮数据可视化类
# ==================================================

class BasketVisualisation:

    def __init__(self, analytics):

        # Receive the existing analytics object
        # 接收已有的数据分析对象
        if analytics is None:
            raise ValueError("Analytics object is required.")

        self.analytics = analytics

        # Define consistent chart colours
        # 定义统一的图表配色
        self.blue = "#397AB8"
        self.teal = "#309786"
        self.dark_blue = "#23588E"
        self.light_blue = "#76A9D5"

    # ==================================================
    # Part 1: Common Helper Methods
    # 第一部分：公共辅助方法
    # ==================================================

    def _empty_chart(self, ax, title):

        # Display a message when no data is available
        # 没有数据时显示提示信息
        ax.set_title(title)

        ax.text(
            0.5,
            0.5,
            "No data available",
            ha="center",
            va="center",
            transform=ax.transAxes
        )

        ax.axis("off")

    def _format_chart(self, fig, ax, title):

        # Apply a consistent chart style
        # 应用统一的图表样式
        ax.set_title(
            title,
            fontsize=16,
            fontweight="bold",
            pad=20
        )

        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

        ax.set_axisbelow(True)

        fig.tight_layout()

    def save_chart(self, fig, file_path):

        # Create the output directory
        # 创建图表输出文件夹
        path = Path(file_path)

        path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        # Save the chart as a high-resolution PNG
        # 将图表保存为高清PNG图片
        fig.savefig(
            path,
            dpi=200,
            bbox_inches="tight",
            format="png",
            facecolor="white"
        )

        return path

    # ==================================================
    # Part 2: Top Purchased Items
    # 第二部分：热门商品横向柱状图
    # ==================================================

    def plot_top_items(self, limit=10):

        records = self.analytics.get_most_purchased_items(
            limit
        )

        fig, ax = plt.subplots(
            figsize=(10, max(6, len(records) * 0.4))
        )

        if not records:
            self._empty_chart(ax, "Top Purchased Items")
            return fig

        item_names = []
        purchase_counts = []

        # Extract product names and purchase frequencies
        # 提取商品名称及购买频率
        for item_name, count in records:

            item_names.append(item_name)
            purchase_counts.append(count)

        # Highlight the most frequently purchased item
        # 突出显示购买频率最高的商品
        colours = []

        for i in range(len(records)):

            if i == 0:
                colours.append(self.dark_blue)
            else:
                colours.append(self.light_blue)

        # Create a horizontal bar chart
        # 创建横向柱状图
        bars = ax.barh(
            item_names,
            purchase_counts,
            color=colours,
            height=0.65
        )

        # Display the highest-ranked item at the top
        # 将排名最高的商品显示在顶部
        ax.invert_yaxis()

        ax.bar_label(
            bars,
            padding=5,
            fmt="%d"
        )

        ax.set_xlabel("Purchase Records")
        ax.set_ylabel("Product")

        ax.set_xlim(
            0,
            max(purchase_counts) * 1.2
        )

        ax.grid(
            axis="x",
            alpha=0.2
        )

        self._format_chart(
            fig,
            ax,
            "Top Purchased Items"
        )

        return fig

    # ==================================================
    # Part 3: Monthly Activity
    # 第三部分：每月购买趋势双折线图
    # ==================================================

    def plot_monthly_activity(self):

        records = self.analytics.get_monthly_activity()

        fig, ax = plt.subplots(figsize=(12, 6))

        if not records:
            self._empty_chart(ax, "Monthly Purchase Activity")
            return fig

        months = []
        basket_counts = []
        purchase_counts = []

        # Extract monthly activity data
        # 提取每月购买活动数据
        for month, baskets, purchases in records:

            months.append(
                datetime.strptime(month, "%Y-%m")
            )

            basket_counts.append(baskets)
            purchase_counts.append(purchases)

        # Draw the purchase record trend
        # 绘制购买记录趋势
        ax.plot(
            months,
            purchase_counts,
            color=self.blue,
            marker="o",
            markersize=5,
            linewidth=2.2,
            label="Purchase Records"
        )

        # Add a light area below the purchase line
        # 在购买记录折线下添加浅色填充
        ax.fill_between(
            months,
            purchase_counts,
            color=self.blue,
            alpha=0.08
        )

        # Draw the basket activity trend
        # 绘制购物篮活动趋势
        ax.plot(
            months,
            basket_counts,
            color=self.teal,
            marker="s",
            markersize=5,
            linewidth=2.2,
            label="Baskets"
        )

        # Highlight the month with the most purchases
        # 标注购买记录数量最多的月份
        peak_index = purchase_counts.index(
            max(purchase_counts)
        )

        ax.annotate(
            f"Peak: {purchase_counts[peak_index]:,}",
            xy=(
                months[peak_index],
                purchase_counts[peak_index]
            ),
            xytext=(0, 18),
            textcoords="offset points",
            ha="center",
            fontweight="bold",
            color=self.dark_blue
        )

        # Format the date axis
        # 设置日期坐标轴格式
        ax.xaxis.set_major_formatter(
            mdates.DateFormatter("%Y-%m")
        )

        step = max(
            1,
            (len(months) + 11) // 12
        )

        ax.set_xticks(months[::step])

        ax.tick_params(
            axis="x",
            labelrotation=45
        )

        ax.set_xlabel("Month")
        ax.set_ylabel("Count")

        ax.set_ylim(
            0,
            max(purchase_counts) * 1.2
        )

        ax.legend(frameon=False)

        ax.grid(alpha=0.2)

        self._format_chart(
            fig,
            ax,
            "Monthly Purchase Activity"
        )

        return fig

    # ==================================================
    # Part 4: Most Active Members
    # 第四部分：最活跃会员哑铃图
    # ==================================================

    def plot_active_members(self, limit=10):

        records = self.analytics.get_most_active_members(
            limit
        )

        fig, ax = plt.subplots(
            figsize=(10, max(6, len(records) * 0.4))
        )

        if not records:
            self._empty_chart(ax, "Most Active Members")
            return fig

        member_ids = []
        basket_counts = []
        purchase_counts = []

        # Extract member activity data
        # 提取会员活跃度数据
        for member_id, baskets, purchases in records:

            member_ids.append(str(member_id))
            basket_counts.append(baskets)
            purchase_counts.append(purchases)

        positions = list(range(len(member_ids)))

        # Connect the two values for each member
        # 连接每个会员的两个统计指标
        for i in positions:

            ax.plot(
                [basket_counts[i], purchase_counts[i]],
                [i, i],
                color="#CBD5E1",
                linewidth=3,
                zorder=1
            )

        # Plot basket counts using circles
        # 使用圆形表示购物篮数量
        ax.scatter(
            basket_counts,
            positions,
            color=self.blue,
            s=90,
            label="Baskets",
            zorder=3
        )

        # Plot purchase counts using diamonds
        # 使用菱形表示购买记录数量
        ax.scatter(
            purchase_counts,
            positions,
            color=self.teal,
            marker="D",
            s=75,
            label="Purchase Records",
            zorder=4
        )

        # Display the numerical values
        # 显示实际统计数值
        for i in positions:

            ax.annotate(
                str(basket_counts[i]),
                (basket_counts[i], i),
                xytext=(-8, 0),
                textcoords="offset points",
                ha="right",
                va="center"
            )

            ax.annotate(
                str(purchase_counts[i]),
                (purchase_counts[i], i),
                xytext=(8, 0),
                textcoords="offset points",
                ha="left",
                va="center"
            )

        ax.set_yticks(positions)
        ax.set_yticklabels(member_ids)

        ax.invert_yaxis()

        ax.set_xlabel("Count")
        ax.set_ylabel("Member ID")

        ax.set_xlim(
            0,
            max(purchase_counts) * 1.25 + 1
        )

        ax.grid(
            axis="x",
            alpha=0.2
        )

        ax.legend(
            loc="upper center",
            bbox_to_anchor=(0.5, -0.12),
            ncol=2,
            frameon=False
        )

        self._format_chart(
            fig,
            ax,
            "Most Active Members"
        )

        return fig

    # ==================================================
    # Part 5: Basket Size Distribution
    # 第五部分：购物篮大小分布环形图
    # ==================================================

    def plot_basket_distribution(self):

        records = (
            self.analytics.get_basket_size_distribution()
        )

        fig, ax = plt.subplots(figsize=(10, 7))

        if not records:
            self._empty_chart(ax, "Basket Size Distribution")
            return fig

        # Group basket sizes for clearer presentation
        # 对购物篮大小进行分组，使图表更加清晰
        groups = {
            "1 item": 0,
            "2 items": 0,
            "3 items": 0,
            "4 items": 0,
            "5+ items": 0
        }

        for size, frequency in records:

            if size == 1:

                groups["1 item"] += frequency

            elif size <= 4:

                groups[str(size) + " items"] += frequency

            else:

                groups["5+ items"] += frequency

        # Assign a fixed colour to each group
        # 为每个购物篮大小分组设置颜色
        colour_map = {
            "1 item": "#94A3B8",
            "2 items": self.blue,
            "3 items": self.light_blue,
            "4 items": self.teal,
            "5+ items": "#DFA950"
        }

        labels = []
        frequencies = []
        colours = []

        # Exclude categories with zero frequency
        # 排除出现次数为零的分类
        for label, frequency in groups.items():

            if frequency > 0:

                labels.append(label)
                frequencies.append(frequency)
                colours.append(colour_map[label])

        total_baskets = sum(frequencies)

        # Create a donut chart
        # 创建环形图
        wedges, _ = ax.pie(
            frequencies,
            colors=colours,
            startangle=90,
            counterclock=False,
            wedgeprops={
                "width": 0.38,
                "edgecolor": "white",
                "linewidth": 2
            }
        )

        # Display the total number of baskets
        # 在圆环中心显示购物篮总数
        ax.text(
            0,
            0.08,
            f"{total_baskets:,}",
            ha="center",
            va="center",
            fontsize=26,
            fontweight="bold",
            color=self.dark_blue
        )

        ax.text(
            0,
            -0.15,
            "Total Baskets",
            ha="center",
            va="center",
            fontsize=12
        )

        # Calculate the percentage of each category
        # 计算每个分类的占比
        legend_labels = []

        for label, frequency in zip(labels, frequencies):

            percentage = frequency / total_baskets

            legend_labels.append(
                f"{label}: {frequency:,} ({percentage:.1%})"
            )

        # Display category names, counts and percentages
        # 显示分类名称、数量及百分比
        ax.legend(
            wedges,
            legend_labels,
            title="Basket Size (Purchase Records)",
            loc="center left",
            bbox_to_anchor=(1.0, 0.5),
            frameon=False
        )

        ax.set_title(
            "Basket Size Distribution",
            fontsize=16,
            fontweight="bold",
            pad=20
        )

        ax.set_aspect("equal")

        fig.tight_layout()

        return fig

    # ==================================================
    # Part 6: Item Co-occurrence Network
    # 第六部分：商品关联网络图
    # ==================================================

    def plot_item_network(
        self,
        item_name="whole milk",
        limit=5
    ):

        records = self.analytics.get_related_items(
            item_name,
            limit
        )

        item_name = " ".join(
            item_name.lower().split()
        )

        fig, ax = plt.subplots(figsize=(11, 8))

        if not records:

            self._empty_chart(
                ax,
                "Item Network: " + item_name
            )

            return fig

        number_of_items = len(records)

        maximum_weight = max(
            record[1] for record in records
        )

        # Draw related products around the central item
        # 将关联商品排列在中心商品周围
        for i in range(number_of_items):

            related_item, weight = records[i]

            angle = (
                2 * math.pi * i / number_of_items
                + math.pi / 2
            )

            x = math.cos(angle)
            y = math.sin(angle)

            # Adjust line width according to edge weight
            # 根据关联权重调整连线粗细
            line_width = (
                1 + 4 * weight / maximum_weight
            )

            # Draw the weighted edge
            # 绘制带权重的关联边
            ax.plot(
                [0, x],
                [0, y],
                color=self.blue,
                linewidth=line_width,
                alpha=0.5
            )

            # Display the edge weight
            # 显示商品共现次数
            ax.text(
                x * 0.55,
                y * 0.55,
                str(weight),
                ha="center",
                va="center",
                fontsize=11,
                bbox={
                    "boxstyle": "round,pad=0.3",
                    "facecolor": "white",
                    "edgecolor": "#CBD5E1"
                }
            )

            # Draw the related product node
            # 绘制关联商品节点
            ax.text(
                x,
                y,
                related_item,
                ha="center",
                va="center",
                fontsize=11,
                bbox={
                    "boxstyle": "round,pad=0.7",
                    "facecolor": "#DCEAF7",
                    "edgecolor": self.blue
                }
            )

        # Draw the central product node
        # 绘制中心商品节点
        ax.text(
            0,
            0,
            item_name,
            ha="center",
            va="center",
            color="white",
            fontsize=13,
            fontweight="bold",
            bbox={
                "boxstyle": "round,pad=0.9",
                "facecolor": self.dark_blue,
                "edgecolor": self.dark_blue
            }
        )

        ax.set_title(
            "Item Co-occurrence Network: " + item_name,
            fontsize=16,
            fontweight="bold",
            pad=20
        )

        # Explain the meaning of edge weights
        # 解释关联边权重的含义
        ax.text(
            0.5,
            0.02,
            "Edge weight = number of shared baskets",
            transform=ax.transAxes,
            ha="center",
            fontsize=10,
            color="#64748B"
        )

        ax.set_xlim(-1.7, 1.7)
        ax.set_ylim(-1.5, 1.5)

        ax.set_aspect("equal")

        ax.axis("off")

        fig.tight_layout()

        return fig
