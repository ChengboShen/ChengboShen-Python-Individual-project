
import sqlite3

from database_manager import DatabaseManager
from basket_repository import BasketRepository


# ==================================================
# Repository Test Program
# 数据访问类测试程序
# ==================================================

def main():

    db_manager = DatabaseManager("supermarket.db")

    try:

        # Connect to the existing database
        # 连接现有数据库
        db_manager.connect()

        # Create a repository object
        # 创建数据访问类对象
        repository = BasketRepository(
            db_manager.connection
        )

        # Retrieve all records as the test baseline
        # 获取全部记录作为测试基准
        all_records = repository.get_all_records()

        if not all_records:
            raise ValueError("The database is empty.")

        print("\n========== Multiple Criteria Filtering ==========")

        # ==========================================
        # Test 1: No Filter Conditions
        # 测试1：不设置筛选条件
        # ==========================================

        records = repository.filter_records()

        print("\n--- No Filter Conditions ---")

        print("Expected records:", len(all_records))
        print("Actual records:", len(records))

        if sorted(records) != sorted(all_records):
            raise ValueError(
                "No-filter test failed."
            )

        print("No-filter test passed.")

        # ==========================================
        # Test 2: Member and Item Filter
        # 测试2：会员与商品组合筛选
        # ==========================================

        member_id = 1808
        item_name = "whole milk"

        records = repository.filter_records(
            member_id=member_id,
            item_name=item_name
        )

        # Calculate expected results using a loop
        # 使用循环计算预期结果
        expected_records = []

        for record in all_records:

            if record[2] == member_id:

                if record[4] == item_name:

                    expected_records.append(record)

        print("\n--- Member and Item Filter ---")

        print("Member ID:", member_id)
        print("Item name:", item_name)

        print("Expected records:", len(expected_records))
        print("Actual records:", len(records))

        for record in records[:5]:
            print(record)

        if sorted(records) != sorted(expected_records):

            raise ValueError(
                "Member and item filter test failed."
            )

        print("Member and item filter test passed.")

        # ==========================================
        # Test 3: Item and Date Range Filter
        # 测试3：商品与日期范围组合筛选
        # ==========================================

        item_name = "whole milk"
        start_date = "2015-07-01"
        end_date = "2015-07-31"

        records = repository.filter_records(
            item_name=item_name,
            start_date=start_date,
            end_date=end_date
        )

        expected_records = []

        for record in all_records:

            if record[4] == item_name:

                if start_date <= record[3] <= end_date:

                    expected_records.append(record)

        print("\n--- Item and Date Range Filter ---")

        print("Item name:", item_name)
        print("Start date:", start_date)
        print("End date:", end_date)

        print("Expected records:", len(expected_records))
        print("Actual records:", len(records))

        for record in records[:5]:
            print(record)

        if sorted(records) != sorted(expected_records):

            raise ValueError(
                "Item and date range filter test failed."
            )

        print("Item and date range filter test passed.")

        # ==========================================
        # Test 4: All Filter Conditions
        # 测试4：全部条件组合筛选
        # ==========================================

        member_id = 1808
        keyword = "milk"
        start_date = "2014-01-01"
        end_date = "2015-12-31"

        records = repository.filter_records(
            member_id=member_id,
            item_name=keyword,
            start_date=start_date,
            end_date=end_date,
            exact_match=False
        )

        expected_records = []

        for record in all_records:

            if record[2] == member_id:

                if keyword in record[4]:

                    if start_date <= record[3] <= end_date:

                        expected_records.append(record)

        print("\n--- All Filter Conditions ---")

        print("Member ID:", member_id)
        print("Item keyword:", keyword)
        print("Start date:", start_date)
        print("End date:", end_date)

        print("Expected records:", len(expected_records))
        print("Actual records:", len(records))

        for record in records[:5]:
            print(record)

        if sorted(records) != sorted(expected_records):

            raise ValueError(
                "Combined filter test failed."
            )

        print("Combined filter test passed.")

        # ==========================================
        # Test 5: Start Date Only
        # 测试5：仅使用起始日期筛选
        # ==========================================

        start_date = "2015-07-01"

        records = repository.filter_records(
            start_date=start_date
        )

        expected_records = []

        for record in all_records:

            if record[3] >= start_date:

                expected_records.append(record)

        print("\n--- Start Date Only ---")

        print("Expected records:", len(expected_records))
        print("Actual records:", len(records))

        if sorted(records) != sorted(expected_records):

            raise ValueError(
                "Start date filter test failed."
            )

        print("Start date filter test passed.")

        # ==========================================
        # Test 6: End Date Only
        # 测试6：仅使用结束日期筛选
        # ==========================================

        end_date = "2015-07-31"

        records = repository.filter_records(
            end_date=end_date
        )

        expected_records = []

        for record in all_records:

            if record[3] <= end_date:

                expected_records.append(record)

        print("\n--- End Date Only ---")

        print("Expected records:", len(expected_records))
        print("Actual records:", len(records))

        if sorted(records) != sorted(expected_records):

            raise ValueError(
                "End date filter test failed."
            )

        print("End date filter test passed.")

        # ==========================================
        # Test 7: No Matching Records
        # 测试7：没有符合条件的记录
        # ==========================================

        missing_member_id = max(
            record[2] for record in all_records
        ) + 1

        records = repository.filter_records(
            member_id=missing_member_id,
            item_name="whole milk"
        )

        print("\n--- No Matching Records ---")

        print("Returned records:", len(records))

        if records:

            raise ValueError(
                "Empty filter result test failed."
            )

        print("Empty filter result test passed.")

        # ==========================================
        # Test 8: Invalid Member ID
        # 测试8：无效会员编号
        # ==========================================

        print("\n--- Invalid Member ID ---")

        try:

            repository.filter_records(
                member_id=-1
            )

        except ValueError as error:

            print("Validation message:", error)
            print("Invalid member filter test passed.")

        else:

            raise ValueError(
                "Invalid member filter test failed."
            )

        # ==========================================
        # Test 9: Invalid Date Range
        # 测试9：无效日期范围
        # ==========================================

        print("\n--- Invalid Date Range ---")

        try:

            repository.filter_records(
                start_date="2015-07-31",
                end_date="2015-07-01"
            )

        except ValueError as error:

            print("Validation message:", error)
            print("Invalid date range test passed.")

        else:

            raise ValueError(
                "Invalid date range test failed."
            )

        # ==========================================
        # Test 10: Invalid Item Name
        # 测试10：无效商品名称
        # ==========================================

        print("\n--- Invalid Item Name ---")

        try:

            repository.filter_records(
                item_name="   "
            )

        except ValueError as error:

            print("Validation message:", error)
            print("Invalid item filter test passed.")

        else:

            raise ValueError(
                "Invalid item filter test failed."
            )

        # ==========================================
        # Final Test Result
        # 最终测试结果
        # ==========================================

        print("\nAll multiple criteria filter tests passed.")

    except (
        OSError,
        ValueError,
        RuntimeError,
        OverflowError,
        sqlite3.Error
    ) as error:

        print(f"\nError: {error}")

        return 1

    finally:

        db_manager.close()

    return 0


# Execute the test program
# 执行测试程序
if __name__ == "__main__":
    raise SystemExit(main())
