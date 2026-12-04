
import io
import json
import sqlite3
import zipfile

from contextlib import closing
from datetime import datetime
from pathlib import Path

import pandas as pd

from data_loader import DataLoader
from data_cleaner import DataCleaner
from database_manager import DatabaseManager
from basket_analytics import BasketAnalytics


RECORD_COLUMNS = [
    "Record ID",
    "Basket ID",
    "Member ID",
    "Date",
    "Product"
]


# ==================================================
# Report Exporter / 报告导出
# ==================================================

class ReportExporter:

    def to_csv(self, records, columns):

        df = pd.DataFrame(records, columns=columns)

        return df.to_csv(index=False).encode("utf-8-sig")

    def export_records(self, records):

        return self.to_csv(records, RECORD_COLUMNS)

    def export_report(self, analytics):

        summary = analytics.get_dataset_summary()

        item_limit = max(1, summary["purchased_items"])
        member_limit = max(1, summary["active_members"])

        graph = analytics.build_item_graph()

        reports = [
            (
                "dataset_summary.csv",
                list(summary.items()),
                ["Metric", "Value"]
            ),
            (
                "product_frequencies.csv",
                analytics.get_most_purchased_items(item_limit),
                ["Product", "Purchase Records"]
            ),
            (
                "least_purchased_items.csv",
                analytics.get_least_purchased_items(10),
                ["Product", "Purchase Records"]
            ),
            (
                "member_activity.csv",
                analytics.get_most_active_members(member_limit),
                ["Member ID", "Baskets", "Purchase Records"]
            ),
            (
                "daily_activity.csv",
                analytics.get_daily_activity(),
                ["Date", "Baskets", "Purchase Records"]
            ),
            (
                "monthly_activity.csv",
                analytics.get_monthly_activity(),
                ["Month", "Baskets", "Purchase Records"]
            ),
            (
                "basket_statistics.csv",
                list(analytics.get_basket_size_statistics().items()),
                ["Metric", "Value"]
            ),
            (
                "basket_distribution.csv",
                analytics.get_basket_size_distribution(),
                ["Basket Size", "Frequency"]
            ),
            (
                "largest_baskets.csv",
                analytics.get_largest_baskets(10),
                [
                    "Basket ID",
                    "Member ID",
                    "Date",
                    "Basket Size",
                    "Unique Items"
                ]
            ),
            (
                "graph_summary.csv",
                list(graph.get_graph_summary().items()),
                ["Metric", "Value"]
            ),
            (
                "frequent_item_pairs.csv",
                graph.get_frequent_pairs(100),
                ["Product A", "Product B", "Shared Baskets"]
            )
        ]

        # Generate a ZIP report / 生成ZIP分析报告
        buffer = io.BytesIO()

        with zipfile.ZipFile(
            buffer,
            "w",
            compression=zipfile.ZIP_DEFLATED
        ) as archive:

            for filename, records, columns in reports:

                archive.writestr(
                    filename,
                    self.to_csv(records, columns)
                )

        return buffer.getvalue()


# ==================================================
# Activity Logger / 操作日志
# ==================================================

class ActivityLogger:

    def __init__(self, log_path):

        self.log_path = Path(log_path)

    def log(self, action, details=""):

        entry = {
            "timestamp": datetime.now().isoformat(
                timespec="seconds"
            ),
            "action": action,
            "details": str(details)
        }

        with self.log_path.open(
            "a",
            encoding="utf-8"
        ) as file:

            file.write(
                json.dumps(entry, ensure_ascii=False) + "\n"
            )

    def read_logs(self):

        if not self.log_path.exists():

            return []

        records = []

        with self.log_path.open(
            "r",
            encoding="utf-8"
        ) as file:

            for line in file:

                if line.strip():

                    records.append(json.loads(line))

        return records


# ==================================================
# Dataset Service / 数据集管理
# ==================================================

