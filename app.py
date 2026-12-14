# Support direct execution from PyCharm
# 支持通过 PyCharm 直接启动网页

import sys
from pathlib import Path
from streamlit.runtime.scriptrunner import get_script_run_ctx

if __name__ == "__main__":
    if get_script_run_ctx(suppress_warning=True) is None:

        from streamlit.web import cli as stcli

        sys.argv = [
            "streamlit",
            "run",
            str(Path(__file__).resolve()),
            "--server.address",
            "127.0.0.1",
            "--server.port",
            "8501"
        ]

        sys.exit(stcli.main())


import os
import io
import sqlite3

from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import streamlit as st

from basket_repository import BasketRepository
from basket_analytics import BasketAnalytics
from basket_visualisation import BasketVisualisation

from app_services import (
    RECORD_COLUMNS,
    ReportExporter,
    ActivityLogger,
    DatasetService
)


# ==================================================
# Page Configuration
# 网页基础配置
# ==================================================

st.set_page_config(
    page_title="Supermarket Basket Data Management and AI-Ready Analytics System",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="expanded"
)

PROJECT_DIR = Path(__file__).resolve().parent


# ==================================================
# Custom CSS
# 加载自定义界面样式
# ==================================================


css_path = PROJECT_DIR / "style.css"

if css_path.is_file():

    st.html(css_path)

else:

    st.warning("style.css was not found.")


# ==================================================
# Streamlit Dashboard
# Streamlit用户交互界面
# ==================================================

