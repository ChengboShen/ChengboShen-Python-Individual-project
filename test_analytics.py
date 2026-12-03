
import sqlite3

from data_loader import DataLoader
from data_cleaner import DataCleaner
from database_manager import DatabaseManager
from basket_repository import BasketRepository
from basket_analytics import BasketAnalytics


# ==================================================
# Test Helper Function
# 测试辅助函数
# ==================================================

def check_result(condition, test_name):

    if not condition:

        raise RuntimeError(
            test_name + " failed."
        )

    print(test_name + " passed.")


# ==================================================
# Part 1: Small Dataset Tests
# 第一部分：小型数据集测试
# ==================================================

def test_small_dataset():

    print("\n========== Small Dataset Tests ==========")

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

        # ==============================================
        # Test 1: Empty Database
        # 测试1：空数据库
        # ==============================================

        print("\n--- Test 1: Empty Database ---")

        summary = analytics.get_dataset_summary()

        expected_summary = {
            "total_records": 0,
            "active_members": 0,
            "purchased_items": 0,
            "total_baskets": 0,
            "start_date": None,
            "end_date": None
        }

        check_result(
            summary == expected_summary
            and analytics.get_most_purchased_items() == []
            and analytics.get_least_purchased_items() == [],
            "Empty database test"
        )

        # ==============================================
        # Prepare Test Data
        # 准备测试数据
        # ==============================================

        test_data = [
            (1001, "2015-01-01", "whole milk"),
            (1001, "2015-01-01", "whole milk"),
            (1001, "2015-01-01", "bread"),
            (1002, "2015-01-02", "apple"),
            (1001, "2015-01-03", "bread")
        ]

        for record in test_data:

            repository.add_record(
                record[0],
                record[1],
                record[2]
            )

        # ==============================================
        # Test 2: Dataset Summary
        # 测试2：数据集基本统计
        # ==============================================

        print("\n--- Test 2: Dataset Summary ---")

        expected_summary = {
            "total_records": 5,
            "active_members": 2,
            "purchased_items": 3,
            "total_baskets": 3,
            "start_date": "2015-01-01",
            "end_date": "2015-01-03"
        }

        summary = analytics.get_dataset_summary()

        print("Summary:", summary)

        check_result(
            summary == expected_summary,
            "Dataset summary test"
        )

        # ==============================================
        # Test 3: Most Purchased Items
        # 测试3：最常购买的商品
        # ==============================================

        print("\n--- Test 3: Most Purchased Items ---")

        most_items = (
            analytics.get_most_purchased_items()
        )

        expected_most = [
            ("bread", 2),
            ("whole milk", 2),
            ("apple", 1)
        ]

        print("Most purchased items:", most_items)

        check_result(
            most_items == expected_most,
            "Most purchased items test"
        )

        # ==============================================
        # Test 4: Least Purchased Items
        # 测试4：最少购买的商品
        # ==============================================

        print("\n--- Test 4: Least Purchased Items ---")

        least_items = (
            analytics.get_least_purchased_items()
        )

        expected_least = [
            ("apple", 1),
            ("bread", 2),
            ("whole milk", 2)
        ]

        print("Least purchased items:", least_items)

        check_result(
            least_items == expected_least,
            "Least purchased items test"
        )

        # ==============================================
        # Test 5: Result Limit
        # 测试5：查询数量限制
        # ==============================================

        print("\n--- Test 5: Result Limit ---")

        check_result(
            analytics.get_most_purchased_items(2)
            == expected_most[:2]

            and analytics.get_least_purchased_items(2)
            == expected_least[:2]

            and analytics.get_most_purchased_items(100)
            == expected_most

            and analytics.get_least_purchased_items(100)
            == expected_least,

            "Result limit test"
        )

        # ==============================================
        # Test 6: Invalid Result Limits
        # 测试6：无效查询数量
        # ==============================================

        print("\n--- Test 6: Invalid Result Limits ---")

        invalid_limits = [
            -1,
            0,
            "10",
            2.5,
            True,
            None
        ]

        ranking_methods = [
            analytics.get_most_purchased_items,
            analytics.get_least_purchased_items
        ]

        for method in ranking_methods:

            for limit in invalid_limits:

                try:

                    method(limit)

                except ValueError as error:

                    print(
                        "Validation message:",
                        error
                    )

                else:

                    raise RuntimeError(
                        "Invalid limit test failed."
                    )

        check_result(
            analytics.get_dataset_summary()
            == expected_summary,
            "Invalid limit test"
        )

        # ==============================================
        # Test 7: Analytics After Adding Data
        # 测试7：新增记录后的数据分析
        # ==============================================

        print("\n--- Test 7: Analytics After Insert ---")

        new_id = repository.add_record(
            1003,
            "2015-01-04",
            "whole milk"
        )

        summary = analytics.get_dataset_summary()

        expected_insert_summary = {
            "total_records": 6,
            "active_members": 3,
            "purchased_items": 3,
            "total_baskets": 4,
            "start_date": "2015-01-01",
            "end_date": "2015-01-04"
        }

        check_result(
            summary == expected_insert_summary
            and analytics.get_most_purchased_items(1)
            == [("whole milk", 3)],
            "Analytics after insert test"
        )

        # ==============================================
        # Test 8: Analytics After Updating Data
        # 测试8：修改记录后的数据分析
        # ==============================================

        print("\n--- Test 8: Analytics After Update ---")

        repository.update_record(
            new_id,
            1003,
            "2015-01-04",
            "banana"
        )

        summary = analytics.get_dataset_summary()

        expected_update_summary = {
            "total_records": 6,
            "active_members": 3,
            "purchased_items": 4,
            "total_baskets": 4,
            "start_date": "2015-01-01",
            "end_date": "2015-01-04"
        }

        expected_update_ranking = [
            ("bread", 2),
            ("whole milk", 2),
            ("apple", 1),
            ("banana", 1)
        ]

        check_result(
            summary == expected_update_summary
            and analytics.get_most_purchased_items()
            == expected_update_ranking,
            "Analytics after update test"
        )

        # ==============================================
        # Test 9: Analytics After Deleting Data
        # 测试9：删除记录后的数据分析
        # ==============================================

        print("\n--- Test 9: Analytics After Delete ---")

        repository.delete_record(new_id)

        summary = analytics.get_dataset_summary()

        # The member and item still exist in the database
        # 会员和商品基础信息仍然保留在数据库中
        cursor = db_manager.connection.cursor()

        try:

            cursor.execute("""
                SELECT COUNT(*)
                FROM members
            """)

            total_members = cursor.fetchone()[0]

            cursor.execute("""
                SELECT COUNT(*)
                FROM items
            """)

            total_items = cursor.fetchone()[0]

        finally:

            cursor.close()

        print("Registered members:", total_members)
        print("Active members:", summary["active_members"])

        print("Registered items:", total_items)
        print("Purchased items:", summary["purchased_items"])

        check_result(
            summary == expected_summary
            and total_members == 3
            and total_items == 4
            and analytics.get_most_purchased_items()
            == expected_most
            and analytics.get_least_purchased_items()
            == expected_least,
            "Analytics after delete test"
        )

        print("\nAll small dataset tests passed.")

    finally:

        db_manager.close()


