
import os
import io
import sqlite3
import zipfile

from pathlib import Path
from tempfile import TemporaryDirectory
from contextlib import closing
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

from database_manager import DatabaseManager
from basket_repository import BasketRepository
from basket_analytics import BasketAnalytics

from app_services import (
    DatasetService,
    ReportExporter,
    ActivityLogger
)


PROJECT_DIR = Path(__file__).resolve().parent


# ==================================================
# Test Helpers / 测试辅助方法
# ==================================================

def check_result(condition, name):

    if not condition:

        raise RuntimeError(name + " failed.")

    print(name + " passed.")


def check_app(at):

    if len(at.exception) > 0:

        raise RuntimeError(
            str(at.exception[0].message)
        )

    if len(at.error) > 0:

        raise RuntimeError(
            str(at.error[0].value)
        )


def click_button(at, label):

    for button in at.button:

        if button.label == label:

            button.click().run()

            return

    raise RuntimeError(
        "Button not found: " + label
    )


def get_records(db_path):

    with closing(
        sqlite3.connect(str(db_path))
    ) as connection:

        repository = BasketRepository(connection)

        return repository.get_all_records()


# ==================================================
# Create Test Database / 创建测试数据库
# ==================================================

def create_test_database(db_path):

    manager = DatabaseManager(str(db_path))

    try:

        manager.connect()
        manager.create_tables()
        manager.create_indexes()

        repository = BasketRepository(
            manager.connection
        )

        test_data = [
            (1001, "2015-01-01", "whole milk"),
            (1001, "2015-01-01", "bread"),
            (1002, "2015-01-02", "apple"),
            (1002, "2015-01-02", "whole milk")
        ]

        for member_id, date, item in test_data:

            repository.add_record(
                member_id,
                date,
                item
            )

    finally:

        manager.close()


# ==================================================
# Streamlit Tests / 网页界面测试
# ==================================================

