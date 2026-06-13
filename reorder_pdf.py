import os
import sys
import argparse
from pypdf import PdfReader, PdfWriter

def reorder_pdf(input_path, output_path=None, interactive=True):
    """
    Reorders an 8-page PDF such that:
      - 5th page becomes 2nd page (0-based index 4 goes to index 1)
      - 6th page becomes 4th page (0-based index 5 goes to index 3)
      - 7th page becomes 6th page (0-based index 6 goes to index 5)
    
    The remaining pages (1st, 2nd, 3rd, 4th, 8th) maintain their relative order.
    """
    if not os.path.exists(input_path):
        if interactive:
            print(f"Error: The input file '{input_path}' does not exist.")
            return False
        else:
            raise FileNotFoundError(f"The input file '{input_path}' does not exist.")

    try:
        reader = PdfReader(input_path)
        num_pages = len(reader.pages)
        
        if num_pages != 8:
            msg = f"This script is configured for exactly 8 pages, but the input PDF has {num_pages} pages."
            if interactive:
                print(f"Error: {msg}")
                sys.exit(1)
            else:
                raise ValueError(msg)

        # 0-based page mapping for the new order:
        # Original:  [1st, 2nd, 3rd, 4th, 5th, 6th, 7th, 8th] (Indices: 0, 1, 2, 3, 4, 5, 6, 7)
        # Target:    [1st, 5th, 2nd, 6th, 3rd, 7th, 4th, 8th] (Indices: 0, 4, 1, 5, 2, 6, 3, 7)
        new_order = [0, 4, 1, 5, 2, 6, 3, 7]
        
        writer = PdfWriter()
        for page_index in new_order:
            writer.add_page(reader.pages[page_index])
            
        if not output_path:
            directory, filename = os.path.split(input_path)
            name, ext = os.path.splitext(filename)
            output_path = os.path.join(directory, f"{name}_reordered{ext}")

        with open(output_path, "wb") as f:
            writer.write(f)
            
        print(f"Successfully reordered pages and saved to: {output_path}")
        print("New page sequence:")
        print("  Position 1 -> Original Page 1")
        print("  Position 2 -> Original Page 5")
        print("  Position 3 -> Original Page 2")
        print("  Position 4 -> Original Page 6")
        print("  Position 5 -> Original Page 3")
        print("  Position 6 -> Original Page 7")
        print("  Position 7 -> Original Page 4")
        print("  Position 8 -> Original Page 8")
        return True

    except Exception as e:
        if interactive:
            print(f"An unexpected error occurred: {e}")
            return False
        else:
            raise e

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Reorder pages of an 8-page PDF.")
    parser.add_argument("input_pdf", help="Path to the source PDF file.")
    parser.add_argument("-o", "--output", help="Path to the destination PDF file. If not provided, saves as [input_name]_reordered.pdf", default=None)
    
    args = parser.parse_args()
    reorder_pdf(args.input_pdf, args.output)
