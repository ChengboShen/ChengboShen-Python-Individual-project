
import sqlite3
from pathlib import Path
from tempfile import TemporaryDirectory

import matplotlib

# Use a non-interactive backend for testing
# 测试时使用非交互式绘图后端
matplotlib.use("Agg")

import matplotlib.pyplot as plt

from database_manager import DatabaseManager
from basket_repository import BasketRepository
from basket_analytics import BasketAnalytics
from basket_visualisation import BasketVisualisation


# ==================================================
# Test Helper Functions
# 测试辅助函数
# ==================================================

def check_result(condition, test_name):

    if not condition:
        raise RuntimeError(test_name + " failed.")

    print(test_name + " passed.")


def check_png(file_path):

    # Check the PNG file signature
    # 检查PNG文件格式标识
    with open(file_path, "rb") as file:

        signature = file.read(8)

    return signature == b"\x89PNG\r\n\x1a\n"


# ==================================================
# Part 1: Small Dataset Tests
# 第一部分：小型数据集测试
# ==================================================

def test_small_visualisation():

    print("\n========== Small Visualisation Tests ==========")

    db_manager = DatabaseManager(":memory:")

    try:

        db_manager.connect()
        db_manager.create_tables()
        db_manager.create_indexes()

        repository = BasketRepository(
            db_manager.connection
        )

        analytics = BasketAnalytics(
            db_manager.connection
        )

        visualisation = BasketVisualisation(
            analytics
        )

        # ==============================================
        # Test 1: Empty Charts
        # 测试1：空数据图表
        # ==============================================

        print("\n--- Test 1: Empty Charts ---")

        empty_charts = [
            visualisation.plot_top_items(),
            visualisation.plot_monthly_activity(),
            visualisation.plot_active_members(),
            visualisation.plot_basket_distribution(),
            visualisation.plot_item_network()
        ]

        for fig in empty_charts:

            messages = [
                text.get_text()
                for text in fig.axes[0].texts
            ]

            check_result(
                "No data available" in messages,
                "Empty chart"
            )

            plt.close(fig)

        # Prepare test purchase records
        # 准备测试购买记录
        test_data = [
            (1001, "2015-01-01", "whole milk"),
            (1001, "2015-01-01", "whole milk"),
            (1001, "2015-01-01", "bread"),
            (1002, "2015-01-02", "apple"),
            (1001, "2015-02-01", "bread"),
            (1001, "2015-02-01", "yogurt")
        ]

        for member_id, date, item_name in test_data:

            repository.add_record(
                member_id,
                date,
                item_name
            )

        before_records = repository.get_all_records()

        # ==============================================
        # Test 2: Horizontal Bar Chart
        # 测试2：商品购买频率横向柱状图
        # ==============================================

        print("\n--- Test 2: Product Frequency Chart ---")

        fig = visualisation.plot_top_items()

        ax = fig.axes[0]

        # Retrieve the actual bar widths
        # 获取实际绘制的柱子宽度
        values = [
            bar.get_width()
            for bar in ax.patches
        ]

        labels = [
            label.get_text()
            for label in ax.get_yticklabels()
        ]

        print("Product names:", labels)
        print("Bar values:", values)

        check_result(
            values == [2, 2, 1, 1]

            and labels == [
                "bread",
                "whole milk",
                "apple",
                "yogurt"
            ]

            and ax.yaxis_inverted(),

            "Product frequency chart test"
        )

        plt.close(fig)

        # ==============================================
        # Test 3: Monthly Line Chart
        # 测试3：每月购买趋势双折线图
        # ==============================================

        print("\n--- Test 3: Monthly Activity Chart ---")

        fig = visualisation.plot_monthly_activity()

        lines = fig.axes[0].lines

        # Retrieve the data plotted on each line
        # 获取两条折线实际绘制的数据
        purchase_values = list(
            lines[0].get_ydata()
        )

        basket_values = list(
            lines[1].get_ydata()
        )

        month_labels = [
            date.strftime("%Y-%m")
            for date in lines[0].get_xdata()
        ]

        print("Months:", month_labels)
        print("Monthly purchases:", purchase_values)
        print("Monthly baskets:", basket_values)

        check_result(
            purchase_values == [4, 2]

            and basket_values == [2, 1]

            and month_labels == [
                "2015-01",
                "2015-02"
            ],

            "Monthly activity chart test"
        )

        plt.close(fig)

        # ==============================================
        # Test 4: Active Member Dumbbell Chart
        # 测试4：最活跃会员哑铃图
        # ==============================================

        print("\n--- Test 4: Active Member Chart ---")

        fig = visualisation.plot_active_members()

        ax = fig.axes[0]

        # Retrieve the scatter point coordinates
        # 获取实际散点坐标
        basket_points = (
            ax.collections[0].get_offsets()
        )

        purchase_points = (
            ax.collections[1].get_offsets()
        )

        basket_values = list(
            basket_points[:, 0]
        )

        purchase_values = list(
            purchase_points[:, 0]
        )

        member_labels = [
            label.get_text()
            for label in ax.get_yticklabels()
        ]

        print("Member IDs:", member_labels)
        print("Member basket counts:", basket_values)
        print("Member purchase counts:", purchase_values)

        check_result(
            basket_values == [2, 1]

            and purchase_values == [5, 1]

            and member_labels == [
                "1001",
                "1002"
            ]

            and len(ax.lines) == 2,

            "Active member dumbbell chart test"
        )

        plt.close(fig)

        # ==============================================
        # Test 5: Basket Size Donut Chart
        # 测试5：购物篮大小环形图
        # ==============================================

        print("\n--- Test 5: Basket Size Distribution ---")

        fig = visualisation.plot_basket_distribution()

        ax = fig.axes[0]

        wedges = ax.patches

        # Calculate percentages from wedge angles
        # 根据扇形角度计算各部分占比
        proportions = []

        for wedge in wedges:

            angle = wedge.theta2 - wedge.theta1

            proportion = angle / 360

            proportions.append(proportion)

        legend_labels = [
            text.get_text()
            for text in ax.get_legend().get_texts()
        ]

        centre_labels = [
            text.get_text()
            for text in ax.texts
        ]

        print("Basket proportions:", proportions)
        print("Basket size labels:", legend_labels)

        check_result(
            len(wedges) == 3

            and all(
                abs(value - 1 / 3) < 0.000001
                for value in proportions
            )

            and legend_labels == [
                "1 item: 1 (33.3%)",
                "2 items: 1 (33.3%)",
                "3 items: 1 (33.3%)"
            ]

            and "3" in centre_labels,

            "Basket size donut chart test"
        )

        plt.close(fig)

        # Test the grouping of large baskets
        # 测试较大购物篮的合并分组
        added_ids = []

        for member_id, size in [(1003, 5), (1004, 6)]:

            for i in range(size):

                record_id = repository.add_record(
                    member_id,
                    "2015-03-01",
                    "bread"
                )

                added_ids.append(record_id)

        fig = visualisation.plot_basket_distribution()

        ax = fig.axes[0]

        legend_labels = [
            text.get_text()
            for text in ax.get_legend().get_texts()
        ]

        centre_labels = [
            text.get_text()
            for text in ax.texts
        ]

        print("Grouped basket labels:", legend_labels)

        check_result(
            len(ax.patches) == 4

            and legend_labels == [
                "1 item: 1 (20.0%)",
                "2 items: 1 (20.0%)",
                "3 items: 1 (20.0%)",
                "5+ items: 2 (40.0%)"
            ]

            and "5" in centre_labels,

            "Large basket grouping test"
        )

        plt.close(fig)

        # Restore the original test records
        # 恢复原始测试记录
        for record_id in added_ids:

            repository.delete_record(record_id)

        # ==============================================
        # Test 6: Item Network
        # 测试6：商品关联网络图
        # ==============================================

        print("\n--- Test 6: Item Network ---")

        fig = visualisation.plot_item_network(
            "whole milk"
        )

        ax = fig.axes[0]

        labels = [
            text.get_text()
            for text in ax.texts
        ]

        print("Network labels:", labels)
        print("Network edges:", len(ax.lines))

        check_result(
            "whole milk" in labels

            and "bread" in labels

            and "1" in labels

            and len(ax.lines) == 1,

            "Item network chart test"
        )

        plt.close(fig)

        # ==============================================
        # Test 7: PNG Export
        # 测试7：PNG图表导出
        # ==============================================

        print("\n--- Test 7: PNG Export ---")

        # Create a temporary directory for export tests
        # 创建临时文件夹进行导出测试
        with TemporaryDirectory() as directory:

            fig = visualisation.plot_top_items()

            file_path = Path(directory) / "test_chart.png"

            saved_path = visualisation.save_chart(
                fig,
                file_path
            )

            check_result(
                saved_path.exists()

                and saved_path.stat().st_size > 0

                and check_png(saved_path),

                "PNG export test"
            )

            plt.close(fig)

        # ==============================================
        # Test 8: Database Preservation
        # 测试8：数据库购买记录保护
        # ==============================================

        print("\n--- Test 8: Database Preservation ---")

        check_result(
            repository.get_all_records() == before_records,
            "Database preservation test"
        )

        print("\nAll small visualisation tests passed.")

    finally:

        plt.close("all")
        db_manager.close()


