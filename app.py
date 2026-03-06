"""
Sales Analytics Web Application
Flask app for dashboard and API endpoints
"""

import pyodbc
from datetime import datetime
import pandas as pd
import json
import logging
from flask import Flask, render_template, jsonify, request
from database.analytics_queries import AnalyticsQueries

app = Flask(__name__)
app.config.from_object('config.Config')

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize database queries
db = AnalyticsQueries()

@app.route('/')
def dashboard():
    """Main dashboard with KPIs and charts"""
    try:
        # Get KPIs
        kpis = db.get_dashboard_kpis()
        
        # Ensure all KPIs are numbers (not None)
        for key in kpis:
            if kpis[key] is None:
                kpis[key] = 0
            # Convert Decimal to float for JSON serialization
            elif hasattr(kpis[key], 'item'):
                kpis[key] = float(kpis[key])
        
        # Get sales trends
        sales_trends = db.get_sales_trends('month')
        
        # Get top products
        top_products = db.get_top_products(5)
        
        # Get payment analysis
        payments = db.get_payment_analysis()
        
        # Convert Decimal objects in lists
        for product in top_products:
            for key, value in product.items():
                if hasattr(value, 'item'):
                    product[key] = float(value)
        
        for payment in payments:
            for key, value in payment.items():
                if hasattr(value, 'item'):
                    payment[key] = float(value)
        
        return render_template('index.html',
                             kpis=kpis,
                             sales_trends=json.dumps(sales_trends),
                             top_products=top_products,
                             payments=payments)
    except Exception as e:
        logger.error(f"Dashboard error: {str(e)}")
        return render_template('error.html', error=str(e))

@app.route('/sales')
def sales_analysis():
    """Detailed sales analysis page"""
    try:
        # Get date range from request
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        
        # Get sales data
        sales_data = db.get_sales_trends('day')
        
        # Convert Decimal objects
        for item in sales_data:
            for key, value in item.items():
                if hasattr(value, 'item'):
                    item[key] = float(value)
        
        return render_template('sales.html',
                             sales_data=sales_data,
                             start_date=start_date,
                             end_date=end_date)
    except Exception as e:
        logger.error(f"Sales analysis error: {str(e)}")
        return render_template('error.html', error=str(e))

@app.route('/products')
def product_analysis():
    """Product performance page"""
    try:
        products = db.get_top_products(50)
        
        # Convert Decimal objects
        for product in products:
            for key, value in product.items():
                if hasattr(value, 'item'):
                    product[key] = float(value)
        
        return render_template('products.html', products=products)
    except Exception as e:
        logger.error(f"Product analysis error: {str(e)}")
        return render_template('error.html', error=str(e))

@app.route('/payments')
def payment_analysis():
    """Payment analysis page"""
    try:
        payments = db.get_payment_analysis()
        
        # Convert Decimal objects
        for payment in payments:
            for key, value in payment.items():
                if hasattr(value, 'item'):
                    payment[key] = float(value)
        
        return render_template('payments.html', payments=payments)
    except Exception as e:
        logger.error(f"Payment analysis error: {str(e)}")
        return render_template('error.html', error=str(e))

@app.route('/api/sales-data')
def api_sales_data():
    """API endpoint for AJAX charts"""
    try:
        data_type = request.args.get('type', 'trends')
        
        if data_type == 'trends':
            data = db.get_sales_trends('day')
        elif data_type == 'products':
            data = db.get_top_products(10)
        elif data_type == 'payments':
            data = db.get_payment_analysis()
        elif data_type == 'hourly':
            data = db.get_sales_by_hour()
        else:
            data = []
        
        # Convert Decimal objects
        for item in data:
            if isinstance(item, dict):
                for key, value in item.items():
                    if hasattr(value, 'item'):
                        item[key] = float(value)
        
        return jsonify({'success': True, 'data': data})
    except Exception as e:
        logger.error(f"API error: {str(e)}")
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/product/<product_code>')
def api_product_details(product_code):
    """API endpoint for product details"""
    try:
        data = db.get_product_details(product_code)
        
        # Convert Decimal objects
        for item in data:
            for key, value in item.items():
                if hasattr(value, 'item'):
                    item[key] = float(value)
        
        return jsonify({'success': True, 'data': data})
    except Exception as e:
        logger.error(f"Product details error: {str(e)}")
        return jsonify({'success': False, 'error': str(e)})

@app.route('/refresh-data')
def trigger_etl():
    """Manually trigger ETL process"""
    try:
        # You can call your ETL script here
        # import subprocess
        # result = subprocess.run(['/opt/sales_analytics_etl/venv/bin/python', 
        #                         '/opt/sales_analytics_etl/scripts/full_etl.py', 
        #                         '--type=incremental'], 
        #                        capture_output=True, text=True)
        
        return jsonify({'success': True, 'message': 'ETL triggered successfully'})
    except Exception as e:
        logger.error(f"ETL trigger error: {str(e)}")
        return jsonify({'success': False, 'error': str(e)})

@app.route('/health')
def health_check():
    """Health check endpoint for monitoring"""
    try:
        # Check database connection
        conn = pyodbc.connect(app.config["CONNECTION_STRING"], timeout=5)
        cursor = conn.cursor()
        cursor.execute("SELECT 1")
        result = cursor.fetchone()
        conn.close()
        
        return jsonify({
            "status": "healthy",
            "timestamp": datetime.now().isoformat(),
            "database": "connected",
            "db_test": result[0] if result else None
        })
    except Exception as e:
        logger.error(f"Health check failed: {str(e)}")
        return jsonify({
            "status": "unhealthy",
            "timestamp": datetime.now().isoformat(),
            "error": str(e)
        }), 500

@app.errorhandler(404)
def not_found_error(error):
    """Handle 404 errors"""
    return render_template('error.html', error="Page not found"), 404

@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    logger.error(f"Internal server error: {str(error)}")
    return render_template('error.html', error="Internal server error"), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)