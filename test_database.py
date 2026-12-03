
import sqlite3

from data_loader import DataLoader
from data_cleaner import DataCleaner
from database_manager import DatabaseManager


# ==================================================
# Database Test Program
# 数据库测试程序
# ==================================================

def main():

    print("==========================================")
    print("Database Testing")
    print("==========================================")

    # Create an independent in-memory database
    # 创建独立的内存数据库
    db_manager = DatabaseManager(":memory:")

    try:

        # ==========================================
        # Test Preparation
        # 测试准备
        # ==========================================

        loader = DataLoader(
            "Supermarket_dataset_PAI.csv"
        )

        raw_data = loader.load_data()

        cleaner = DataCleaner(raw_data)

        cleaned_data, basket_summary = (
            cleaner.clean_data()
        )

        # Connect to the test database
        # 连接测试数据库
        db_manager.connect()

        # ==========================================
        # Test 1: Table Creation
        # 测试1：数据库表创建
        # ==========================================

        print("\n--- Test 1: Table Creation ---")

        db_manager.create_tables()

        db_manager.verify_tables()

        print("Table creation test passed.")

        # ==========================================
        # Test 2: Index Creation
        # 测试2：数据库索引创建
        # ==========================================

        print("\n--- Test 2: Index Creation ---")

        db_manager.create_indexes()

        db_manager.verify_indexes()

        print("Index creation test passed.")

        # ==========================================
        # Test 3: Initial Data Import
        # 测试3：初始数据导入
        # ==========================================

        print("\n--- Test 3: Initial Data Import ---")

        imported = db_manager.insert_data(
            cleaned_data
        )

        if not imported:

            raise ValueError(
                "Initial data import test failed."
            )

        print("Initial data import test passed.")

        # ==========================================
        # Test 4: Database Integrity
        # 测试4：数据库完整性
        # ==========================================

        print("\n--- Test 4: Database Integrity ---")

        db_manager.verify_database(
            cleaned_data
        )

        print("Database integrity test passed.")

        # ==========================================
        # Test 5: Repeated Data Import
        # 测试5：重复数据导入
        # ==========================================

        print("\n--- Test 5: Repeated Data Import ---")

        imported_again = db_manager.insert_data(
            cleaned_data
        )

        if imported_again:

            raise ValueError(
                "Repeated data import was not prevented."
            )

        # Verify that existing records remain unchanged
        # 验证现有数据没有发生变化
        db_manager.verify_database(
            cleaned_data
        )

        print("Repeated data import test passed.")

        # ==========================================
        # Final Test Result
        # 最终测试结果
        # ==========================================

        print("\n==========================================")
        print("All database tests passed.")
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

        # Closing the connection removes the test database
        # 关闭连接后内存测试数据库自动消失
        db_manager.close()

    return 0


# Execute the test program
# 执行测试程序
if __name__ == "__main__":
    raise SystemExit(main())
