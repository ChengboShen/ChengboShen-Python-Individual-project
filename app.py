
import sqlite3
from pathlib import Path

import matplotlib.pyplot as plt
import streamlit as st

from basket_analytics import BasketAnalytics
from basket_visualisation import BasketVisualisation


# ==================================================
# Page Configuration
# 网页基础配置
# ==================================================

st.set_page_config(
    page_title="BasketIQ | Retail Analytics",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==================================================
# StreamlitDashboard Class
# Streamlit仪表盘类
# ==================================================

class StreamlitDashboard:

    def __init__(self, analytics, visualisation):

        # Receive existing service objects
        # 接收已有的功能模块对象
        self.analytics = analytics

        self.visualisation = visualisation

    # ==================================================
    # Part 1: Sidebar Navigation
    # 第一部分：侧边栏导航
    # ==================================================

    def show_sidebar(self):

        with st.sidebar:

            st.title("🛒 BasketIQ")

            st.caption("RETAIL ANALYTICS SYSTEM")

            st.divider()

            st.subheader("Workspace")

            # Define all application pages
            # 定义软件的全部页面
            pages = [
                "Overview",
                "Purchase Records",
                "Manage Records",
                "Basket Analytics",
                "Item Relationships",
                "Visualisations",
                "Data & Reports"
            ]

            # Create the navigation menu
            # 创建侧边栏导航菜单
            selected_page = st.radio(
                "Navigation",
                pages,
                label_visibility="collapsed"
            )

            st.divider()

            st.success("Database connected")

            st.caption("SQLite · Read-only mode")

            # Streamlit reruns the script after a click
            # 点击按钮后Streamlit会重新运行脚本
            st.button(
                "Refresh data",
                icon=":material/refresh:",
                width="stretch"
            )

            st.divider()

            st.caption(
                "Programming for Artificial Intelligence"
            )

            st.caption(
                "WM9QF | Individual Project"
            )

        return selected_page

    # ==================================================
    # Part 2: Chart Display Helper
    # 第二部分：图表显示辅助方法
    # ==================================================

    def _display_chart(self, fig):

        try:

            # Display the existing Matplotlib figure
            # 显示已有的Matplotlib图表
            st.pyplot(fig)

        finally:

            # Release figure resources
            # 释放图表资源
            plt.close(fig)

    # ==================================================
    # Part 3: Overview Dashboard
    # 第三部分：首页仪表盘
    # ==================================================

    def show_overview(self):

        st.caption("WORKSPACE / OVERVIEW")

        st.title("Overview")

        st.write(
            "Explore purchasing behaviour, basket activity "
            "and product relationships."
        )

        # Retrieve the latest dataset summary
        # 获取最新的数据集统计结果
        summary = self.analytics.get_dataset_summary()

        start_date = summary["start_date"]
        end_date = summary["end_date"]

        if start_date is not None:

            st.caption(
                f"Dataset period: {start_date} to {end_date}"
            )

        else:

            st.caption("Dataset period: No data available")

        st.divider()

        # ==============================================
        # Key Performance Indicators
        # 核心统计指标
        # ==============================================

        st.subheader("Key Statistics")

        col1, col2, col3, col4 = st.columns(4)

        with col1:

            st.metric(
                label="Purchase Records",
                value=f'{summary["total_records"]:,}',
                border=True
            )

        with col2:

            st.metric(
                label="Active Members",
                value=f'{summary["active_members"]:,}',
                border=True
            )

        with col3:

            st.metric(
                label="Total Baskets",
                value=f'{summary["total_baskets"]:,}',
                border=True
            )

        with col4:

            st.metric(
                label="Purchased Products",
                value=f'{summary["purchased_items"]:,}',
                border=True
            )

        # Handle an empty database
        # 处理空数据库
        if summary["total_records"] == 0:

            st.info(
                "No purchase records are available."
            )

            return

        # ==============================================
        # Additional Basket Statistics
        # 补充购物篮统计指标
        # ==============================================

        statistics = (
            self.analytics.get_basket_size_statistics()
        )

        col1, col2, col3 = st.columns(3)

        with col1:

            st.metric(
                label="Average Basket Size",
                value=f'{statistics["mean"]:.2f}',
                border=True
            )

        with col2:

            st.metric(
                label="Median Basket Size",
                value=f'{statistics["median"]:g}',
                border=True
            )

        with col3:

            st.metric(
                label="Largest Basket",
                value=statistics["max"],
                border=True
            )

        st.divider()

        # ==============================================
        # Monthly Activity Chart
        # 每月购买趋势图
        # ==============================================

        with st.container(border=True):

            st.subheader("Purchase Trends")

            st.caption(
                "Monthly basket activity and purchase records."
            )

            fig = (
                self.visualisation.plot_monthly_activity()
            )

            self._display_chart(fig)

        # ==============================================
        # Product and Basket Charts
        # 商品排名及购物篮构成图
        # ==============================================

        left_col, right_col = st.columns(2)

        with left_col:

            with st.container(border=True):

                st.subheader("Popular Products")

                st.caption(
                    "Most frequently purchased products."
                )

                fig = self.visualisation.plot_top_items(10)

                self._display_chart(fig)

        with right_col:

            with st.container(border=True):

                st.subheader("Basket Composition")

                st.caption(
                    "Distribution of basket sizes."
                )

                fig = (
                    self.visualisation.plot_basket_distribution()
                )

                self._display_chart(fig)

        # ==============================================
        # Product Relationship Insights
        # 商品关联分析
        # ==============================================

        with st.container(border=True):

            st.subheader("Product Relationship Insights")

            st.caption(
                "The five most frequent product pairs."
            )

            pairs = (
                self.analytics.get_frequent_item_pairs(5)
            )

            if pairs:

                for item_a, item_b, count in pairs:

                    product_col, count_col = st.columns([4, 1])

                    with product_col:

                        st.write(
                            f"{item_a} + {item_b}"
                        )

                    with count_col:

                        st.write(f"**{count:,}**")

                st.caption(
                    "Values represent the number "
                    "of shared baskets."
                )

            else:

                st.info(
                    "No product relationships are available."
                )

        st.divider()

        st.caption(
            "BasketIQ · Supermarket Basket Data "
            "Management and AI-Ready Analytics System"
        )

    # ==================================================
    # Part 4: Pages Under Development
    # 第四部分：待开发页面
    # ==================================================

    def show_placeholder(self, page_name):

        st.caption("WORKSPACE")

        st.title(page_name)

        st.info(
            "This page will be implemented "
            "in the next development stages."
        )

    # ==================================================
    # Part 5: Application Navigation
    # 第五部分：软件页面调度
    # ==================================================

    def run(self):

        selected_page = self.show_sidebar()

        if selected_page == "Overview":

            self.show_overview()

        else:

            self.show_placeholder(selected_page)


# ==================================================
# Main Application
# 软件主程序
# ==================================================

def main():

    # Locate the existing database file
    # 定位已有的正式数据库文件
    project_dir = Path(__file__).resolve().parent

    db_path = project_dir / "supermarket.db"

    # Check whether the database exists
    # 检查数据库是否存在
    if not db_path.is_file():

        st.error(
            "Database not found. "
            "Please run main.py first."
        )

        return

    connection = None

    try:

        # Open the database in read-only mode
        # 以只读模式连接正式数据库
        connection = sqlite3.connect(
            db_path.as_uri() + "?mode=ro",
            uri=True
        )

        # Initialise the analytics service
        # 初始化数据分析模块
        analytics = BasketAnalytics(connection)

        # Verify that the database can be queried
        # 验证数据库是否可以正常查询
        analytics.get_dataset_summary()

        # Initialise the visualisation service
        # 初始化数据可视化模块
        visualisation = BasketVisualisation(analytics)

        # Initialise the Streamlit dashboard
        # 初始化Streamlit仪表盘
        dashboard = StreamlitDashboard(
            analytics,
            visualisation
        )

        dashboard.run()

    except (
        sqlite3.Error,
        ValueError,
        RuntimeError,
        OSError,
        OverflowError
    ) as error:

        st.error(f"Application error: {error}")

    finally:

        # Close the database connection
        # 关闭数据库连接
        if connection is not None:

            connection.close()


# Execute the application
# 执行软件
if __name__ == "__main__":

    main()
