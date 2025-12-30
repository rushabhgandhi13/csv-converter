import streamlit as st
import pandas as pd
import re
from io import BytesIO

def extract_pincode(address):
    if pd.isna(address):
        return ""
    # Look for 6 digits, possibly at the end or preceded by a hyphen/space
    match = re.search(r'\b\d{6}\b', str(address))
    if match:
        return match.group(0)
    return ""

def parse_date(date_str):
    if pd.isna(date_str):
        return ""
    try:
        # Format: "04:15 PM, 29/12/2025"
        # Split by comma to get date part
        parts = str(date_str).split(',')
        if len(parts) > 1:
            date_part = parts[1].strip()
            return pd.to_datetime(date_part, dayfirst=True).strftime('%Y-%m-%d')
        return str(date_str)
    except:
        return str(date_str)

def convert_df(df):
    # Target columns based on sample file
    target_columns = [
        "Channel Name*", "Sale Order Item Code*", "Display Order Code*", "Total Price*",
        "Shipping Charges", "Gift Wrap Charges", "Total Discount", "Packet Number*",
        "Date(\"YYYY-MM-DD\")*", "Item SKU Code*", "Market Shipped*", "Shipping provider",
        "Shipping Address Name", "Shipping Address Phone", "Email", "Shipping Address Line 1",
        "Shipping Address Line 2", "Shipping Address City", "Shipping Address State",
        "Shipping Address Country", "Shipping Address Pincode*", "Shipping Country Code",
        "Billing Address Name", "Billing Address Line 1", "Billing Address Line 2",
        "Billing Address City", "Billing Address State", "Billing Address Country",
        "Billing Address Pincode", "Billing Address Phone", "Invoice Code", "Tracking Number",
        "Payment Type*", "Shipping Method", "Buyer GST Number", "Use Default Currency(Yes/No)"
    ]
    
    # Initialize new DataFrame with all columns
    new_df = pd.DataFrame(index=df.index, columns=target_columns)
    
    # Mappings
    new_df['Channel Name*'] = "Offline"
    new_df['Sale Order Item Code*'] = df['Order ID'].astype(str) + "-1"
    new_df['Display Order Code*'] = df['Order ID']
    new_df['Total Price*'] = df['Final Selling Price']
    new_df['Packet Number*'] = "1"
    new_df['Date("YYYY-MM-DD")*'] = df['Order Date'].apply(parse_date)
    new_df['Item SKU Code*'] = df['Sku ID']
    new_df['Market Shipped*'] = "Y"
    new_df['Shipping Address Pincode*'] = df['Customer Address'].apply(extract_pincode)
    new_df['Payment Type*'] = df['Payment Mode'].astype(str).str.upper()
    
    # Map additional fields available in source
    # Shipping Address Name -> Customer Name
    new_df['Shipping Address Name'] = df['Customer Name']
    # Shipping Address Phone -> Customer Number
    new_df['Shipping Address Phone'] = df['Customer Number']
    # Shipping Address Line 1 -> Customer Address (Full address for now as we don't have split)
    new_df['Shipping Address Line 1'] = df['Customer Address']
    
    # Tracking Number -> AWB NO.
    new_df['Tracking Number'] = df['AWB NO.']
    
    return new_df

st.title("ShopDeck to EasyEcom Converter")

uploaded_file = st.file_uploader("Choose a ShopDeck Order Summary CSV", type="csv")

if uploaded_file is not None:
    try:
        df = pd.read_csv(uploaded_file)
        st.write("Input Preview:")
        st.dataframe(df.head())
        
        result_df = convert_df(df)
        
        st.write("Converted Preview:")
        st.dataframe(result_df.head())
        
        csv = result_df.to_csv(index=False).encode('utf-8')
        
        st.download_button(
            label="Download Converted CSV",
            data=csv,
            file_name="converted_orders.csv",
            mime="text/csv",
        )
    except Exception as e:
        st.error(f"Error processing file: {e}")
