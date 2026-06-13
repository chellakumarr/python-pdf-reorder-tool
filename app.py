import os
import io
import tempfile
import json
from http.server import HTTPServer, BaseHTTPRequestHandler
from reorder_pdf import reorder_pdf

class PDFReorderHTTPRequestHandler(BaseHTTPRequestHandler):
    
    def do_GET(self):
        if self.path == '/':
            self.send_response(200)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.end_headers()
            try:
                with open('templates/index.html', 'rb') as f:
                    self.wfile.write(f.read())
            except Exception as e:
                self.wfile.write(f"Error loading template: {str(e)}".encode('utf-8'))
                
        elif self.path == '/static/style.css':
            self.send_response(200)
            self.send_header('Content-Type', 'text/css')
            self.end_headers()
            try:
                with open('static/style.css', 'rb') as f:
                    self.wfile.write(f.read())
            except Exception as e:
                self.wfile.write(b"")
                
        elif self.path == '/static/app.js':
            self.send_response(200)
            self.send_header('Content-Type', 'application/javascript')
            self.end_headers()
            try:
                with open('static/app.js', 'rb') as f:
                    self.wfile.write(f.read())
            except Exception as e:
                self.wfile.write(b"")
                
        else:
            self.send_error(404, "File not found")

    def do_POST(self):
        if self.path == '/reorder':
            content_type = self.headers.get('Content-Type')
            if not content_type or 'multipart/form-data' not in content_type:
                self.send_error_json(400, "Content-Type must be multipart/form-data")
                return
            
            # Extract boundary
            boundary = None
            for part in content_type.split(';'):
                part = part.strip()
                if part.startswith('boundary='):
                    boundary = part.split('=', 1)[1].encode('utf-8')
                    break
            
            if not boundary:
                self.send_error_json(400, "Boundary not found in Content-Type")
                return
            
            # Content Length validation (max 16MB)
            content_length = int(self.headers.get('Content-Length', 0))
            if content_length == 0 or content_length > 16 * 1024 * 1024:
                self.send_error_json(400, "Invalid file size. Maximum size allowed is 16MB.")
                return
            
            body_bytes = self.rfile.read(content_length)
            
            # Extract PDF binary data
            pdf_bytes = self.parse_multipart(body_bytes, boundary)
            if not pdf_bytes:
                self.send_error_json(400, "No file uploaded or invalid payload structure.")
                return
            
            input_file = None
            output_file_path = None
            
            try:
                # Save input to temporary file
                input_file = tempfile.NamedTemporaryFile(delete=False, suffix='.pdf')
                input_file.write(pdf_bytes)
                input_file.close()
                
                # Get a temporary output path
                output_fd, output_file_path = tempfile.mkstemp(suffix='.pdf')
                os.close(output_fd)
                
                # Reorder the PDF pages (interactive=False)
                success = reorder_pdf(input_file.name, output_file_path, interactive=False)
                if not success:
                    raise ValueError("Failed to reorder the PDF pages.")
                
                # Read output file bytes
                with open(output_file_path, 'rb') as f:
                    result_bytes = f.read()
                
                # Send response
                self.send_response(200)
                self.send_header('Content-Type', 'application/pdf')
                self.send_header('Content-Disposition', 'attachment; filename="reordered.pdf"')
                self.send_header('Content-Length', str(len(result_bytes)))
                self.end_headers()
                self.wfile.write(result_bytes)
                
            except ValueError as val_err:
                self.send_error_json(400, str(val_err))
            except Exception as e:
                self.send_error_json(500, f"An error occurred: {str(e)}")
            finally:
                # Cleanup temp files
                if input_file and os.path.exists(input_file.name):
                    try: os.remove(input_file.name)
                    except: pass
                if output_file_path and os.path.exists(output_file_path):
                    try: os.remove(output_file_path)
                    except: pass
        else:
            self.send_error(404, "Not found")

    def parse_multipart(self, body_bytes, boundary):
        # Parts are separated by '--' + boundary
        parts = body_bytes.split(b'--' + boundary)
        for part in parts:
            if not part or part == b'--\r\n' or part == b'--':
                continue
            
            if b'\r\n\r\n' in part:
                headers_part, content = part.split(b'\r\n\r\n', 1)
                
                # Clean up leading \r\n from headers if present
                if headers_part.startswith(b'\r\n'):
                    headers_part = headers_part[2:]
                
                headers_str = headers_part.decode('utf-8', errors='ignore')
                if 'name="pdf_file"' in headers_str:
                    # Content ends with \r\n
                    if content.endswith(b'\r\n'):
                        content = content[:-2]
                    return content
        return None

    def send_error_json(self, status_code, message):
        response_data = json.dumps({'error': message}).encode('utf-8')
        self.send_response(status_code)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(response_data)))
        self.end_headers()
        self.wfile.write(response_data)

def run_server():
    server_address = ('0.0.0.0', 5000)
    httpd = HTTPServer(server_address, PDFReorderHTTPRequestHandler)
    print("Server running at http://0.0.0.0:5000/")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down server.")
        httpd.server_close()

if __name__ == '__main__':
    run_server()