def test_application(db_path):

    with patch.dict(
        os.environ,
        {"BASKETIQ_DB_PATH": str(db_path)}
    ):

        at = AppTest.from_file(
            str(PROJECT_DIR / "app.py"),
            default_timeout=60
        )

        # Test 1: Dashboard / 首页

        print("\n--- Test 1: Dashboard ---")

        at.run()

        check_app(at)

        metrics = {
            metric.label: metric.value
            for metric in at.metric
        }

        check_result(
            metrics["Purchase Records"] == "4"
            and metrics["Active Members"] == "2"
            and metrics["Total Baskets"] == "2"
            and metrics["Purchased Products"] == "3",
            "Dashboard test"
        )

        # Test 2: Navigation / 页面导航

        print("\n--- Test 2: Navigation ---")

        pages = [
            "Purchase Records",
            "Manage Records",
            "Basket Analytics",
            "Item Relationships",
            "Visualisations",
            "Data & Reports",
            "Overview"
        ]

        for page in pages:

            at.button(key="nav_" + page).click().run()

            check_app(at)

            titles = [
                title.value for title in at.title
            ]

            check_result(
                page in titles,
                page + " navigation"
            )

        # Test 3: Filters / 多条件筛选

        print("\n--- Test 3: Combined Filters ---")

        at.button(key="nav_" + "Purchase Records").click().run()

        at.text_input(
            key="filter_member"
        ).set_value("1001")

        at.text_input(
            key="filter_item"
        ).set_value("milk")

        at.checkbox(
            key="filter_partial"
        ).set_value(True)

        at.text_input(
            key="filter_start"
        ).set_value("2015-01-01")

        at.text_input(
            key="filter_end"
        ).set_value("2015-01-02")

        at.run()

        check_app(at)

        df = at.dataframe[0].value

        check_result(
            len(df) == 1
            and df.iloc[0]["Product"] == "whole milk",
            "Combined filter test"
        )

        # Test 4: Invalid Input / 无效输入

        print("\n--- Test 4: Invalid Input ---")

        at.text_input(
            key="filter_member"
        ).set_value("abc").run()

        check_result(
            len(at.error) > 0
            and len(at.exception) == 0,
            "Invalid filter test"
        )

        # Test 5: Add Record / 新增记录

        print("\n--- Test 5: Add Record ---")

        before_records = get_records(db_path)

        at.button(key="nav_" + "Manage Records").click().run()

        at.radio(
            key="crud_operation"
        ).set_value("Add").run()

        at.number_input(
            key="add_member"
        ).set_value(1003)

        at.text_input(
            key="add_date"
        ).set_value("2015-01-03")

        at.text_input(
            key="add_item"
        ).set_value("banana")

        click_button(at, "Add record")

        check_app(at)

        records = get_records(db_path)

        new_records = [
            row for row in records
            if row[2] == 1003
        ]

        check_result(
            len(records) == 5
            and len(new_records) == 1
            and new_records[0][4] == "banana",
            "Add record test"
        )

        record_id = new_records[0][0]

        # Check rerun does not duplicate inserts
        # 检查重新运行不会重复新增

        at.run()

        check_result(
            len(get_records(db_path)) == 5,
            "Duplicate submission prevention test"
        )

        # Test 6: Update Record / 修改记录

        print("\n--- Test 6: Update Record ---")

        at.radio(
            key="crud_operation"
        ).set_value("Update").run()

        at.number_input(
            key="update_record_id"
        ).set_value(record_id).run()

        at.text_input(
            key=f"edit_item_{record_id}"
        ).set_value("yogurt")

        at.text_input(
            key=f"edit_date_{record_id}"
        ).set_value("2015-01-04")

        click_button(at, "Update record")

        check_app(at)

        records = get_records(db_path)

        updated_record = next(
            row for row in records
            if row[0] == record_id
        )

        check_result(
            updated_record[3] == "2015-01-04"
            and updated_record[4] == "yogurt",
            "Update record test"
        )

        # Test 7: Delete Record / 删除记录

        print("\n--- Test 7: Delete Record ---")

        at.radio(
            key="crud_operation"
        ).set_value("Delete").run()

        at.number_input(
            key="delete_record_id"
        ).set_value(record_id).run()

        delete_button = next(
            button for button in at.button
            if button.label == "Delete record"
        )

        check_result(
            delete_button.disabled,
            "Delete confirmation protection"
        )

        at.checkbox(
            key=f"confirm_delete_{record_id}"
        ).set_value(True).run()

        click_button(at, "Delete record")

        check_app(at)

        check_result(
            get_records(db_path) == before_records,
            "Delete record test"
        )

        # Test 8: Analytics / 数据分析

        print("\n--- Test 8: Basket Analytics ---")

        at.button(key="nav_" + "Basket Analytics").click().run()

        analyses = [
            "Dataset Summary",
            "Most Purchased Items",
            "Least Purchased Items",
            "Most Active Members",
            "Daily Activity",
            "Monthly Activity",
            "Basket Size Analysis"
        ]

        for analysis in analyses:

            at.selectbox(
                key="analysis_type"
            ).set_value(analysis).run()

            check_app(at)

            check_result(
                len(at.dataframe) > 0,
                analysis
            )

        # Test 9: Graph Algorithms / 图算法

        print("\n--- Test 9: Graph Algorithms ---")

        at.button(key="nav_" + "Item Relationships").click().run()

        graph_modes = [
            "Frequent Item Pairs",
            "Related Item Recommendations",
            "Breadth-First Search (BFS)"
        ]

        for mode in graph_modes:

            at.selectbox(
                key="graph_mode"
            ).set_value(mode).run()

            check_app(at)

            check_result(
                len(at.dataframe) > 0,
                mode
            )

        # Test 10: Visualisations / 数据可视化

        print("\n--- Test 10: Visualisations ---")

        at.button(key="nav_" + "Visualisations").click().run()

        charts = [
            "Top Purchased Items",
            "Monthly Activity",
            "Most Active Members",
            "Basket Size Distribution",
            "Item Co-occurrence Network"
        ]

        for chart in charts:

            at.selectbox(
                key="chart_type"
            ).set_value(chart).run()

            check_app(at)

            print(chart + " page passed.")

        # Test 11: Reports / 报告导出

        print("\n--- Test 11: Report Export ---")

        at.button(key="nav_" + "Data & Reports").click().run()

        click_button(at, "Generate report")

        check_app(at)

        report_bytes = at.session_state["report_bytes"]

        with zipfile.ZipFile(
            io.BytesIO(report_bytes)
        ) as archive:

            check_result(
                len(archive.namelist()) == 11
                and "dataset_summary.csv" in archive.namelist()
                and "frequent_item_pairs.csv" in archive.namelist(),
                "Report ZIP export test"
            )

        # Test 12: Activity Log / 操作日志

        print("\n--- Test 12: Activity Log ---")

        at.radio(
            key="data_section"
        ).set_value("Activity Log").run()

        check_app(at)

        logger = ActivityLogger(
            db_path.parent / "activity.log"
        )

        actions = [
            entry["action"]
            for entry in logger.read_logs()
        ]

        check_result(
            "ADD_RECORD" in actions
            and "UPDATE_RECORD" in actions
            and "DELETE_RECORD" in actions
            and "GENERATE_REPORT" in actions,
            "Activity log test"
        )

        check_result(
            get_records(db_path) == before_records,
            "Application database preservation test"
        )


