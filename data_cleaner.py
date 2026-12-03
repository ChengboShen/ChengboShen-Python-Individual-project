
import pandas as pd


# ==================================================
# DataCleaner Class
# 数据清洗类
# ==================================================

class DataCleaner:

    # Required columns in the dataset
    # 数据集中的必需字段
    REQUIRED_COLUMNS = [
        "Member_number",
        "Date",
        "itemDescription"
    ]

    def __init__(self, df):

        # Preserve the original dataset
        # 保留原始数据集
        self.original_data = df.copy()

        # Create a working copy for data processing
        # 创建用于数据处理的副本
        self.df = df.copy()

        # Record the original number of records
        # 记录原始数据的总行数
        self.original_rows = len(df)

        # Initialise data quality statistics
        # 初始化数据质量统计变量
        self.duplicate_count = 0
        self.cleaned_duplicate_count = 0
        self.invalid_member_count = 0
        self.invalid_item_count = 0
        self.invalid_date_count = 0
        self.changed_names = 0
        self.removed_rows = 0

        # Initialise processed data containers
        # 初始化处理后数据的存储变量
        self.rejected_records = pd.DataFrame()
        self.baskets = None
        self.basket_summary = pd.DataFrame()

    # ==============================================
    # 1. Initial Data Validation
    # 1. 初始数据验证
    # ==============================================

    def check_data_quality(self):

        print("\n========== Initial Data Validation ==========")

        # Check missing values in the required columns
        # 检查必需字段中的缺失值
        print("\nMissing values:")
        print(
            self.df[self.REQUIRED_COLUMNS].isnull().sum()
        )

        # Identify duplicate member-date-item records
        # 识别会员、日期和商品完全相同的重复记录
        self.duplicate_count = int(
            self.df.duplicated(
                subset=self.REQUIRED_COLUMNS
            ).sum()
        )

        print(
            "\nOriginal duplicate records:",
            self.duplicate_count
        )

        # Retain duplicates because they may represent
        # repeated purchases rather than data entry errors.
        # 保留重复记录，因为它们可能代表重复购买，
        # 而不是数据录入错误。

        # The dataset does not contain transaction times
        # or individual purchase identifiers.
        # 数据集没有交易时间或独立购买标识符。

        print("Duplicate handling policy: Retain duplicates.")

    # ==============================================
    # 2. Member Number Validation
    # 2. 会员编号验证
    # ==============================================

    def clean_member_numbers(self):

        # Convert member numbers to numeric values
        # 将会员编号转换为数值类型
        self.df["Member_number"] = pd.to_numeric(
            self.df["Member_number"],
            errors="coerce"
        )

        # Assume valid member numbers are finite
        # positive integers
        # 假设有效会员编号为有限的正整数
        invalid_members = (
            self.df["Member_number"].isna()
            | self.df["Member_number"].isin(
                [float("inf"), float("-inf")]
            )
            | (self.df["Member_number"] <= 0)
            | (self.df["Member_number"] % 1 != 0)
        )

        # Count invalid member numbers
        # 统计无效会员编号数量
        self.invalid_member_count = int(
            invalid_members.sum()
        )

        print(
            "\nInvalid member numbers:",
            self.invalid_member_count
        )

        return invalid_members

    # ==============================================
    # 3. Product Name Standardisation
    # 3. 商品名称标准化
    # ==============================================

    def clean_product_names(self):

        # Preserve the original product names
        # 保留原始商品名称
        original_names = (
            self.df["itemDescription"]
            .astype("string")
            .copy()
        )

        # Convert product names to lowercase,
        # remove leading and trailing spaces,
        # and replace repeated whitespace
        # 将商品名称转换为小写，
        # 删除首尾空格并合并连续空白字符
        self.df["itemDescription"] = (
            self.df["itemDescription"]
            .astype("string")
            .str.strip()
            .str.lower()
            .str.replace(r"\s+", " ", regex=True)
        )

        # Count modified product names
        # 统计被标准化的商品名称数量
        self.changed_names = int(
            original_names.ne(
                self.df["itemDescription"]
            ).fillna(False).sum()
        )

        print(
            "Standardised product names:",
            self.changed_names
        )

        # Identify missing or empty product names
        # 识别缺失或空白的商品名称
        invalid_items = (
            self.df["itemDescription"].isna()
            | self.df["itemDescription"].eq("")
        )

        # Count invalid product names
        # 统计无效商品名称数量
        self.invalid_item_count = int(
            invalid_items.sum()
        )

        print(
            "Invalid product names:",
            self.invalid_item_count
        )

        return invalid_items

    # ==============================================
    # 4. Date Conversion and Validation
    # 4. 日期转换与验证
    # ==============================================

    def clean_dates(self):

        # Convert dates from DD-MM-YYYY to datetime
        # 将DD-MM-YYYY格式转换为日期时间类型
        self.df["Date"] = pd.to_datetime(
            self.df["Date"].astype("string").str.strip(),
            format="%d-%m-%Y",
            errors="coerce"
        )

        # Identify invalid or missing dates
        # 识别无效日期或缺失日期
        invalid_dates = self.df["Date"].isna()

        # Count invalid dates
        # 统计无效日期数量
        self.invalid_date_count = int(
            invalid_dates.sum()
        )

        print(
            "Invalid or missing dates:",
            self.invalid_date_count
        )

        return invalid_dates

    # ==============================================
    # 5. Remove Invalid Records
    # 5. 删除无效记录
    # ==============================================

    def remove_invalid_records(
        self,
        invalid_members,
        invalid_items,
        invalid_dates
    ):

        # Combine all invalid record conditions
        # 合并所有无效记录判断条件
        invalid_rows = (
            invalid_members
            | invalid_items
            | invalid_dates
        )

        # Create a rejection reason for each record
        # 为每条记录创建删除原因
        rejection_reasons = pd.Series(
            "",
            index=self.df.index,
            dtype="string"
        )

        rejection_reasons.loc[invalid_members] += (
            "Invalid member number; "
        )

        rejection_reasons.loc[invalid_items] += (
            "Invalid product name; "
        )

        rejection_reasons.loc[invalid_dates] += (
            "Invalid or missing date; "
        )

        # Preserve rejected records using original values
        # 使用原始数据值保存被删除的记录
        self.rejected_records = (
            self.original_data.loc[invalid_rows].copy()
        )

        # Store rejection reasons
        # 保存记录被删除的原因
        self.rejected_records["Rejection_Reason"] = (
            rejection_reasons.loc[invalid_rows]
            .str.rstrip("; ")
        )

        # Count removed records
        # 统计被删除的记录数量
        self.removed_rows = int(invalid_rows.sum())

        # Retain only valid records
        # 仅保留有效的数据记录
        self.df = self.df.loc[~invalid_rows].copy()

        # Stop processing if no valid records remain
        # 如果没有剩余的有效记录，则停止处理
        if self.df.empty:
            raise ValueError(
                "No valid records remain after cleaning."
            )

        # Convert member numbers to integer type
        # 将会员编号转换为整数类型
        self.df["Member_number"] = (
            self.df["Member_number"].astype("int64")
        )

        # Reset the DataFrame index
        # 重新设置DataFrame索引
        self.df.reset_index(
            drop=True,
            inplace=True
        )

        print(
            "\nRemoved invalid records:",
            self.removed_rows
        )

    # ==============================================
    # 6. Date Feature Extraction
    # 6. 日期特征提取
    # ==============================================

    def extract_date_features(self):

        # Extract the year
        # 提取年份
        self.df["Year"] = self.df["Date"].dt.year

        # Extract the month
        # 提取月份
        self.df["Month"] = self.df["Date"].dt.month

        # Extract the day of the month
        # 提取每月的具体日期
        self.df["Day"] = self.df["Date"].dt.day

        # Extract the day of the week
        # 提取星期信息
        self.df["Weekday"] = (
            self.df["Date"].dt.day_name()
        )

        # Retain datetime values for future analysis
        # 保留datetime类型以支持后续日期分析

        print("\nDate features extracted successfully.")

    # ==============================================
    # 7. Basket ID Creation
    # 7. 创建购物篮标识符
    # ==============================================

    def create_basket_ids(self):

        # Create basket IDs using member numbers
        # and transaction dates
        # 使用会员编号和交易日期创建购物篮标识符
        self.df["Basket_ID"] = (
            self.df["Member_number"].astype(str)
            + "_"
            + self.df["Date"].dt.strftime("%Y-%m-%d")
        )

        # Items purchased by the same member on the
        # same date belong to the same basket
        # 同一会员在同一天购买的商品属于同一个购物篮

        print("Basket IDs created successfully.")

    # ==============================================
    # 8. Basket Construction and Summary
    # 8. 购物篮构建与汇总
    # ==============================================

    def create_baskets(self):

        # Group purchased items by basket ID
        # 根据购物篮编号对购买的商品进行分组
        self.baskets = (
            self.df.groupby("Basket_ID")[
                "itemDescription"
            ].apply(list)
        )

        print("\nFirst five baskets:")
        print(self.baskets.head())

        # Create a basket-level summary table
        # 创建购物篮级别的汇总数据表
        self.basket_summary = (
            self.df.groupby("Basket_ID")
            .agg(
                Member_number=("Member_number", "first"),
                Date=("Date", "first"),
                Basket_Size=("itemDescription", "size"),
                Unique_Items=("itemDescription", "nunique")
            )
            .reset_index()
        )

        # Basket_Size counts purchase records
        # Basket_Size统计购买记录数量

        # Unique_Items counts distinct products
        # Unique_Items统计不同商品的种类数量

        print("\nFirst five basket summaries:")
        print(self.basket_summary.head())

        # Display descriptive basket size statistics
        # 显示购物篮大小的描述性统计结果
        print("\nBasket size statistics:")
        print(
            self.basket_summary["Basket_Size"].describe()
        )

    # ==============================================
    # 9. Final Data Quality Verification
    # 9. 最终数据质量验证
    # ==============================================

    def verify_data_quality(self):

        print("\n========== Data Quality Verification ==========")

        # Check for missing values in required columns
        # 检查必需字段是否仍然包含缺失值
        if self.df[self.REQUIRED_COLUMNS].isna().any().any():
            raise ValueError(
                "Missing values remain in required columns."
            )

        # Check that member numbers are positive
        # 检查会员编号是否为正数
        if not (self.df["Member_number"] > 0).all():
            raise ValueError(
                "Invalid member numbers remain."
            )

        # Check member number data type
        # 检查会员编号是否为整数类型
        if not pd.api.types.is_integer_dtype(
            self.df["Member_number"]
        ):
            raise ValueError(
                "Member numbers must be integers."
            )

        # Check that product names are not empty
        # 检查商品名称是否为空
        if self.df["itemDescription"].str.strip().eq("").any():
            raise ValueError(
                "Empty product names remain."
            )

        # Check date data type
        # 检查日期的数据类型是否正确
        if not pd.api.types.is_datetime64_any_dtype(
            self.df["Date"]
        ):
            raise ValueError(
                "Incorrect date data type."
            )

        # Check the consistency of record counts
        # 检查原始、删除和清洗后的记录数量是否一致
        if self.original_rows != len(self.df) + self.removed_rows:
            raise ValueError(
                "Record count verification failed."
            )

        # Check that each valid record belongs to a basket
        # 检查每条有效记录是否都属于一个购物篮
        if (
            self.basket_summary["Basket_Size"].sum()
            != len(self.df)
        ):
            raise ValueError(
                "Basket completeness verification failed."
            )

        # Check basket ID uniqueness
        # 检查汇总表中的购物篮编号是否唯一
        if not self.basket_summary["Basket_ID"].is_unique:
            raise ValueError(
                "Duplicate basket IDs found in summary."
            )

        # Check that every basket contains records
        # 检查每个购物篮是否至少包含一条购买记录
        if not (
            self.basket_summary["Basket_Size"] > 0
        ).all():
            raise ValueError(
                "Empty baskets detected."
            )

        # Check the relationship between unique items
        # and total basket size
        # 检查不同商品数量与购物篮大小之间的关系
        if not (
            self.basket_summary["Unique_Items"]
            <= self.basket_summary["Basket_Size"]
        ).all():
            raise ValueError(
                "Invalid unique item counts."
            )

        # Count duplicate records after cleaning
        # 统计清洗后仍然存在的重复记录
        self.cleaned_duplicate_count = int(
            self.df.duplicated(
                subset=self.REQUIRED_COLUMNS
            ).sum()
        )

        print("\nFinal missing values:")
        print(self.df.isnull().sum())

        print(
            "\nDuplicate records after cleaning:",
            self.cleaned_duplicate_count
        )

        # Duplicate records are intentionally retained
        # 重复记录是有意保留的

        print("\nAll data quality checks passed.")

    # ==============================================
    # 10. Cleaning Summary
    # 10. 数据清洗结果总结
    # ==============================================

    def display_cleaning_summary(self):

        print("\n========== Cleaning Summary ==========")

        # Display record count statistics
        # 显示数据记录数量统计
        print("Original records:", self.original_rows)
        print("Cleaned records:", len(self.df))
        print("Removed records:", self.removed_rows)

        # Calculate the percentage of removed records
        # 计算被删除记录的百分比
        removal_rate = (
            self.removed_rows
            / self.original_rows
            * 100
        )

        print(
            f"Removed record percentage: {removal_rate:.2f}%"
        )

        # Display data quality statistics
        # 显示数据质量统计
        print(
            "\nOriginal duplicate records:",
            self.duplicate_count
        )

        print(
            "Cleaned duplicate records:",
            self.cleaned_duplicate_count
        )

        print(
            "Invalid member numbers:",
            self.invalid_member_count
        )

        print(
            "Invalid product names:",
            self.invalid_item_count
        )

        print(
            "Invalid dates:",
            self.invalid_date_count
        )

        print(
            "Standardised product names:",
            self.changed_names
        )

        # Calculate the number of unique members
        # 统计不同会员的数量
        print(
            "\nUnique members:",
            self.df["Member_number"].nunique()
        )

        # Calculate the number of unique products
        # 统计不同商品的数量
        print(
            "Unique products:",
            self.df["itemDescription"].nunique()
        )

        # Calculate the number of baskets
        # 统计购物篮数量
        print(
            "Unique baskets:",
            self.df["Basket_ID"].nunique()
        )

        # Obtain basket sizes from the summary table
        # 从购物篮汇总表中获取购物篮大小
        basket_sizes = self.basket_summary["Basket_Size"]

        # Calculate descriptive basket size statistics
        # 计算购物篮大小的描述性统计信息
        print(
            "\nAverage basket size:",
            round(basket_sizes.mean(), 2)
        )

        print(
            "Median basket size:",
            basket_sizes.median()
        )

        print(
            "Maximum basket size:",
            basket_sizes.max()
        )

        print(
            "Minimum basket size:",
            basket_sizes.min()
        )

        # Display the first five cleaned records
        # 显示清洗后的前五条记录
        print("\nFirst five cleaned records:")
        print(self.df.head())

    # ==============================================
    # 11. Export Processed Data
    # 11. 导出处理后的数据
    # ==============================================

    def export_data(self):

        # Export cleaned transaction records
        # 导出清洗后的商品交易记录
        self.df.to_csv(
            "Cleaned_supermarket_dataset.csv",
            index=False,
            date_format="%Y-%m-%d",
            encoding="utf-8"
        )

        # Export the basket summary table
        # 导出购物篮汇总数据表
        self.basket_summary.to_csv(
            "Basket_summary.csv",
            index=False,
            date_format="%Y-%m-%d",
            encoding="utf-8"
        )

        # Export rejected records and rejection reasons
        # 导出被删除的原始记录及删除原因
        self.rejected_records.to_csv(
            "Rejected_records.csv",
            index=False,
            encoding="utf-8"
        )

        print("\n========== Data Export ==========")

        print("Cleaned_supermarket_dataset.csv saved successfully.")
        print("Basket_summary.csv saved successfully.")
        print("Rejected_records.csv saved successfully.")

    # ==============================================
    # 12. Complete Data Preprocessing Pipeline
    # 12. 完整的数据预处理流程
    # ==============================================

    def clean_data(self):

        # Reset the working data to support repeated execution
        # 重置工作数据，以支持重复执行清洗流程
        self.df = self.original_data.copy()

        # Step 1: Check the original data quality
        # 步骤1：检查原始数据质量
        self.check_data_quality()

        # Step 2: Validate member numbers
        # 步骤2：验证会员编号
        invalid_members = self.clean_member_numbers()

        # Step 3: Standardise product names
        # 步骤3：标准化商品名称
        invalid_items = self.clean_product_names()

        # Step 4: Convert and validate dates
        # 步骤4：转换并验证日期
        invalid_dates = self.clean_dates()

        # Step 5: Remove invalid records
        # 步骤5：删除无效记录
        self.remove_invalid_records(
            invalid_members,
            invalid_items,
            invalid_dates
        )

        # Step 6: Extract date features
        # 步骤6：提取日期特征
        self.extract_date_features()

        # Step 7: Create basket identifiers
        # 步骤7：创建购物篮标识符
        self.create_basket_ids()

        # Step 8: Group items into baskets
        # 步骤8：将商品分组至购物篮
        self.create_baskets()

        # Step 9: Verify the processed data quality
        # 步骤9：验证处理后的数据质量
        self.verify_data_quality()

        # Return cleaned data and basket summary
        # 返回清洗后的数据及购物篮汇总表
        return self.df, self.basket_summary
