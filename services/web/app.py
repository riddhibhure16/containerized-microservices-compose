"""Web service: serves small UI, proxies API info."""
import json, os, urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer
API=os.getenv("API_URL","http://api:8000")
HTML="""<!doctype html><title>Microservices Demo</title>
<h1>Containerized Microservices</h1><p>Web + API + Worker + Redis + Nginx, via Docker Compose.</p>
<p><a href='/api/info'>API info</a> | <a href='/api/jobs'>Jobs</a></p>
<form method='post' action='/api/jobs'><button>Queue demo job</button></form>"""
class H(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path=="/health":
            b=b'{"status":"ok","service":"web"}'; ct="application/json"
        elif self.path.startswith("/api/"):
            try:
                with urllib.request.urlopen(API+self.path,timeout=3) as r: b=r.read()
            except Exception as e: b=json.dumps({"error":str(e)}).encode()
            ct="application/json"
        else: b=HTML.encode(); ct="text/html"
        self.send_response(200); self.send_header("Content-Type",ct); self.send_header("Content-Length",str(len(b))); self.end_headers(); self.wfile.write(b)
    def do_POST(self):
        try:
            req=urllib.request.Request(API+"/api/jobs",data=b'{"task":"demo"}',headers={"Content-Type":"application/json"})
            with urllib.request.urlopen(req,timeout=3) as r: b=r.read()
        except Exception as e: b=json.dumps({"error":str(e)}).encode()
        self.send_response(201); self.send_header("Content-Type","application/json"); self.send_header("Content-Length",str(len(b))); self.end_headers(); self.wfile.write(b)
    def log_message(self,*a): pass
if __name__=="__main__":
    HTTPServer(("0.0.0.0",int(os.getenv("PORT","8080"))),H).serve_forever()