# ==================================================
# Part 2: Real Database Visualisation
# 第二部分：正式数据库可视化
# ==================================================

def generate_real_charts():

    print("\n========== Real Database Visualisation ==========")

    # Locate the existing database file
    # 定位已有的正式数据库文件
    project_dir = Path(__file__).resolve().parent

    db_path = project_dir / "supermarket.db"

    if not db_path.is_file():

        raise FileNotFoundError(
            "supermarket.db does not exist. "
            "Run main.py first."
        )

    # Open the existing database in read-only mode
    # 以只读模式连接已有的正式数据库
    connection = sqlite3.connect(
        db_path.as_uri() + "?mode=ro",
        uri=True
    )

    try:

        print("Database path:", db_path)
        print("Connection mode: Read-only")

        analytics = BasketAnalytics(connection)

        visualisation = BasketVisualisation(
            analytics
        )

        repository = BasketRepository(connection)

        before_records = repository.get_all_records()

        # Display the current database summary
        # 显示当前数据库的基本统计结果
        summary = analytics.get_dataset_summary()

        print(
            "Total purchase records:",
            summary["total_records"]
        )

        print(
            "Total baskets:",
            summary["total_baskets"]
        )

        print(
            "Purchased items:",
            summary["purchased_items"]
        )

        if summary["total_records"] == 0:

            raise RuntimeError(
                "The database contains no purchase records."
            )

        output_directory = project_dir / "charts"

        # Define all chart generation tasks
        # 定义全部图表生成任务
        chart_tasks = [
            (
                "top_purchased_items.png",
                visualisation.plot_top_items
            ),
            (
                "monthly_activity.png",
                visualisation.plot_monthly_activity
            ),
            (
                "most_active_members.png",
                visualisation.plot_active_members
            ),
            (
                "basket_size_distribution.png",
                visualisation.plot_basket_distribution
            ),
            (
                "item_network.png",
                visualisation.plot_item_network
            )
        ]

        generated_files = []

        # Generate and save each chart
        # 生成并保存每张图表
        for filename, plot_method in chart_tasks:

            fig = plot_method()

            try:

                file_path = visualisation.save_chart(
                    fig,
                    output_directory / filename
                )

                check_result(
                    file_path.exists()

                    and file_path.stat().st_size > 0

                    and check_png(file_path),

                    filename
                )

                generated_files.append(file_path)

                print("Saved:", file_path)

            finally:

                plt.close(fig)

        print("\nTotal charts generated:", len(generated_files))

        # Verify all generated charts and original records
        # 验证全部图表及原始购买记录
        check_result(
            len(generated_files) == 5

            and repository.get_all_records() == before_records,

            "Real database visualisation test"
        )

        print("\nAll real database charts generated successfully.")

    finally:

        connection.close()

        print("Read-only database connection closed.")


# ==================================================
# Main Test Program
# 主测试程序
# ==================================================

def main():

    print("==========================================")
    print("Basket Visualisation Testing")
    print("==========================================")

    try:

        test_small_visualisation()

        generate_real_charts()

        print("\n==========================================")
        print("All visualisation tests completed successfully.")
        print("==========================================")

    except (
        OSError,
        ValueError,
        RuntimeError,
        OverflowError,
        sqlite3.Error
    ) as error:

        print(f"\nTest error: {error}")

        return 1

    finally:

        plt.close("all")

    return 0


# Execute the test program
# 执行测试程序
if __name__ == "__main__":
    raise SystemExit(main())