class StreamlitDashboard:

    def __init__(self, connection, db_path):

        self.connection = connection

        self.repository = BasketRepository(connection)

        self.analytics = BasketAnalytics(connection)

        self.visualisation = BasketVisualisation(
            self.analytics
        )

        self.exporter = ReportExporter()

        self.logger = ActivityLogger(
            db_path.parent / "activity.log"
        )

        self.dataset_service = DatasetService(
            connection,
            db_path
        )

    # ==================================================
    # Part 1: Common Methods
    # 第一部分：公共方法
    # ==================================================

    def page_header(self, title, description):

        st.caption("BASKETIQ / WORKSPACE")

        st.title(title)

        st.write(description)

        st.divider()

    def show_table(self, records, columns, height=350):

        df = pd.DataFrame(
            records,
            columns=columns
        )

        if df.empty:

            st.info("No records found.")

        else:

            st.dataframe(
                df,
                hide_index=True,
                height=height,
                width="stretch"
            )

        return df

    def show_chart(self, fig):

        try:

            st.pyplot(fig)

        finally:

            plt.close(fig)

    def get_products(self):

        summary = self.analytics.get_dataset_summary()

        records = self.analytics.get_most_purchased_items(
            max(1, summary["purchased_items"])
        )

        return sorted(
            item_name
            for item_name, count in records
        )

    def log_action(self, action, details=""):

        try:

            self.logger.log(action, details)

        except OSError as error:

            st.session_state["log_warning"] = str(error)

    def complete_action(
        self,
        message,
        action,
        details=""
    ):

        self.log_action(action, details)

        st.session_state.pop(
            "report_bytes",
            None
        )

        st.session_state["notice"] = message

        st.rerun()

    # ==================================================
    # Part 2: Sidebar Navigation
    # 第二部分：紫色侧边栏导航
    # ==================================================


    def show_sidebar(self):

        # Initialise navigation / 初始化导航状态
        if "active_page" not in st.session_state:

            st.session_state["active_page"] = "Overview"

        def select_page(name):

            st.session_state["active_page"] = name

        with st.sidebar:

            st.title("🛒 BasketIQ")

            st.caption("RETAIL ANALYTICS SYSTEM")

            st.divider()

            st.caption("WORKSPACE")

            pages = {
                "Overview": ":material/dashboard:",
                "Purchase Records": ":material/table_view:",
                "Manage Records": ":material/edit_note:",
                "Basket Analytics": ":material/analytics:",
                "Item Relationships": ":material/hub:",
                "Visualisations": ":material/donut_large:",
                "Data & Reports": ":material/folder_open:"
            }

            # Button navigation / 按钮式导航
            with st.container(key="sidebar_navigation"):

                for name, icon in pages.items():

                    is_active = (
                        st.session_state["active_page"] == name
                    )

                    st.button(
                        name,
                        icon=icon,
                        key="nav_" + name,
                        type="primary" if is_active else "tertiary",
                        width="stretch",
                        on_click=select_page,
                        args=(name,)
                    )

            st.divider()

            st.markdown(
                "🟢 **Database connected**"
            )

            st.caption(
                f"Database: {self.dataset_service.db_path.name}"
            )

            if st.button(
                "Refresh data",
                icon=":material/refresh:",
                width="stretch"
            ):

                st.session_state.pop(
                    "report_bytes",
                    None
                )

            st.divider()

            st.caption("Programming for Artificial Intelligence")

            st.caption("WM9QF | Individual Project")

        return st.session_state["active_page"]


    # ==================================================
    # Part 3: Overview Dashboard
    # 第三部分：首页仪表盘
    # ==================================================

    def show_overview(self):

        self.page_header(
            "Overview",
            "Explore supermarket purchasing behaviour, "
            "basket activity and product relationships."
        )

        summary = self.analytics.get_dataset_summary()

        start = summary["start_date"]

        end = summary["end_date"]

        if start is not None:

            st.caption(
                f"Dataset period: {start} to {end}"
            )

        else:

            st.caption(
                "Dataset period: No data available"
            )

        # Core statistics / 核心统计指标

        st.subheader("Key Statistics")

        metrics = [
            (
                "Purchase Records",
                summary["total_records"]
            ),
            (
                "Active Members",
                summary["active_members"]
            ),
            (
                "Total Baskets",
                summary["total_baskets"]
            ),
            (
                "Purchased Products",
                summary["purchased_items"]
            )
        ]

        columns = st.columns(4)

        for col, (label, value) in zip(
            columns,
            metrics
        ):

            col.metric(
                label,
                f"{value:,}",
                border=True
            )

        if summary["total_records"] == 0:

            st.info(
                "No purchase records are available."
            )

            return

        # Basket statistics / 购物篮统计

        statistics = (
            self.analytics.get_basket_size_statistics()
        )

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Average Basket Size",
            f'{statistics["mean"]:.2f}',
            border=True
        )

        col2.metric(
            "Median Basket Size",
            f'{statistics["median"]:g}',
            border=True
        )

        col3.metric(
            "Largest Basket",
            statistics["max"],
            border=True
        )

        # Monthly activity / 每月购买趋势

        with st.container(border=True):

            st.subheader("Purchase Trends")

            st.caption(
                "Monthly basket activity and purchase records."
            )

            self.show_chart(
                self.visualisation.plot_monthly_activity()
            )

        # Product and basket charts
        # 商品及购物篮图表

        left, right = st.columns(2)

        with left:

            with st.container(border=True):

                st.subheader("Popular Products")

                st.caption(
                    "Most frequently purchased products."
                )

                self.show_chart(
                    self.visualisation.plot_top_items(10)
                )

        with right:

            with st.container(border=True):

                st.subheader("Basket Composition")

                st.caption(
                    "Distribution of basket sizes."
                )

                self.show_chart(
                    self.visualisation.plot_basket_distribution()
                )

        # Frequent item pairs / 高频商品组合

        with st.container(border=True):

            st.subheader(
                "Product Relationship Insights"
            )

            st.caption(
                "The five most frequent product pairs."
            )

            self.show_table(
                self.analytics.get_frequent_item_pairs(5),
                [
                    "Product A",
                    "Product B",
                    "Shared Baskets"
                ],
                height=230
            )

        st.caption(
            "BasketIQ · Supermarket Basket Data "
            "Management and AI-Ready Analytics System"
        )

    # ==================================================
    # Part 4: Purchase Records
    # 第四部分：购买记录查询与筛选
    # ==================================================

    def show_purchase_records(self):

        self.page_header(
            "Purchase Records",
            "Search, filter and export supermarket transactions."
        )

        with st.container(border=True):

            st.subheader("Search Filters")

            col1, col2 = st.columns(2)

            with col1:

                member_input = st.text_input(
                    "Member ID",
                    placeholder="All members",
                    key="filter_member"
                ).strip()

                item_name = st.text_input(
                    "Product name",
                    placeholder="All products",
                    key="filter_item"
                ).strip()

                partial_match = st.checkbox(
                    "Partial product name matching",
                    key="filter_partial"
                )

            with col2:

                start_date = st.text_input(
                    "Start date",
                    placeholder="YYYY-MM-DD",
                    key="filter_start"
                ).strip()

                end_date = st.text_input(
                    "End date",
                    placeholder="YYYY-MM-DD",
                    key="filter_end"
                ).strip()

        # Apply filters / 应用筛选条件

        try:

            member_id = (
                int(member_input)
                if member_input
                else None
            )

            records = self.repository.filter_records(
                member_id=member_id,
                item_name=item_name or None,
                start_date=start_date or None,
                end_date=end_date or None,
                exact_match=not partial_match
            )

        except (ValueError, OverflowError) as error:

            st.error(f"Invalid filter: {error}")

            return

        col1, col2 = st.columns(2)

        col1.metric(
            "Matching Records",
            f"{len(records):,}",
            border=True
        )

        col2.metric(
            "Matching Members",
            f"{len(set(row[2] for row in records)):,}",
            border=True
        )

        if not records:

            st.info("No matching records found.")

            return

        # Pagination / 分页显示

        col1, col2 = st.columns(2)

        with col1:

            page_size = st.selectbox(
                "Records per page",
                [25, 50, 100, 200],
                key="page_size"
            )

        page_count = (
            len(records) + page_size - 1
        ) // page_size

        if (
            st.session_state.get("record_page", 1)
            > page_count
        ):

            st.session_state["record_page"] = 1

        with col2:

            page = st.number_input(
                "Page",
                min_value=1,
                max_value=page_count,
                step=1,
                key="record_page"
            )

        first = (page - 1) * page_size

        last = min(
            first + page_size,
            len(records)
        )

        st.caption(
            f"Showing records {first + 1:,}–{last:,} "
            f"of {len(records):,}"
        )

        self.show_table(
            records[first:last],
            RECORD_COLUMNS,
            height=450
        )

        # Export filtered records / 导出筛选记录

        st.download_button(
            "Download filtered records",
            data=self.exporter.export_records(records),
            file_name="filtered_purchase_records.csv",
            mime="text/csv",
            icon=":material/download:",
            on_click="ignore"
        )

    # ==================================================
    # Part 5: Manage Records
    # 第五部分：增删改查管理
    # ==================================================

    def show_manage_records(self):

        self.page_header(
            "Manage Records",
            "Add, update or delete individual purchase records."
        )

        operation = st.radio(
            "Operation",
            ["Add", "Update", "Delete"],
            horizontal=True,
            key="crud_operation"
        )

        if operation == "Add":

            self.show_add_record()

        elif operation == "Update":

            self.show_update_record()

        else:

            self.show_delete_record()

    # Add record / 新增购买记录

    def show_add_record(self):

        with st.form("add_record_form"):

            st.subheader("Add Purchase Record")

            col1, col2 = st.columns(2)

            with col1:

                member_id = st.number_input(
                    "Member ID",
                    min_value=1,
                    step=1,
                    key="add_member"
                )

            with col2:

                date = st.text_input(
                    "Transaction date",
                    placeholder="YYYY-MM-DD",
                    key="add_date"
                )

            item_name = st.text_input(
                "Product name",
                key="add_item"
            )

            submitted = st.form_submit_button(
                "Add record",
                type="primary",
                width="stretch"
            )

        if submitted:

            record_id = self.repository.add_record(
                int(member_id),
                date,
                item_name
            )

            self.complete_action(
                f"Record {record_id} added successfully.",
                "ADD_RECORD",
                record_id
            )

    # Find a record / 查找指定购买记录

    def find_record(self, record_id):

        for record in self.repository.get_all_records():

            if record[0] == record_id:

                return record

        return None

    # Update record / 修改购买记录

    def show_update_record(self):

        record_id = st.number_input(
            "Record ID to update",
            min_value=1,
            step=1,
            key="update_record_id"
        )

        record = self.find_record(
            int(record_id)
        )

        if record is None:

            st.warning(
                "The selected record does not exist."
            )

            return

        st.subheader("Current Record")

        self.show_table(
            [record],
            RECORD_COLUMNS,
            height=110
        )

        with st.form(f"update_form_{record_id}"):

            st.subheader("Edit Purchase Record")

            col1, col2 = st.columns(2)

            with col1:

                member_id = st.number_input(
                    "New member ID",
                    min_value=1,
                    value=int(record[2]),
                    step=1,
                    key=f"edit_member_{record_id}"
                )

            with col2:

                date = st.text_input(
                    "New transaction date",
                    value=record[3],
                    key=f"edit_date_{record_id}"
                )

            item_name = st.text_input(
                "New product name",
                value=record[4],
                key=f"edit_item_{record_id}"
            )

            submitted = st.form_submit_button(
                "Update record",
                type="primary",
                width="stretch"
            )

        if submitted:

            self.repository.update_record(
                int(record_id),
                int(member_id),
                date,
                item_name
            )

            self.complete_action(
                f"Record {record_id} updated successfully.",
                "UPDATE_RECORD",
                record_id
            )

    # Delete record / 删除购买记录

    def show_delete_record(self):

        record_id = st.number_input(
            "Record ID to delete",
            min_value=1,
            step=1,
            key="delete_record_id"
        )

        record = self.find_record(
            int(record_id)
        )

        if record is None:

            st.warning(
                "The selected record does not exist."
            )

            return

        st.subheader("Selected Record")

        self.show_table(
            [record],
            RECORD_COLUMNS,
            height=110
        )

        st.warning(
            "Deleting this purchase record cannot be undone "
            "through the application."
        )

        confirmed = st.checkbox(
            "I confirm that this record should be deleted.",
            key=f"confirm_delete_{record_id}"
        )

        if st.button(
            "Delete record",
            type="primary",
            disabled=not confirmed,
            width="stretch"
        ):

            self.repository.delete_record(
                int(record_id)
            )

            self.complete_action(
                f"Record {record_id} deleted successfully.",
                "DELETE_RECORD",
                record_id
            )

    # ==================================================
    # Part 6: Basket Analytics
    # 第六部分：购物篮数据分析
    # ==================================================

    def show_analytics(self):

        self.page_header(
            "Basket Analytics",
            "Analyse product popularity, customer activity "
            "and basket patterns."
        )

        analysis = st.selectbox(
            "Select an analysis",
            [
                "Dataset Summary",
                "Most Purchased Items",
                "Least Purchased Items",
                "Most Active Members",
                "Daily Activity",
                "Monthly Activity",
                "Basket Size Analysis"
            ],
            key="analysis_type"
        )

        summary = self.analytics.get_dataset_summary()

        # Dataset summary / 数据集统计

        if analysis == "Dataset Summary":

            self.show_table(
                [
                    (key, str(value))
                    for key, value in summary.items()
                ],
                ["Metric", "Value"]
            )

        # Product popularity / 商品购买频率

        elif analysis in (
            "Most Purchased Items",
            "Least Purchased Items"
        ):

            maximum = max(
                1,
                summary["purchased_items"]
            )

            limit = st.number_input(
                "Number of products",
                min_value=1,
                max_value=maximum,
                value=min(10, maximum),
                step=1,
                key="analytics_product_limit"
            )

            if analysis == "Most Purchased Items":

                records = (
                    self.analytics.get_most_purchased_items(
                        limit
                    )
                )

            else:

                records = (
                    self.analytics.get_least_purchased_items(
                        limit
                    )
                )

            self.show_table(
                records,
                [
                    "Product",
                    "Purchase Records"
                ]
            )

        # Member activity / 会员活跃度

        elif analysis == "Most Active Members":

            maximum = max(
                1,
                summary["active_members"]
            )

            limit = st.number_input(
                "Number of members",
                min_value=1,
                max_value=maximum,
                value=min(10, maximum),
                step=1
            )

            self.show_table(
                self.analytics.get_most_active_members(
                    limit
                ),
                [
                    "Member ID",
                    "Baskets",
                    "Purchase Records"
                ]
            )

        # Daily activity / 每日购买活动

        elif analysis == "Daily Activity":

            self.show_table(
                self.analytics.get_daily_activity(),
                [
                    "Date",
                    "Baskets",
                    "Purchase Records"
                ]
            )

        # Monthly activity / 每月购买活动

        elif analysis == "Monthly Activity":

            self.show_table(
                self.analytics.get_monthly_activity(),
                [
                    "Month",
                    "Baskets",
                    "Purchase Records"
                ]
            )

            self.show_chart(
                self.visualisation.plot_monthly_activity()
            )

        # Basket size analysis / 购物篮大小分析

        else:

            self.show_basket_statistics()

    def show_basket_statistics(self):

        statistics = (
            self.analytics.get_basket_size_statistics()
        )

        if statistics["total_baskets"] == 0:

            st.info("No basket data available.")

            return

        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "Mean",
            f'{statistics["mean"]:.2f}',
            border=True
        )

        col2.metric(
            "Median",
            f'{statistics["median"]:g}',
            border=True
        )

        col3.metric(
            "Minimum",
            statistics["min"],
            border=True
        )

        col4.metric(
            "Maximum",
            statistics["max"],
            border=True
        )

        std = statistics["std"]

        st.metric(
            "Standard Deviation",
            f"{std:.4f}"
            if std is not None
            else "N/A",
            border=True
        )

        left, right = st.columns(2)

        with left:

            with st.container(border=True):

                st.subheader(
                    "Basket Size Distribution"
                )

                self.show_table(
                    self.analytics.get_basket_size_distribution(),
                    [
                        "Basket Size",
                        "Frequency"
                    ]
                )

        with right:

            with st.container(border=True):

                self.show_chart(
                    self.visualisation.plot_basket_distribution()
                )

        st.subheader("Largest Baskets")

        self.show_table(
            self.analytics.get_largest_baskets(10),
            [
                "Basket ID",
                "Member ID",
                "Date",
                "Basket Size",
                "Unique Items"
            ]
        )

    # ==================================================
    # Part 7: Item Relationships
    # 第七部分：商品共现图及算法
    # ==================================================

    def show_relationships(self):

        self.page_header(
            "Item Relationships",
            "Explore the implemented weighted item graph, "
            "product recommendations and BFS search."
        )

        graph = self.analytics.build_item_graph()

        summary = graph.get_graph_summary()

        col1, col2 = st.columns(2)

        col1.metric(
            "Graph Nodes",
            f'{summary["node_count"]:,}',
            border=True
        )

        col2.metric(
            "Graph Edges",
            f'{summary["edge_count"]:,}',
            border=True
        )

        if summary["node_count"] == 0:

            st.info(
                "No product graph data available."
            )

            return

        mode = st.selectbox(
            "Graph analysis",
            [
                "Frequent Item Pairs",
                "Related Item Recommendations",
                "Breadth-First Search (BFS)"
            ],
            key="graph_mode"
        )

        # Frequent item pairs / 高频商品组合

        if mode == "Frequent Item Pairs":

            limit = st.slider(
                "Number of item pairs",
                5,
                100,
                10
            )

            self.show_table(
                graph.get_frequent_pairs(limit),
                [
                    "Product A",
                    "Product B",
                    "Shared Baskets"
                ]
            )

        else:

            products = sorted(
                graph.get_nodes()
            )

            default_index = (
                products.index("whole milk")
                if "whole milk" in products
                else 0
            )

            item_name = st.selectbox(
                "Select product",
                products,
                index=default_index
            )

            # Related items / 商品关联推荐

            if mode == "Related Item Recommendations":

                limit = st.slider(
                    "Number of recommendations",
                    1,
                    30,
                    10
                )

                related = graph.get_related_items(
                    item_name,
                    limit
                )

                self.show_table(
                    related,
                    [
                        "Related Product",
                        "Shared Baskets"
                    ]
                )

                self.show_chart(
                    self.visualisation.plot_item_network(
                        item_name,
                        min(limit, 5)
                    )
                )

            # Breadth-first search / 广度优先搜索

            else:

                depth = st.selectbox(
                    "Maximum search depth",
                    [
                        "Unlimited",
                        "0",
                        "1",
                        "2",
                        "3",
                        "4",
                        "5"
                    ]
                )

                max_depth = (
                    None
                    if depth == "Unlimited"
                    else int(depth)
                )

                results = graph.breadth_first_search(
                    item_name,
                    max_depth
                )

                col1, col2 = st.columns(2)

                col1.metric(
                    "Reachable Products (Including Start)",
                    len(results),
                    border=True
                )

                col2.metric(
                    "Maximum Reached Depth",
                    max(
                        (row[1] for row in results),
                        default=0
                    ),
                    border=True
                )

                self.show_table(
                    results,
                    [
                        "Product",
                        "Search Depth"
                    ],
                    height=450
                )

                st.caption(
                    "BFS depth represents the number of graph edges "
                    "from the starting product."
                )

    # ==================================================
    # Part 8: Data Visualisations
    # 第八部分：数据可视化
    # ==================================================

    def show_visualisations(self):

        self.page_header(
            "Visualisations",
            "Explore five visual analytics outputs "
            "and download high-resolution charts."
        )

        chart_type = st.selectbox(
            "Select a chart",
            [
                "Top Purchased Items",
                "Monthly Activity",
                "Most Active Members",
                "Basket Size Distribution",
                "Item Co-occurrence Network"
            ],
            key="chart_type"
        )

        # Horizontal bar chart / 横向柱状图

        if chart_type == "Top Purchased Items":

            limit = st.slider(
                "Number of products",
                3,
                20,
                10
            )

            fig = self.visualisation.plot_top_items(
                limit
            )

            filename = "top_purchased_items.png"

        # Dual line chart / 双折线图

        elif chart_type == "Monthly Activity":

            fig = (
                self.visualisation.plot_monthly_activity()
            )

            filename = "monthly_activity.png"

        # Dumbbell chart / 哑铃图

        elif chart_type == "Most Active Members":

            limit = st.slider(
                "Number of members",
                3,
                20,
                10
            )

            fig = self.visualisation.plot_active_members(
                limit
            )

            filename = "most_active_members.png"

        # Donut chart / 环形图

        elif chart_type == "Basket Size Distribution":

            fig = (
                self.visualisation.plot_basket_distribution()
            )

            filename = "basket_size_distribution.png"

        # Weighted network graph / 加权网络图

        else:

            products = self.get_products()

            if not products:

                st.info("No products available.")

                return

            default_index = (
                products.index("whole milk")
                if "whole milk" in products
                else 0
            )

            item_name = st.selectbox(
                "Central product",
                products,
                index=default_index
            )

            limit = st.slider(
                "Related products",
                1,
                8,
                5
            )

            fig = self.visualisation.plot_item_network(
                item_name,
                limit
            )

            filename = "item_network.png"

        # Display and download chart
        # 显示并下载图表

        try:

            with st.container(border=True):

                st.pyplot(fig)

                buffer = io.BytesIO()

                fig.savefig(
                    buffer,
                    format="png",
                    dpi=200,
                    bbox_inches="tight",
                    facecolor="white"
                )

                st.download_button(
                    "Download chart (PNG)",
                    data=buffer.getvalue(),
                    file_name=filename,
                    mime="image/png",
                    icon=":material/download:",
                    on_click="ignore"
                )

        finally:

            plt.close(fig)

    # ==================================================
    # Part 9: Data and Reports
    # 第九部分：数据管理与报告
    # ==================================================

    def show_data_reports(self):

        self.page_header(
            "Data & Reports",
            "Manage datasets, export reports and review "
            "system activity."
        )

        section = st.radio(
            "Data management",
            [
                "Export Data",
                "Import Dataset",
                "Activity Log"
            ],
            horizontal=True,
            key="data_section"
        )

        if section == "Export Data":

            self.show_exports()

        elif section == "Import Dataset":

            self.show_import()

        else:

            self.show_activity_log()

    # Export data / 数据导出

    def show_exports(self):

        left, right = st.columns(2)

        with left:

            with st.container(border=True):

                st.subheader("Purchase Records")

                st.caption(
                    "Export all current database purchase records."
                )

                records = (
                    self.repository.get_all_records()
                )

                st.metric(
                    "Available Records",
                    f"{len(records):,}"
                )

                st.download_button(
                    "Download all records (CSV)",
                    data=self.exporter.export_records(
                        records
                    ),
                    file_name="purchase_records.csv",
                    mime="text/csv",
                    icon=":material/download:",
                    on_click="ignore"
                )

        with right:

            with st.container(border=True):

                st.subheader("Analytics Report")

                st.caption(
                    "Generate 11 CSV reports in a single ZIP file."
                )

                if st.button(
                    "Generate report",
                    type="primary",
                    width="stretch"
                ):

                    with st.spinner(
                        "Generating report..."
                    ):

                        st.session_state["report_bytes"] = (
                            self.exporter.export_report(
                                self.analytics
                            )
                        )

                    self.log_action(
                        "GENERATE_REPORT"
                    )

                if "report_bytes" in st.session_state:

                    st.success(
                        "Report ready for download."
                    )

                    st.download_button(
                        "Download analytics report (ZIP)",
                        data=st.session_state["report_bytes"],
                        file_name="basket_analytics_report.zip",
                        mime="application/zip",
                        icon=":material/download:",
                        on_click="ignore"
                    )

    # Import dataset / 数据集导入

    def show_import(self):

        st.subheader("Import or Refresh Dataset")

        st.warning(
            "Replacing the dataset will remove the current "
            "purchase records, including previous CRUD changes. "
            "Record IDs may also change. A database copy will "
            "be preserved before replacement."
        )

        source = st.radio(
            "Dataset source",
            [
                "Original project CSV",
                "Upload a CSV file"
            ]
        )

        uploaded_file = None

        if source == "Upload a CSV file":

            uploaded_file = st.file_uploader(
                "Upload supermarket dataset",
                type=["csv"]
            )

        else:

            st.caption(
                "Supermarket_dataset_PAI.csv"
            )

        st.caption(
            "Required columns: Member_number, Date, itemDescription. "
            "Dates must follow the format supported by DataCleaner."
        )

        confirmation = st.text_input(
            "Type REPLACE to confirm dataset replacement",
            key="import_confirmation"
        )

        ready = confirmation.strip() == "REPLACE"

        if source == "Upload a CSV file":

            ready = (
                ready
                and uploaded_file is not None
            )

        if st.button(
            "Validate and replace dataset",
            type="primary",
            disabled=not ready
        ):

            with st.spinner(
                "Validating and importing dataset..."
            ):

                if source == "Original project CSV":

                    csv_path = (
                        PROJECT_DIR
                        / "Supermarket_dataset_PAI.csv"
                    )

                    summary, backup_path = (
                        self.dataset_service.replace_from_csv(
                            csv_path
                        )
                    )

                else:

                    with TemporaryDirectory() as directory:

                        csv_path = (
                            Path(directory)
                            / "uploaded_dataset.csv"
                        )

                        csv_path.write_bytes(
                            uploaded_file.getvalue()
                        )

                        summary, backup_path = (
                            self.dataset_service.replace_from_csv(
                                csv_path
                            )
                        )

            self.complete_action(
                f'Dataset replaced successfully. '
                f'{summary["total_records"]:,} records imported. '
                f'Previous database: {backup_path.name}',
                "REPLACE_DATASET",
                f'{summary["total_records"]} records'
            )

    # Activity log / 用户操作日志

    def show_activity_log(self):

        st.subheader("Activity Log")

        logs = self.logger.read_logs()

        if not logs:

            st.info(
                "No activity has been recorded yet."
            )

            return

        df = pd.DataFrame(
            list(reversed(logs))
        )

        st.dataframe(
            df,
            hide_index=True,
            width="stretch"
        )

        st.download_button(
            "Download activity log",
            data=df.to_csv(
                index=False
            ).encode("utf-8-sig"),
            file_name="activity_log.csv",
            mime="text/csv",
            on_click="ignore"
        )

    # ==================================================
    # Part 10: Application Navigation
    # 第十部分：软件页面调度
    # ==================================================

    def run(self):

        page = self.show_sidebar()

        # Display the full system title
        # 显示完整系统名称
        st.markdown(
            """
            <div class="system-title">
                Supermarket Basket Data Management and AI-Ready Analytics System
            </div>
            """,
            unsafe_allow_html=True
        )

        notice = st.session_state.pop(
            "notice",
            None
        )

        if notice:

            st.success(notice)

        warning = st.session_state.pop(
            "log_warning",
            None
        )

        if warning:

            st.warning(
                f"Activity log error: {warning}"
            )

        pages = {
            "Overview": self.show_overview,
            "Purchase Records": self.show_purchase_records,
            "Manage Records": self.show_manage_records,
            "Basket Analytics": self.show_analytics,
            "Item Relationships": self.show_relationships,
            "Visualisations": self.show_visualisations,
            "Data & Reports": self.show_data_reports
        }

        pages[page]()


