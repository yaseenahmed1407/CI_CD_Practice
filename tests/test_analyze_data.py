import unittest
from unittest.mock import patch, MagicMock, mock_open
import pandas as pd
import sys
import os

# Add the parent directory to sys.path to import analyze_data
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import analyze_data

class TestAnalyzeData(unittest.TestCase):

    @patch('analyze_data.pd.read_csv')
    def test_load_customer_data(self, mock_read_csv):
        mock_read_csv.return_value = pd.DataFrame({'customer_id': ['C1'], 'customer_name': ['Test']})
        result = analyze_data.load_customer_data('dummy_path.csv')
        self.assertIsInstance(result, pd.DataFrame)
        mock_read_csv.assert_called_with('dummy_path.csv')

    @patch('builtins.open', new_callable=mock_open, read_data='<orders><order><id>1</id></order></orders>')
    @patch('analyze_data.xmltodict.parse')
    def test_load_orders_data(self, mock_parse, mock_file):
        mock_parse.return_value = {'orders': {'order': [{'id': '1'}]}}
        result = analyze_data.load_orders_data('dummy_path.xml')
        self.assertIsInstance(result, pd.DataFrame)
        mock_file.assert_called_with('dummy_path.xml', 'r')

    @patch('analyze_data.mysql.connector.connect')
    def test_get_connection(self, mock_connect):
        mock_conn = MagicMock()
        mock_connect.return_value = mock_conn
        
        conn = analyze_data.get_connection()
        self.assertEqual(conn, mock_conn)
        mock_connect.assert_called()

    @patch('analyze_data.get_connection')
    def test_create_tables(self, mock_get_conn):
        mock_conn = MagicMock()
        mock_cursor = MagicMock()
        mock_conn.cursor.return_value = mock_cursor
        mock_get_conn.return_value = mock_conn

        analyze_data.create_tables()

        # Check if cursor.execute was called for table creation
        self.assertTrue(mock_cursor.execute.called)
        self.assertTrue(mock_conn.commit.called)
        mock_cursor.close.assert_called()
        mock_conn.close.assert_called()

    @patch('analyze_data.get_connection')
    def test_load_data_to_db(self, mock_get_conn):
        mock_conn = MagicMock()
        mock_cursor = MagicMock()
        mock_conn.cursor.return_value = mock_cursor
        mock_get_conn.return_value = mock_conn

        # Sample data
        customers = pd.DataFrame({
            'customer_id': ['C1'],
            'customer_name': ['Test'],
            'mobile_number': ['123'],
            'region': ['North']
        })
        orders = pd.DataFrame({
            'order_id': ['O1'],
            'mobile_number': ['123'],
            'order_date_time': [pd.Timestamp('2023-01-01 10:00:00')],
            'sku_id': ['S1'],
            'sku_count': [1],
            'total_amount': [100.0]
        })

        analyze_data.load_data_to_db(customers, orders)

        self.assertTrue(mock_cursor.execute.called)
        self.assertTrue(mock_conn.commit.called)

    @patch('analyze_data.get_connection')
    def test_calculate_kpis(self, mock_get_conn):
        mock_conn = MagicMock()
        mock_cursor = MagicMock()
        mock_conn.cursor.return_value = mock_cursor
        mock_get_conn.return_value = mock_conn

        # Mock fetchall returns
        mock_cursor.fetchall.return_value = [('Test Data', 1)]

        analyze_data.calculate_kpis()

        self.assertTrue(mock_cursor.execute.called)
        mock_cursor.close.assert_called()
        mock_conn.close.assert_called()

if __name__ == '__main__':
    unittest.main()
