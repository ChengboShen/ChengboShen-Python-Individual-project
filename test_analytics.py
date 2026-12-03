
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

        # Execute full dataset activity tests
        # 执行完整数据集活跃度测试
        test_full_activity(
            analytics,
            cleaned_data
        )

        print("\nAll full dataset tests passed.")


    finally:

        db_manager.close()


# ==================================================
# Part 3: Small Activity Dataset Tests
# 第三部分：小型活跃度数据集测试
# ==================================================

def test_small_activity():

    print("\n========== Small Activity Tests ==========")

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

        print("\n--- Test 1: Empty Activity Data ---")

        check_result(
            analytics.get_most_active_members() == []
            and analytics.get_daily_activity() == []
            and analytics.get_monthly_activity() == [],
            "Empty activity data test"
        )

        # Prepare test data across different years and months
        # 准备跨年份和月份的测试数据
        test_data = [
            (1001, "2014-12-31", "whole milk"),
            (1001, "2014-12-31", "whole milk"),
            (1001, "2014-12-31", "bread"),
            (1001, "2015-01-01", "bread"),
            (1002, "2015-01-01", "apple"),
            (1002, "2015-01-03", "apple")
        ]

        for member_id, date, item_name in test_data:

            repository.add_record(
                member_id,
                date,
                item_name
            )

        new_id = repository.add_record(
            1003,
            "2015-01-01",
            "soda"
        )

        # ==============================================
        # Test 2: Most Active Members
        # 测试2：最活跃会员
        # ==============================================

        print("\n--- Test 2: Most Active Members ---")

        expected_members = [
            (1001, 2, 4),
            (1002, 2, 2),
            (1003, 1, 1)
        ]

        active_members = (
            analytics.get_most_active_members()
        )

        print("Active members:", active_members)

        check_result(
            active_members == expected_members

            and analytics.get_most_active_members(2)
            == expected_members[:2]

            and analytics.get_most_active_members(100)
            == expected_members,

            "Most active members test"
        )

        # ==============================================
        # Test 3: Daily Activity
        # 测试3：每日购买趋势
        # ==============================================

        print("\n--- Test 3: Daily Activity ---")

        expected_daily = [
            ("2014-12-31", 1, 3),
            ("2015-01-01", 3, 3),
            ("2015-01-03", 1, 1)
        ]

        daily_activity = analytics.get_daily_activity()

        print("Daily activity:", daily_activity)

        check_result(
            daily_activity == expected_daily,
            "Daily activity test"
        )

        # ==============================================
        # Test 4: Monthly Activity
        # 测试4：每月购买趋势
        # ==============================================

        print("\n--- Test 4: Monthly Activity ---")

        expected_monthly = [
            ("2014-12", 1, 3),
            ("2015-01", 4, 4)
        ]

        monthly_activity = (
            analytics.get_monthly_activity()
        )

        print("Monthly activity:", monthly_activity)

        check_result(
            monthly_activity == expected_monthly,
            "Monthly activity test"
        )

        # ==============================================
        # Test 5: Invalid Result Limits
        # 测试5：无效结果数量
        # ==============================================

        print("\n--- Test 5: Invalid Activity Limits ---")

        invalid_limits = [
            -1,
            0,
            "10",
            2.5,
            True,
            None
        ]

        for limit in invalid_limits:

            try:

                analytics.get_most_active_members(limit)

            except ValueError as error:

                print("Validation message:", error)

            else:

                raise RuntimeError(
                    "Invalid activity limit test failed."
                )

        check_result(
            analytics.get_most_active_members()
            == expected_members,
            "Invalid activity limit test"
        )

        # ==============================================
        # Test 6: Activity After CRUD Operations
        # 测试6：CRUD操作后的活跃度分析
        # ==============================================

        print("\n--- Test 6: Activity After CRUD ---")

        # Move the record to another month
        # 将购买记录移动到另一个月份
        repository.update_record(
            new_id,
            1003,
            "2015-02-01",
            "soda"
        )

        expected_updated_daily = [
            ("2014-12-31", 1, 3),
            ("2015-01-01", 2, 2),
            ("2015-01-03", 1, 1),
            ("2015-02-01", 1, 1)
        ]

        expected_updated_monthly = [
            ("2014-12", 1, 3),
            ("2015-01", 3, 3),
            ("2015-02", 1, 1)
        ]

        check_result(
            analytics.get_daily_activity()
            == expected_updated_daily

            and analytics.get_monthly_activity()
            == expected_updated_monthly

            and analytics.get_most_active_members()
            == expected_members,

            "Activity after update test"
        )

        # Delete the purchase record
        # 删除购买记录
        repository.delete_record(new_id)

        expected_deleted_daily = [
            ("2014-12-31", 1, 3),
            ("2015-01-01", 2, 2),
            ("2015-01-03", 1, 1)
        ]

        expected_deleted_monthly = [
            ("2014-12", 1, 3),
            ("2015-01", 3, 3)
        ]

        expected_deleted_members = [
            (1001, 2, 4),
            (1002, 2, 2)
        ]

        check_result(
            analytics.get_daily_activity()
            == expected_deleted_daily

            and analytics.get_monthly_activity()
            == expected_deleted_monthly

            and analytics.get_most_active_members()
            == expected_deleted_members,

            "Activity after delete test"
        )

        print("\nAll small activity tests passed.")

    finally:

        db_manager.close()


# ==================================================
# Part 4: Full Dataset Activity Tests
# 第四部分：完整数据集活跃度测试
# ==================================================