# ==================================================
# Import Tests / 数据导入测试
# ==================================================

def test_dataset_import(db_path):

    print("\n--- Test 13: Dataset Import Validation ---")

    valid_csv = db_path.parent / "valid_dataset.csv"

    valid_csv.write_text(
        "Member_number,Date,itemDescription\n"
        "2001,01-01-2015,bread\n"
        "2001,01-01-2015,whole milk\n"
        "2002,02-01-2015,apple\n"
        "2002,02-01-2015,yogurt\n",
        encoding="utf-8"
    )

    invalid_csv = db_path.parent / "invalid_dataset.csv"

    invalid_csv.write_text(
        "Member_number,Date,itemDescription\n"
        "2001,01-01-2015,bread\n"
        "2001,01-01-2015,whole milk\n"
        "2002,invalid-date,apple\n",
        encoding="utf-8"
    )

    before_records = get_records(db_path)

    with closing(
        sqlite3.connect(str(db_path))
    ) as connection:

        connection.execute("PRAGMA foreign_keys = ON")

        repository = BasketRepository(connection)

        service = DatasetService(
            connection,
            db_path
        )

        # Invalid dataset must not replace existing data
        # 无效数据不得覆盖原有数据

        rejected = False

        try:

            service.replace_from_csv(invalid_csv)

        except (ValueError, RuntimeError):

            rejected = True

        check_result(
            rejected
            and repository.get_all_records() == before_records,
            "Invalid dataset rejection test"
        )

        # Test 14: Transaction rollback / 事务回滚

        print("\n--- Test 14: Import Rollback ---")

        connection.execute("""
            CREATE TRIGGER test_import_failure
            BEFORE INSERT ON basket_items
            BEGIN
                SELECT RAISE(ABORT, 'Test import failure');
            END;
        """)

        connection.commit()

        failed = False

        try:

            service.replace_from_csv(valid_csv)

        except sqlite3.Error:

            failed = True

        check_result(
            failed
            and repository.get_all_records() == before_records,
            "Import rollback test"
        )

        connection.execute(
            "DROP TRIGGER test_import_failure"
        )

        connection.commit()

        # Test 15: Successful Import / 正式导入

        print("\n--- Test 15: Successful Import ---")

        summary, backup_path = (
            service.replace_from_csv(valid_csv)
        )

        records = repository.get_all_records()

        check_result(
            summary["total_records"] == 4
            and summary["total_baskets"] == 2
            and summary["active_members"] == 2
            and summary["purchased_items"] == 4
            and len(records) == 4
            and set(row[2] for row in records) == {2001, 2002},
            "Dataset replacement test"
        )

        # Test 16: Backup and integrity / 副本及完整性

        print("\n--- Test 16: Database Integrity ---")

        violations = connection.execute(
            "PRAGMA foreign_key_check"
        ).fetchall()

        check_result(
            violations == []
            and backup_path.is_file()
            and get_records(backup_path) == before_records,
            "Database backup and integrity test"
        )

        # Test 17: CSV Export / CSV导出

        print("\n--- Test 17: CSV Export ---")

        exporter = ReportExporter()

        csv_data = exporter.export_records(records)

        csv_text = csv_data.decode("utf-8-sig")

        check_result(
            "Record ID,Basket ID,Member ID,Date,Product"
            in csv_text
            and "whole milk" in csv_text
            and len(csv_text.strip().splitlines()) == 5,
            "CSV export test"
        )


# ==================================================
# Main Test Program / 主测试程序
# ==================================================

def main():

    print("=========================================")
    print("BasketIQ Full Streamlit System Testing")
    print("=========================================")

    try:

        with TemporaryDirectory() as directory:

            db_path = (
                Path(directory) / "test_supermarket.db"
            )

            create_test_database(db_path)

            test_application(db_path)

            test_dataset_import(db_path)

        print("\n=========================================")
        print("All Streamlit system tests passed.")
        print("=========================================")

        return 0

    except Exception as error:

        print("\nTest error:", error)

        return 1


if __name__ == "__main__":

    raise SystemExit(main())


