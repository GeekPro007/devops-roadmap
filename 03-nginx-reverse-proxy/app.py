import sys
from http.server import BaseHTTPRequestHandler, HTTPServer

NAME = sys.argv[1]
PORT = int(sys.argv[2])

class Handler(BaseHTTPRequestHandler):
   def do_GET(self):
       body = (
            f"Hello from {NAME} on port {PORT}\n"
            f"The backend recieved the path: {self.path}\n"
       )
       data = body.encode()
       self.send_response(200)
       self.send_header("Content-Type", "text/plain; charset=utf-8")
       self.send_header("Content-Length", str(len(data)))
       self.end_headers()
       self.wfile.write(data)

HTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