def test_full_activity(analytics, cleaned_data):

    print("\n========== Full Dataset Activity Tests ==========")

    # Store independent activity statistics
    # 保存独立计算的活跃度统计结果
    member_activity = {}
    daily_activity = {}
    monthly_activity = {}

    # Calculate expected results using Python
    # 使用Python独立计算预期结果
    for member_id, date, basket_id in zip(
        cleaned_data["Member_number"],
        cleaned_data["Date"],
        cleaned_data["Basket_ID"]
    ):

        day = date.strftime("%Y-%m-%d")
        month = date.strftime("%Y-%m")

        # Initialise member statistics
        # 初始化会员统计
        if member_id not in member_activity:

            member_activity[member_id] = [
                set(),
                0
            ]

        # Add basket ID and purchase count
        # 添加购物篮编号并累计购买记录数量
        member_activity[member_id][0].add(basket_id)
        member_activity[member_id][1] += 1

        # Initialise daily statistics
        # 初始化每日统计
        if day not in daily_activity:

            daily_activity[day] = [
                set(),
                0
            ]

        daily_activity[day][0].add(basket_id)
        daily_activity[day][1] += 1

        # Initialise monthly statistics
        # 初始化每月统计
        if month not in monthly_activity:

            monthly_activity[month] = [
                set(),
                0
            ]

        monthly_activity[month][0].add(basket_id)
        monthly_activity[month][1] += 1

    # ==============================================
    # Test 1: Most Active Members
    # 测试1：完整数据集会员活跃度
    # ==============================================

    print("\n--- Test 1: Full Member Activity ---")

    expected_members = []

    for member_id in member_activity:

        basket_count = len(
            member_activity[member_id][0]
        )

        purchase_count = member_activity[member_id][1]

        expected_members.append((
            member_id,
            basket_count,
            purchase_count
        ))

    # Sort independently for verification
    # 独立排序用于验证
    expected_members = sorted(
        expected_members,
        key=lambda record: (
            -record[1],
            -record[2],
            record[0]
        )
    )

    actual_members = analytics.get_most_active_members(
        len(expected_members)
    )

    print("Top 10 active members:")

    for member_id, baskets, purchases in actual_members[:10]:

        print(
            "Member:", member_id,
            "| Baskets:", baskets,
            "| Purchases:", purchases
        )

    total_member_baskets = sum(
        record[1] for record in actual_members
    )

    total_member_purchases = sum(
        record[2] for record in actual_members
    )

    check_result(
        actual_members == expected_members

        and analytics.get_most_active_members()
        == expected_members[:10]

        and total_member_baskets
        == cleaned_data["Basket_ID"].nunique()

        and total_member_purchases
        == len(cleaned_data),

        "Full member activity test"
    )

    # ==============================================
    # Test 2: Daily Activity
    # 测试2：完整数据集每日购买趋势
    # ==============================================

    print("\n--- Test 2: Full Daily Activity ---")

    expected_daily = []

    for day in daily_activity:

        basket_count = len(
            daily_activity[day][0]
        )

        purchase_count = daily_activity[day][1]

        expected_daily.append((
            day,
            basket_count,
            purchase_count
        ))

    expected_daily = sorted(
        expected_daily,
        key=lambda record: record[0]
    )

    actual_daily = analytics.get_daily_activity()

    print("Number of active days:", len(actual_daily))
    print("First five daily results:")

    for day, baskets, purchases in actual_daily[:5]:

        print(
            day,
            "| Baskets:", baskets,
            "| Purchases:", purchases
        )

    total_daily_baskets = sum(
        record[1] for record in actual_daily
    )

    total_daily_purchases = sum(
        record[2] for record in actual_daily
    )

    print("Total daily baskets:", total_daily_baskets)
    print("Total daily purchases:", total_daily_purchases)

    check_result(
        actual_daily == expected_daily

        and total_daily_baskets
        == cleaned_data["Basket_ID"].nunique()

        and total_daily_purchases
        == len(cleaned_data),

        "Full daily activity test"
    )

    # ==============================================
    # Test 3: Monthly Activity
    # 测试3：完整数据集每月购买趋势
    # ==============================================

    print("\n--- Test 3: Full Monthly Activity ---")

    expected_monthly = []

    for month in monthly_activity:

        basket_count = len(
            monthly_activity[month][0]
        )

        purchase_count = monthly_activity[month][1]

        expected_monthly.append((
            month,
            basket_count,
            purchase_count
        ))

    expected_monthly = sorted(
        expected_monthly,
        key=lambda record: record[0]
    )

    actual_monthly = analytics.get_monthly_activity()

    print("Number of active months:", len(actual_monthly))

    for month, baskets, purchases in actual_monthly:

        print(
            month,
            "| Baskets:", baskets,
            "| Purchases:", purchases
        )

    total_monthly_baskets = sum(
        record[1] for record in actual_monthly
    )

    total_monthly_purchases = sum(
        record[2] for record in actual_monthly
    )

    print("Total monthly baskets:", total_monthly_baskets)
    print("Total monthly purchases:", total_monthly_purchases)

    check_result(
        actual_monthly == expected_monthly

        and total_monthly_baskets
        == cleaned_data["Basket_ID"].nunique()

        and total_monthly_purchases
        == len(cleaned_data),

        "Full monthly activity test"
    )

    print("\nAll full dataset activity tests passed.")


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
        test_small_activity()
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