# ==================================================
# Main Application
# 软件主程序
# ==================================================

def main():

    # Locate the existing database
    # 定位现有数据库文件

    db_path = Path(
        os.environ.get(
            "BASKETIQ_DB_PATH",
            str(
                PROJECT_DIR / "supermarket.db"
            )
        )
    ).resolve()

    if not db_path.is_file():

        st.error(
            "Database not found. "
            "Please run main.py first."
        )

        return

    connection = None

    try:

        # Open the existing database
        # 连接现有数据库

        connection = sqlite3.connect(
            db_path.as_uri() + "?mode=rw",
            uri=True,
            timeout=10
        )

        # Enable foreign key constraints
        # 启用数据库外键约束

        connection.execute(
            "PRAGMA foreign_keys = ON"
        )

        # Verify database access
        # 验证数据库连接

        analytics = BasketAnalytics(connection)

        analytics.get_dataset_summary()

        # Initialise the dashboard
        # 初始化用户界面

        dashboard = StreamlitDashboard(
            connection,
            db_path
        )

        dashboard.run()

    except (
        sqlite3.Error,
        ValueError,
        RuntimeError,
        OSError,
        OverflowError
    ) as error:

        st.error(
            f"Application error: {error}"
        )

    finally:

        # Close database connection
        # 关闭数据库连接

        if connection is not None:

            connection.close()


# ==================================================
# Execute Application
# 启动软件
# ==================================================

if __name__ == "__main__":
    main()