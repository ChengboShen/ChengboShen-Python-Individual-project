
import sqlite3
import pandas as pd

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
        # Stage 4: Database Tables
        # 阶段4：数据库表
        # ==========================================

        db_manager.create_tables()

        db_manager.verify_tables()

        # ==========================================
        # Stage 5: Database Indexes
        # 阶段5：数据库索引
        # ==========================================

        db_manager.create_indexes()

        db_manager.verify_indexes()

        # ==========================================
        # Stage 6: Data Insertion
        # 阶段6：数据导入
        # ==========================================

        imported = db_manager.insert_data(cleaned_data)

        if imported:
            print("\nInitial database import completed.")
        else:
            print("\nExisting database records retained.")

        # ==========================================
        # Stage 7: Database Integrity Verification
        # 阶段7：数据库完整性验证
        # ==========================================

        db_manager.verify_database(cleaned_data)

        # ==========================================
        # Stage 8: Retrieve Purchase Records
        # 阶段8：查询商品购买记录
        # ==========================================

        repository = BasketRepository(
            db_manager.connection
        )

        records = repository.get_all_records()

        print("\n========== Purchase Records ==========")

        print("Total retrieved records:", len(records))

        print("\nFirst five purchase records:")

        for record in records[:5]:
            print(record)

        # Verify the number of retrieved records
        # 验证查询记录数量
        if len(records) != len(cleaned_data):
            raise ValueError(
                "Retrieved record count mismatch."
            )

        print("\nPurchase record retrieval test passed.")

        # ==========================================
        # Stage 9: Search by Member ID
        # 阶段9：根据会员编号查询
        # ==========================================

        print("\n========== Member Search ==========")

        # Select an existing member for testing
        # 选择一位已存在的会员进行测试
        test_member_id = 1808

        member_records = repository.search_by_member(
            test_member_id
        )

        print("Member ID:", test_member_id)

        print(
            "Total purchase records:",
            len(member_records)
        )

        print("\nFirst five matching records:")

        for record in member_records[:5]:
            print(record)

        # Obtain expected records from cleaned data
        # 从清洗后的数据中获取预期记录
        expected_records = cleaned_data[
            cleaned_data["Member_number"] == test_member_id
        ]

        print(
            "\nExpected purchase records:",
            len(expected_records)
        )

        # Compare actual and expected record counts
        # 比较实际与预期记录数量
        if len(member_records) != len(expected_records):
            raise ValueError(
                "Member search record count mismatch."
            )

        # Check the member ID of each returned record
        # 检查每条返回记录的会员编号
        for record in member_records:

            if record[2] != test_member_id:
                raise ValueError(
                    "Incorrect member record returned."
                )

        print("Existing member search test passed.")

        # ------------------------------------------
        # Test 2: Non-existing Member
        # 测试2：不存在的会员
        # ------------------------------------------

        missing_member_id = int(
            cleaned_data["Member_number"].max()
        ) + 1

        missing_records = repository.search_by_member(
            missing_member_id
        )

        print("\nNon-existing member ID:", missing_member_id)

        print("Returned records:", len(missing_records))

        if missing_records:
            raise ValueError(
                "Non-existing member search failed."
            )

        print("Non-existing member search test passed.")

        # ------------------------------------------
        # Test 3: Invalid Member ID
        # 测试3：无效会员编号
        # ------------------------------------------

        try:

            repository.search_by_member(-1)

        except ValueError as error:

            print("\nInvalid input:", -1)
            print("Validation message:", error)
            print("Invalid member ID test passed.")

        else:

            raise ValueError(
                "Invalid member ID test failed."
            )

        print("\nAll member search tests passed.")

        # ==========================================
        # Stage 10: Search by Item Name
        # 阶段10：根据商品名称查询
        # ==========================================

        print("\n========== Item Search ==========")

        # ------------------------------------------
        # Test 1: Exact Item Search
        # 测试1：精确商品查询
        # ------------------------------------------

        test_item = "whole milk"

        exact_records = repository.search_by_item(
            test_item,
            True
        )

        print("\n--- Exact Item Search ---")

        print("Item name:", test_item)

        print(
            "Total purchase records:",
            len(exact_records)
        )

        print("\nFirst five matching records:")

        for record in exact_records[:5]:
            print(record)

        # Get expected records from the cleaned dataset
        # 从清洗后的数据集中获取预期记录
        expected_items = cleaned_data[
            cleaned_data["itemDescription"] == test_item
        ]

        print(
            "\nExpected purchase records:",
            len(expected_items)
        )

        if len(exact_records) != len(expected_items):
            raise ValueError(
                "Exact item search count mismatch."
            )

        for record in exact_records:

            if record[4] != test_item:
                raise ValueError(
                    "Incorrect item record returned."
                )

        print("Exact item search test passed.")

        # ------------------------------------------
        # Test 2: Partial Item Search
        # 测试2：模糊商品查询
        # ------------------------------------------

        keyword = "milk"

        partial_records = repository.search_by_item(
            keyword,
            False
        )

        print("\n--- Partial Item Search ---")

        print("Search keyword:", keyword)

        print(
            "Total matching records:",
            len(partial_records)
        )

        # Find expected matching records
        # 查找预期符合条件的记录
        expected_partial = cleaned_data[
            cleaned_data["itemDescription"].str.contains(
                keyword,
                regex=False
            )
        ]

        print(
            "Expected matching records:",
            len(expected_partial)
        )

        if len(partial_records) != len(expected_partial):
            raise ValueError(
                "Partial item search count mismatch."
            )

        # Store unique matching products
        # 保存符合条件的不重复商品
        matched_items = set()

        for record in partial_records:

            if keyword not in record[4]:
                raise ValueError(
                    "Incorrect partial item match."
                )

            matched_items.add(record[4])

        print("\nMatching product names:")

        for item in sorted(matched_items):
            print(item)

        print("Partial item search test passed.")

        # ------------------------------------------
        # Test 3: Input Standardisation
        # 测试3：输入标准化
        # ------------------------------------------

        normalised_records = repository.search_by_item(
            "  WHOLE   MILK  "
        )

        print("\n--- Input Standardisation ---")

        print("Input: '  WHOLE   MILK  '")

        if normalised_records != exact_records:
            raise ValueError(
                "Item name standardisation failed."
            )

        print("Input standardisation test passed.")

        # ------------------------------------------
        # Test 4: Non-existing Item
        # 测试4：查询不存在的商品
        # ------------------------------------------

        missing_item = "non_existing_test_product"

        missing_items = repository.search_by_item(
            missing_item
        )

        print("\n--- Non-existing Item ---")

        print("Item name:", missing_item)

        print("Returned records:", len(missing_items))

        if missing_items:
            raise ValueError(
                "Non-existing item search failed."
            )

        print("Non-existing item search test passed.")

        # ------------------------------------------
        # Test 5: Invalid Item Name
        # 测试5：无效商品名称
        # ------------------------------------------

        print("\n--- Invalid Item Input ---")

        try:

            repository.search_by_item("   ")

        except ValueError as error:

            print("Validation message:", error)
            print("Invalid item name test passed.")

        else:

            raise ValueError(
                "Invalid item name test failed."
            )

        print("\nAll item search tests passed.")

        # ==========================================
        # Stage 11: Search by Date
        # 阶段11：根据购买日期查询
        # ==========================================

        print("\n========== Date Search ==========")

        # ------------------------------------------
        # Test 1: Search for an Existing Date
        # 测试1：查询存在购买记录的日期
        # ------------------------------------------

        test_date = "2015-07-21"

        date_records = repository.search_by_date(
            test_date
        )

        print("\n--- Existing Date Search ---")

        print("Transaction date:", test_date)

        print(
            "Total purchase records:",
            len(date_records)
        )

        print("\nFirst five matching records:")

        for record in date_records[:5]:
            print(record)

        # Retrieve expected records from cleaned data
        # 从清洗后的数据中获取预期记录
        expected_date_records = cleaned_data[
            cleaned_data["Date"].dt.strftime(
                "%Y-%m-%d"
            ) == test_date
        ]

        print(
            "\nExpected purchase records:",
            len(expected_date_records)
        )

        # Compare actual and expected record counts
        # 比较实际与预期记录数量
        if len(date_records) != len(expected_date_records):

            raise ValueError(
                "Date search record count mismatch."
            )

        # Verify the date of every returned record
        # 验证每条返回记录的日期
        for record in date_records:

            if record[3] != test_date:

                raise ValueError(
                    "Incorrect transaction date returned."
                )

        print("Existing date search test passed.")

        # ------------------------------------------
        # Test 2: Alternative Date Format
        # 测试2：另一种日期格式
        # ------------------------------------------

        alternative_date = "21-07-2015"

        alternative_records = repository.search_by_date(
            alternative_date
        )

        print("\n--- Alternative Date Format ---")

        print("Input date:", alternative_date)

        if alternative_records != date_records:

            raise ValueError(
                "Date format standardisation failed."
            )

        print("Alternative date format test passed.")

        # ------------------------------------------
        # Test 3: Date Without Purchase Records
        # 测试3：没有购买记录的日期
        # ------------------------------------------

        # Select a date after the last transaction
        # 选择最后一个交易日期之后的日期
        missing_date = (
            cleaned_data["Date"].max()
            + pd.Timedelta(days=1)
        ).strftime("%Y-%m-%d")

        missing_date_records = repository.search_by_date(
            missing_date
        )

        print("\n--- Date Without Purchase Records ---")

        print("Transaction date:", missing_date)

        print(
            "Returned records:",
            len(missing_date_records)
        )

        if missing_date_records:

            raise ValueError(
                "Empty date search test failed."
            )

        print("Empty date search test passed.")

        # ------------------------------------------
        # Test 4: Invalid Calendar Date
        # 测试4：无效日历日期
        # ------------------------------------------

        print("\n--- Invalid Calendar Date ---")

        try:

            repository.search_by_date("2015-02-30")

        except ValueError as error:

            print("Input date: 2015-02-30")
            print("Validation message:", error)
            print("Invalid calendar date test passed.")

        else:

            raise ValueError(
                "Invalid calendar date test failed."
            )

        # ------------------------------------------
        # Test 5: Invalid Date Format
        # 测试5：无效日期格式
        # ------------------------------------------

        print("\n--- Invalid Date Format ---")

        try:

            repository.search_by_date("abc")

        except ValueError as error:

            print("Input date: abc")
            print("Validation message:", error)
            print("Invalid date format test passed.")

        else:

            raise ValueError(
                "Invalid date format test failed."
            )

        # ------------------------------------------
        # Test 6: Empty Date Input
        # 测试6：空日期输入
        # ------------------------------------------

        print("\n--- Empty Date Input ---")

        try:

            repository.search_by_date("")

        except ValueError as error:

            print("Validation message:", error)
            print("Empty date input test passed.")

        else:

            raise ValueError(
                "Empty date input test failed."
            )

        print("\nAll date search tests passed.")

        # ==========================================
        # Stage 12: Search by Date Range
        # 阶段12：根据日期范围查询
        # ==========================================

        print("\n========== Date Range Search ==========")

        # ------------------------------------------
        # Test 1: Valid Date Range
        # 测试1：有效日期范围
        # ------------------------------------------

        start_date = "2015-07-01"
        end_date = "2015-07-31"

        range_records = repository.search_by_date_range(
            start_date,
            end_date
        )

        print("\n--- Valid Date Range ---")

        print("Start date:", start_date)
        print("End date:", end_date)

        print(
            "Total purchase records:",
            len(range_records)
        )

        print("\nFirst five matching records:")

        for record in range_records[:5]:
            print(record)

        # Convert cleaned dates to standard strings
        # 将清洗后的日期转换为标准字符串
        cleaned_dates = cleaned_data["Date"].dt.strftime(
            "%Y-%m-%d"
        )

        # Retrieve expected records from cleaned data
        # 从清洗后的数据中获取预期记录
        expected_range_records = cleaned_data[
            (cleaned_dates >= start_date)
            & (cleaned_dates <= end_date)
        ]

        print(
            "\nExpected purchase records:",
            len(expected_range_records)
        )

        # Compare actual and expected record counts
        # 比较实际记录数量与预期记录数量
        if len(range_records) != len(expected_range_records):

            raise ValueError(
                "Date range search count mismatch."
            )

        # Check the date of every returned record
        # 检查每一条返回记录的日期
        for record in range_records:

            if not start_date <= record[3] <= end_date:

                raise ValueError(
                    "Record outside the date range."
                )

        print("Valid date range test passed.")

        # ------------------------------------------
        # Test 2: Same Start and End Date
        # 测试2：起始日期与结束日期相同
        # ------------------------------------------

        single_date = "2015-07-21"

        single_day_records = repository.search_by_date_range(
            single_date,
            single_date
        )

        expected_single_day = repository.search_by_date(
            single_date
        )

        print("\n--- Same Start and End Date ---")

        print("Transaction date:", single_date)

        print(
            "Returned records:",
            len(single_day_records)
        )

        if single_day_records != expected_single_day:

            raise ValueError(
                "Single-day date range test failed."
            )

        print("Single-day date range test passed.")

        # ------------------------------------------
        # Test 3: Alternative Date Format
        # 测试3：另一种日期格式
        # ------------------------------------------

        alternative_range = repository.search_by_date_range(
            "01-07-2015",
            "31-07-2015"
        )

        print("\n--- Alternative Date Format ---")

        print("Start date: 01-07-2015")
        print("End date: 31-07-2015")

        if alternative_range != range_records:

            raise ValueError(
                "Date range standardisation failed."
            )

        print("Alternative date range format test passed.")

        # ------------------------------------------
        # Test 4: Empty Date Range
        # 测试4：没有购买记录的日期范围
        # ------------------------------------------

        last_date = cleaned_data["Date"].max()

        empty_start = (
            last_date + pd.Timedelta(days=1)
        ).strftime("%Y-%m-%d")

        empty_end = (
            last_date + pd.Timedelta(days=30)
        ).strftime("%Y-%m-%d")

        empty_range_records = repository.search_by_date_range(
            empty_start,
            empty_end
        )

        print("\n--- Empty Date Range ---")

        print("Start date:", empty_start)
        print("End date:", empty_end)

        print(
            "Returned records:",
            len(empty_range_records)
        )

        if empty_range_records:

            raise ValueError(
                "Empty date range search failed."
            )

        print("Empty date range test passed.")

        # ------------------------------------------
        # Test 5: Reversed Date Range
        # 测试5：日期范围顺序错误
        # ------------------------------------------

        print("\n--- Reversed Date Range ---")

        try:

            repository.search_by_date_range(
                "2015-07-31",
                "2015-07-01"
            )

        except ValueError as error:

            print("Validation message:", error)
            print("Reversed date range test passed.")

        else:

            raise ValueError(
                "Reversed date range test failed."
            )

        # ------------------------------------------
        # Test 6: Invalid Date Input
        # 测试6：无效日期输入
        # ------------------------------------------

        print("\n--- Invalid Date Range Input ---")

        try:

            repository.search_by_date_range(
                "2015-02-30",
                "2015-07-31"
            )

        except ValueError as error:

            print("Validation message:", error)
            print("Invalid date range input test passed.")

        else:

            raise ValueError(
                "Invalid date range input test failed."
            )

        print("\nAll date range search tests passed.")

        # ==========================================
        # Final Result
        # 最终运行结果
        # ==========================================

        print("\n==========================================")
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

        # Always close the database connection
        # 始终关闭数据库连接
        db_manager.close()

    return 0


# Execute the main program
# 执行主程序
if __name__ == "__main__":
    raise SystemExit(main())
