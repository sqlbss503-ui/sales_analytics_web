import pyodbc
import pandas as pd
from config import Config
import logging

logger = logging.getLogger(__name__)

class AnalyticsQueries:
    def __init__(self):
        self.conn_str = Config.CONNECTION_STRING
    
    def get_connection(self):
        return pyodbc.connect(self.conn_str)
    
    def get_dashboard_kpis(self):
        """Get key performance indicators for dashboard"""
        query = """
        SELECT 
            (SELECT SUM(total_ttc) FROM fact_daily_sales WHERE date_key = CONVERT(INT, FORMAT(GETDATE(), 'yyyyMMdd'))) as today_revenue,
            (SELECT COUNT(DISTINCT invoice_count) FROM fact_daily_sales WHERE date_key = CONVERT(INT, FORMAT(GETDATE(), 'yyyyMMdd'))) as today_transactions,
            (SELECT SUM(quantity_sold) FROM fact_daily_sales WHERE date_key = CONVERT(INT, FORMAT(GETDATE(), 'yyyyMMdd'))) as today_items_sold,
            (SELECT AVG(total_ttc) FROM fact_daily_sales WHERE date_key = CONVERT(INT, FORMAT(GETDATE(), 'yyyyMMdd'))) as avg_transaction,
            (SELECT SUM(total_ttc) FROM fact_daily_sales WHERE date_key >= CONVERT(INT, FORMAT(DATEADD(day, -30, GETDATE()), 'yyyyMMdd'))) as monthly_revenue,
            (SELECT SUM(total_ttc) FROM fact_daily_sales) as total_revenue
        """
        
        conn = self.get_connection()
        try:
            df = pd.read_sql(query, conn)
            return df.iloc[0].to_dict() if not df.empty else {}
        finally:
            conn.close()
    
    def get_sales_trends(self, period='month'):
        """Get sales trends for charts"""
        if period == 'day':
            query = """
            SELECT TOP 30
                d.full_date,
                f.total_ttc as revenue,
                f.invoice_count as transactions
            FROM fact_daily_sales f
            JOIN dim_date d ON f.date_key = d.date_key
            ORDER BY d.full_date DESC
            """
        else:
            query = """
            SELECT 
                d.year,
                d.month_number,
                d.month_name,
                SUM(f.total_ttc) as revenue,
                SUM(f.invoice_count) as transactions,
                AVG(f.avg_ticket_ttc) as avg_ticket
            FROM fact_daily_sales f
            JOIN dim_date d ON f.date_key = d.date_key
            GROUP BY d.year, d.month_number, d.month_name
            ORDER BY d.year, d.month_number
            """
        
        conn = self.get_connection()
        try:
            df = pd.read_sql(query, conn)
            return df.to_dict('records')
        finally:
            conn.close()
    
    def get_top_products(self, limit=10):
        """Get top performing products"""
        query = f"""
        SELECT TOP {limit}
            p.product_name,
            p.family,
            SUM(f.quantity_sold) as total_quantity,
            SUM(f.revenue_ttc) as total_revenue,
            AVG(f.margin) as avg_margin,
            COUNT(DISTINCT f.date_key) as days_sold
        FROM fact_product_performance f
        JOIN dim_product p ON f.product_key = p.product_key
        WHERE p.is_current = 1
        GROUP BY p.product_name, p.family
        ORDER BY total_revenue DESC
        """
        
        conn = self.get_connection()
        try:
            df = pd.read_sql(query, conn)
            return df.to_dict('records')
        finally:
            conn.close()
    
    def get_payment_analysis(self):
        """Get payment method analysis"""
        query = """
        SELECT 
            pm.method_name,
            COUNT(*) as payment_count,
            SUM(f.total_amount) as total_amount,
            AVG(f.avg_amount) as avg_amount
        FROM fact_payments f
        JOIN dim_payment_method pm ON f.payment_method_key = pm.payment_method_key
        GROUP BY pm.method_name
        ORDER BY total_amount DESC
        """
        
        conn = self.get_connection()
        try:
            df = pd.read_sql(query, conn)
            return df.to_dict('records')
        finally:
            conn.close()
    
    def get_product_details(self, product_code=None):
        """Get detailed product performance"""
        query = """
        SELECT 
            p.product_code,
            p.product_name,
            p.family,
            p.category,
            f.date_key,
            f.quantity_sold,
            f.revenue_ht,
            f.revenue_ttc,
            f.margin,
            d.full_date
        FROM fact_product_performance f
        JOIN dim_product p ON f.product_key = p.product_key
        JOIN dim_date d ON f.date_key = d.date_key
        WHERE p.is_current = 1
        """
        
        if product_code:
            query += f" AND p.product_code = '{product_code}'"
        
        query += " ORDER BY d.full_date DESC"
        
        conn = self.get_connection()
        try:
            df = pd.read_sql(query, conn)
            return df.to_dict('records')
        finally:
            conn.close()
    
    def get_sales_by_hour(self):
        """Get sales distribution by hour"""
        query = """
        SELECT 
            hour_of_day,
            SUM(total_sales) as sales,
            COUNT(*) as transactions
        FROM fact_hourly_sales
        WHERE date_key = CONVERT(INT, FORMAT(GETDATE(), 'yyyyMMdd'))
        GROUP BY hour_of_day
        ORDER BY hour_of_day
        """
        
        conn = self.get_connection()
        try:
            df = pd.read_sql(query, conn)
            return df.to_dict('records')
        finally:
            conn.close()
    
    def get_customer_insights(self):
        """Get customer analytics"""
        query = """
        SELECT 
            c.customer_type,
            COUNT(DISTINCT c.customer_key) as customer_count,
            SUM(f.total_ttc) as total_purchases,
            AVG(f.avg_ticket_ttc) as avg_purchase
        FROM fact_daily_sales f
        JOIN dim_customer c ON f.customer_key = c.customer_key
        WHERE c.is_current = 1
        GROUP BY c.customer_type
        """
        
        conn = self.get_connection()
        try:
            df = pd.read_sql(query, conn)
            return df.to_dict('records')
        finally:
            conn.close()