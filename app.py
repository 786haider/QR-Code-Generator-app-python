import streamlit as st
import qrcode
import io
import base64
from PIL import Image
import re

# Try to import barcode libraries with error handling
try:
    from python_barcode import Code128, EAN13, UPCA
    from python_barcode.writer import ImageWriter
    BARCODE_AVAILABLE = True
except ImportError:
    try:
        # Alternative import method
        import barcode
        from barcode import Code128, EAN13, UPCA
        from barcode.writer import ImageWriter
        BARCODE_AVAILABLE = True
    except ImportError:
        BARCODE_AVAILABLE = False

def create_qr_code(data, size=10, border=4):
    """Generate QR code"""
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=size,
        border=border,
    )
    qr.add_data(data)
    qr.make(fit=True)
    
    img = qr.make_image(fill_color="black", back_color="white")
    return img

def create_barcode(data, barcode_type='Code128'):
    """Generate barcode"""
    if not BARCODE_AVAILABLE:
        st.error("Barcode functionality not available. Please install python-barcode library.")
        return None
        
    try:
        if barcode_type == 'Code128':
            code = Code128(data, writer=ImageWriter())
        elif barcode_type == 'EAN13':
            # EAN13 needs exactly 12 digits (13th is checksum)
            if not re.match(r'^\d{12}$', data):
                st.error("EAN13 requires exactly 12 digits")
                return None
            code = EAN13(data, writer=ImageWriter())
        elif barcode_type == 'UPCA':
            # UPC-A needs exactly 11 digits (12th is checksum)
            if not re.match(r'^\d{11}$', data):
                st.error("UPC-A requires exactly 11 digits")
                return None
            code = UPCA(data, writer=ImageWriter())
        
        buffer = io.BytesIO()
        code.write(buffer)
        buffer.seek(0)
        img = Image.open(buffer)
        return img
    except Exception as e:
        st.error(f"Error generating barcode: {str(e)}")
        return None

def img_to_bytes(img):
    """Convert PIL image to bytes for download"""
    if img is None:
        return None
    
    buffer = io.BytesIO()
    
    # Convert image to RGB if it's in a different mode
    if hasattr(img, 'mode'):
        if img.mode in ('RGBA', 'LA', 'P'):
            img = img.convert('RGB')
    
    # Save image to buffer
    img.save(buffer, format='PNG')
    
    # Get bytes data
    img_bytes = buffer.getvalue()
    buffer.close()
    
    return img_bytes

def main():
    st.set_page_config(
        page_title="QR Code & Barcode Generator",
        page_icon="📱",
        layout="wide"
    )
    
    st.title("🎯 QR Code & Barcode Generator")
    st.markdown("Generate QR codes and barcodes quickly and easily!")
    
    # Create tabs
    tab1, tab2 = st.tabs(["📲 QR Code Generator", "📊 Barcode Generator"])
    
    with tab1:
        st.header("QR Code Generator")
        
        col1, col2 = st.columns([1, 1])
        
        with col1:
            qr_text = st.text_area(
                "Enter text or URL for QR code:",
                placeholder="https://example.com or any text",
                height=100
            )
            
            # QR Code customization
            st.subheader("Customization")
            qr_size = st.slider("Box Size", 5, 20, 10)
            qr_border = st.slider("Border Size", 1, 10, 4)
            
            generate_qr = st.button("Generate QR Code", type="primary", key="qr_generate")
        
        with col2:
            if generate_qr and qr_text:
                try:
                    qr_img = create_qr_code(qr_text, qr_size, qr_border)
                    
                    # Convert PIL image to bytes for display
                    img_bytes = img_to_bytes(qr_img)
                    if img_bytes:
                        st.image(img_bytes, caption="Generated QR Code")
                        
                        # Download button
                        st.download_button(
                            label="📥 Download QR Code",
                            data=img_bytes,
                            file_name="qrcode.png",
                            mime="image/png",
                            key="qr_download"
                        )
                    else:
                        st.error("Failed to convert image to bytes")
                        
                except Exception as e:
                    st.error(f"Error generating QR code: {str(e)}")
                    import traceback
                    st.code(traceback.format_exc())
            elif generate_qr:
                st.warning("Please enter some text or URL to generate QR code")
    
    with tab2:
        st.header("Barcode Generator")
        
        if not BARCODE_AVAILABLE:
            st.error("⚠️ Barcode functionality is not available.")
            st.info("To enable barcode generation, please install the required package by running:")
            st.code("pip install python-barcode[images]")
            st.info("Then restart the application.")
        else:
            col1, col2 = st.columns([1, 1])
            
            with col1:
                barcode_type = st.selectbox(
                    "Select Barcode Type:",
                    ["Code128", "EAN13", "UPCA"],
                    help="Code128: Any alphanumeric text\nEAN13: Exactly 12 digits\nUPC-A: Exactly 11 digits"
                )
                
                if barcode_type == "Code128":
                    barcode_text = st.text_input(
                        "Enter text for barcode:",
                        placeholder="Any alphanumeric text"
                    )
                elif barcode_type == "EAN13":
                    barcode_text = st.text_input(
                        "Enter 12 digits for EAN13:",
                        placeholder="123456789012",
                        max_chars=12
                    )
                else:  # UPCA
                    barcode_text = st.text_input(
                        "Enter 11 digits for UPC-A:",
                        placeholder="12345678901",
                        max_chars=11
                    )
                
                generate_barcode = st.button("Generate Barcode", type="primary", key="barcode_generate")
                
                # Display format requirements
                if barcode_type == "EAN13":
                    st.info("📝 EAN13 requires exactly 12 digits. The 13th digit (checksum) is calculated automatically.")
                elif barcode_type == "UPCA":
                    st.info("📝 UPC-A requires exactly 11 digits. The 12th digit (checksum) is calculated automatically.")
            
            with col2:
                if generate_barcode and barcode_text:
                    barcode_img = create_barcode(barcode_text, barcode_type)
                    if barcode_img:
                        # Convert PIL image to bytes for display
                        img_bytes = img_to_bytes(barcode_img)
                        if img_bytes:
                            st.image(img_bytes, caption=f"Generated {barcode_type} Barcode")
                            
                            # Download button
                            st.download_button(
                                label="📥 Download Barcode",
                                data=img_bytes,
                                file_name=f"barcode_{barcode_type.lower()}.png",
                                mime="image/png",
                                key="barcode_download"
                            )
                        else:
                            st.error("Failed to convert barcode image to bytes")
                elif generate_barcode:
                    st.warning("Please enter the required text/digits to generate barcode")
    
    # Instructions
    with st.expander("ℹ️ Instructions"):
        st.markdown("""
        ### QR Code Generator
        - Enter any text, URL, or data you want to encode
        - Customize the size and border of the QR code
        - Click "Generate QR Code" to create your QR code
        - Download the generated QR code as PNG
        
        ### Barcode Generator
        **Code128:** Universal barcode that can encode letters, numbers, and symbols
        - Use for: Product codes, inventory tracking, general purpose
        
        **EAN13:** European Article Number (13 digits)
        - Use for: Retail products sold internationally
        - Requires exactly 12 digits (13th is auto-calculated checksum)
        
        **UPC-A:** Universal Product Code (12 digits)
        - Use for: Retail products sold in North America
        - Requires exactly 11 digits (12th is auto-calculated checksum)
        """)

if __name__ == "__main__":
    main()