# ==================================================
# Part 2: Full Dataset Tests
# 第二部分：完整数据集测试
# ==================================================

def test_full_dataset():

    print("\n========== Full Dataset Tests ==========")

    db_manager = DatabaseManager(":memory:")

    try:

        # Load and clean the original dataset
        # 加载并清洗原始数据集
        loader = DataLoader(
            "Supermarket_dataset_PAI.csv"
        )

        raw_data = loader.load_data()

        cleaner = DataCleaner(raw_data)

        cleaned_data, basket_summary = (
            cleaner.clean_data()
        )

        # Initialise the test database
        # 初始化测试数据库
        db_manager.connect()
        db_manager.create_tables()
        db_manager.create_indexes()

        imported = db_manager.insert_data(
            cleaned_data
        )

        check_result(
            imported,
            "Test database initialisation"
        )

        analytics = BasketAnalytics(
            db_manager.connection
        )

        # ==============================================
        # Test 1: Full Dataset Summary
        # 测试1：完整数据集基本统计
        # ==============================================

        print("\n--- Test 1: Full Dataset Summary ---")

        summary = analytics.get_dataset_summary()

        # Calculate independent expected statistics
        # 独立计算预期统计结果
        expected_summary = {
            "total_records": len(cleaned_data),

            "active_members":
                cleaned_data["Member_number"].nunique(),

            "purchased_items":
                cleaned_data["itemDescription"].nunique(),

            "total_baskets":
                cleaned_data["Basket_ID"].nunique(),

            "start_date":
                cleaned_data["Date"].min().date().isoformat(),

            "end_date":
                cleaned_data["Date"].max().date().isoformat()
        }

        for key in summary:

            print(key + ":", summary[key])

        check_result(
            summary == expected_summary,
            "Full dataset summary test"
        )

        # ==============================================
        # Calculate Expected Product Frequencies
        # 计算预期商品购买频率
        # ==============================================

        item_counts = {}

        for item_name in cleaned_data["itemDescription"]:

            if item_name in item_counts:

                item_counts[item_name] += 1

            else:

                item_counts[item_name] = 1

        # Convert the dictionary into a list of tuples
        # 将字典转换为元组列表
        item_frequencies = list(
            item_counts.items()
        )

        # Sort independently for testing
        # 独立排序，用于验证SQL统计结果
        expected_most = sorted(
            item_frequencies,
            key=lambda item: (-item[1], item[0])
        )

        expected_least = sorted(
            item_frequencies,
            key=lambda item: (item[1], item[0])
        )

        # ==============================================
        # Test 2: Top 10 Purchased Items
        # 测试2：购买次数最多的10种商品
        # ==============================================

        print("\n--- Test 2: Top 10 Purchased Items ---")

        most_items = (
            analytics.get_most_purchased_items(10)
        )

        for item_name, count in most_items:

            print(item_name, ":", count)

        check_result(
            most_items == expected_most[:10],
            "Top 10 purchased items test"
        )

        # ==============================================
        # Test 3: Bottom 10 Purchased Items
        # 测试3：购买次数最少的10种商品
        # ==============================================

        print("\n--- Test 3: Bottom 10 Purchased Items ---")

        least_items = (
            analytics.get_least_purchased_items(10)
        )

        for item_name, count in least_items:

            print(item_name, ":", count)

        check_result(
            least_items == expected_least[:10],
            "Bottom 10 purchased items test"
        )

        # ==============================================
        # Test 4: Complete Product Frequencies
        # 测试4：完整商品购买频率
        # ==============================================

        print("\n--- Test 4: Complete Product Frequencies ---")

        number_of_items = summary["purchased_items"]

        all_most_items = (
            analytics.get_most_purchased_items(
                number_of_items
            )
        )

        all_least_items = (
            analytics.get_least_purchased_items(
                number_of_items
            )
        )

        total_count = 0

        for item_name, count in all_most_items:

            total_count += count

        print("Total product types:", number_of_items)
        print("Total purchase frequency:", total_count)

        check_result(
            all_most_items == expected_most
            and all_least_items == expected_least
            and total_count == summary["total_records"],
            "Complete product frequencies test"
        )

        print("\nAll full dataset tests passed.")

    finally:

        db_manager.close()


# ==================================================
# Main Test Program
# 主测试程序
# ==================================================

def main():

    print("==========================================")
    print("Basket Analytics Testing")
    print("==========================================")

    try:

        test_small_dataset()

        test_full_dataset()

        print("\n==========================================")
        print("All analytics tests completed successfully.")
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

    return 0


# Execute the test program
# 执行测试程序
if __name__ == "__main__":
    raise SystemExit(main())
