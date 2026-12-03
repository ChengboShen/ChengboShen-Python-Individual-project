
import sqlite3

from data_loader import DataLoader
from data_cleaner import DataCleaner
from database_manager import DatabaseManager
from basket_repository import BasketRepository


# ==================================================
# Main Program
# 主程序
# ==================================================

def main():

    print("==========================================")
    print("Supermarket Basket Data Management System")
    print("==========================================")

    # Create a database manager object
    # 创建数据库管理对象
    db_manager = DatabaseManager("supermarket.db")

    try:

        # ==========================================
        # Stage 1: Data Loading
        # 阶段1：数据加载
        # ==========================================

        loader = DataLoader(
            "Supermarket_dataset_PAI.csv"
        )

        raw_data = loader.load_data()

        loader.inspect_data(raw_data)

        # ==========================================
        # Stage 2: Data Cleaning
        # 阶段2：数据清洗
        # ==========================================

        cleaner = DataCleaner(raw_data)

        cleaned_data, basket_summary = (
            cleaner.clean_data()
        )

        cleaner.display_cleaning_summary()

        cleaner.export_data()

        # ==========================================
        # Stage 3: Database Connection
        # 阶段3：数据库连接
        # ==========================================

        db_manager.connect()

        # ==========================================
        # Stage 4: Database Initialisation
        # 阶段4：数据库初始化
        # ==========================================

        db_manager.create_tables()

        db_manager.verify_tables()

        db_manager.create_indexes()

        db_manager.verify_indexes()

        # ==========================================
        # Stage 5: Initial Data Import
        # 阶段5：初始数据导入
        # ==========================================

        imported = db_manager.insert_data(
            cleaned_data
        )

        if imported:

            print("\nInitial database import completed.")

            # Verify the initial imported dataset
            # 验证初次导入的数据
            db_manager.verify_database(
                cleaned_data
            )

        else:

            # Preserve existing database records
            # 保留数据库中的现有记录
            print("\nExisting database records retained.")

        # ==========================================
        # Stage 6: Runtime Integrity Check
        # 阶段6：运行时完整性检查
        # ==========================================

        cursor = db_manager.connection.cursor()

        try:

            # Check foreign key integrity
            # 检查外键完整性
            cursor.execute("PRAGMA foreign_key_check")

            violations = cursor.fetchall()

            if violations:

                raise ValueError(
                    "Foreign key violations detected."
                )

            # Check for empty baskets
            # 检查是否存在空购物篮
            cursor.execute("""
                SELECT COUNT(*)
                FROM transactions

                LEFT JOIN basket_items
                ON transactions.basket_id =
                   basket_items.basket_id

                WHERE basket_items.record_id IS NULL
            """)

            empty_baskets = cursor.fetchone()[0]

            if empty_baskets > 0:

                raise ValueError(
                    "Empty baskets detected."
                )

            print("\nRuntime integrity checks passed.")

        finally:

            cursor.close()

        # ==========================================
        # Stage 7: Repository Initialisation
        # 阶段7：数据访问类初始化
        # ==========================================

        repository = BasketRepository(
            db_manager.connection
        )

        # Retrieve current purchase records
        # 获取数据库当前的购买记录
        records = repository.get_all_records()

        print("\n========== Purchase Records ==========")

        print("Total purchase records:", len(records))

        print("\nFirst five purchase records:")

        for record in records[:5]:

            print(record)

        # ==========================================
        # Stage 8: System Status
        # 阶段8：系统运行状态
        # ==========================================

        print("\n==========================================")
        print("System initialised successfully.")
        print("All operations completed successfully.")
        print("==========================================")

    except (
        OSError,
        ValueError,
        RuntimeError,
        OverflowError,
        sqlite3.Error
    ) as error:

        # Handle system errors
        # 处理系统运行异常
        print(f"\nError: {error}")

        return 1

    finally:

        # Close the database connection
        # 关闭数据库连接
        db_manager.close()

    return 0


# Execute the main program
# 执行主程序
if __name__ == "__main__":
    raise SystemExit(main())