class DatasetService:

    TABLES = [
        (
            "members",
            ("member_id",)
        ),
        (
            "items",
            ("item_id", "item_name")
        ),
        (
            "transactions",
            (
                "basket_id",
                "member_id",
                "transaction_date"
            )
        ),
        (
            "basket_items",
            (
                "record_id",
                "basket_id",
                "item_id"
            )
        )
    ]

    def __init__(self, connection, db_path):

        self.connection = connection
        self.db_path = Path(db_path)

    def _create_database_backup(self):

        folder = self.db_path.parent / "database_backups"

        folder.mkdir(parents=True, exist_ok=True)

        timestamp = datetime.now().strftime(
            "%Y%m%d_%H%M%S_%f"
        )

        backup_path = folder / f"supermarket_{timestamp}.db"

        with closing(
            sqlite3.connect(str(backup_path))
        ) as backup_connection:

            self.connection.backup(backup_connection)

        return backup_path

    def replace_from_csv(self, csv_path):

        # Load and clean data / 加载并清洗数据
        loader = DataLoader(str(csv_path))

        raw_data = loader.load_data()

        original_count = len(raw_data)

        cleaner = DataCleaner(raw_data)

        cleaned_data, _ = cleaner.clean_data()

        if cleaned_data.empty:

            raise ValueError(
                "The uploaded dataset contains no valid records."
            )

        # Reject incomplete imports / 拒绝有无效记录的覆盖导入
        if len(cleaned_data) != original_count:

            raise ValueError(
                "Invalid records were found. "
                "Correct the CSV before replacing the database."
            )

        # Prepare a temporary database / 准备临时数据库
        staging_db = DatabaseManager(":memory:")

        try:

            staging_db.connect()
            staging_db.create_tables()
            staging_db.create_indexes()

            imported = staging_db.insert_data(cleaned_data)

            if not imported:

                raise RuntimeError(
                    "Temporary database import failed."
                )

            staging_db.verify_database(cleaned_data)

            staging_analytics = BasketAnalytics(
                staging_db.connection
            )

            summary = staging_analytics.get_dataset_summary()

            if summary["total_records"] != len(cleaned_data):

                raise RuntimeError(
                    "Imported record count does not match."
                )

            # Read validated data / 读取已经验证的数据
            snapshots = {}

            for table, columns in self.TABLES:

                column_names = ", ".join(columns)

                query = (
                    f"SELECT {column_names} FROM {table} "
                    f"ORDER BY {columns[0]}"
                )

                snapshots[table] = (
                    staging_db.connection.execute(query).fetchall()
                )

            if self.connection.in_transaction:

                raise RuntimeError(
                    "Another database transaction is active."
                )

            # Preserve the existing database / 保留旧数据库
            backup_path = self._create_database_backup()

            # Replace data within a transaction
            # 在事务内替换数据
            try:

                self.connection.execute("BEGIN IMMEDIATE")

                for table, columns in reversed(self.TABLES):

                    self.connection.execute(
                        f"DELETE FROM {table}"
                    )

                for table, columns in self.TABLES:

                    column_names = ", ".join(columns)

                    placeholders = ", ".join(
                        ["?"] * len(columns)
                    )

                    query = (
                        f"INSERT INTO {table} ({column_names}) "
                        f"VALUES ({placeholders})"
                    )

                    self.connection.executemany(
                        query,
                        snapshots[table]
                    )

                # Verify copied records / 验证复制结果
                for table, columns in self.TABLES:

                    column_names = ", ".join(columns)

                    query = (
                        f"SELECT {column_names} FROM {table} "
                        f"ORDER BY {columns[0]}"
                    )

                    actual = (
                        self.connection.execute(query).fetchall()
                    )

                    if actual != snapshots[table]:

                        raise RuntimeError(
                            f"Verification failed: {table}"
                        )

                violations = self.connection.execute(
                    "PRAGMA foreign_key_check"
                ).fetchall()

                if violations:

                    raise RuntimeError(
                        "Foreign key validation failed."
                    )

                self.connection.commit()

            except Exception:

                self.connection.rollback()

                raise

            return summary, backup_path

        finally:

            staging_db.close()
