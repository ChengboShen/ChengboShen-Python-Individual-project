
import pandas as pd


# ==================================================
# DataLoader Class
# 数据加载类
# ==================================================

class DataLoader:

    # Required columns in the original dataset
    # 原始数据集中的必需字段
    REQUIRED_COLUMNS = [
        "Member_number",
        "Date",
        "itemDescription"
    ]

    def __init__(self, file_path):

        # Initialise the dataset file path
        # 初始化数据集文件路径
        self.file_path = file_path

    def load_data(self):

        # Load the CSV dataset
        # 加载CSV数据集
        try:
            df = pd.read_csv(self.file_path)

        except FileNotFoundError:
            raise FileNotFoundError(
                f"Dataset not found: {self.file_path}"
            )

        except pd.errors.EmptyDataError:
            raise ValueError("The CSV file is empty.")

        except pd.errors.ParserError:
            raise ValueError("Invalid CSV file format.")

        except UnicodeDecodeError:
            raise ValueError("Unable to decode the CSV file.")

        # Validate the required columns
        # 验证必需字段
        self.validate_columns(df)

        # Check whether the dataset is empty
        # 检查数据集是否为空
        if df.empty:
            raise ValueError("The dataset contains no records.")

        print("\nDataset loaded successfully.")

        return df

    def validate_columns(self, df):

        # Identify missing required columns
        # 识别缺失的必需字段
        missing_columns = [
            column for column in self.REQUIRED_COLUMNS
            if column not in df.columns
        ]

        if missing_columns:
            raise ValueError(
                f"Missing columns: {missing_columns}"
            )

        print("All required columns are present.")

    def inspect_data(self, df):

        # Display the first five records
        # 显示前五条记录
        print("\nFirst five records:")
        print(df.head())

        # Display the dataset dimensions
        # 显示数据集的行数和列数
        print("\nOriginal dataset shape:")
        print(df.shape)

        # Display the dataset information
        # 显示数据集基本信息
        print("\nDataset information:")
        df.info()
