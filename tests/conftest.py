"""Shared test fixtures for the data processing toolkit."""

import pandas as pd
import pytest


@pytest.fixture
def sample_df():
    """Create a basic sample DataFrame for testing."""
    return pd.DataFrame(
        {
            "id": [1, 2, 3, 4, 5],
            "name": ["Alice", "Bob", "Carol", "David", "Eva"],
            "age": [30, 25, 35, 28, 32],
            "city": ["New York", "London", "Paris", "Tokyo", "Berlin"],
            "score": [85.5, 92.0, 78.3, 95.1, 88.7],
        }
    )


@pytest.fixture
def dirty_df():
    """Create a DataFrame with data quality issues."""
    return pd.DataFrame(
        {
            "id": [1, 2, 3, 2, 4, 5],
            "name": ["  Alice  ", "Bob", "  Carol", "Bob", None, "Eva  "],
            "age": [30, 25, None, 25, 28, 32],
            "city": ["New York", "London", "Paris", "London", "Tokyo", "Berlin"],
            "score": [85.5, None, 78.3, None, 95.1, 88.7],
        }
    )


@pytest.fixture
def products_df():
    """Create a product catalog DataFrame."""
    return pd.DataFrame(
        {
            "product_id": ["P001", "P002", "P003"],
            "product_name": ["Monitor", "Keyboard", "Mouse"],
            "price": [299.99, 149.99, 49.99],
        }
    )


@pytest.fixture
def sales_df():
    """Create a sales DataFrame that can be merged with products."""
    return pd.DataFrame(
        {
            "order_id": [1001, 1002, 1003, 1004],
            "product_id": ["P001", "P002", "P001", "P003"],
            "quantity": [2, 1, 3, 5],
            "region": ["North", "South", "North", "East"],
        }
    )


@pytest.fixture
def tmp_csv(tmp_path, sample_df):
    """Write sample DataFrame to a temporary CSV file."""
    path = tmp_path / "test_data.csv"
    sample_df.to_csv(path, index=False)
    return path


@pytest.fixture
def tmp_sales_csv(tmp_path, sales_df):
    """Write sales DataFrame to a temporary CSV file."""
    path = tmp_path / "sales.csv"
    sales_df.to_csv(path, index=False)
    return path


@pytest.fixture
def tmp_products_csv(tmp_path, products_df):
    """Write products DataFrame to a temporary CSV file."""
    path = tmp_path / "products.csv"
    products_df.to_csv(path, index=False)
    return path
