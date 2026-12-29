"""API service: stdlib HTTP, Redis via raw socket (RESP), in-memory fallback."""
import json, os, socket, time
from http.server import BaseHTTPRequestHandler, HTTPServer

REDIS_HOST=os.getenv("REDIS_HOST","redis"); REDIS_PORT=int(os.getenv("REDIS_PORT","6379"))
jobs=[]

def redis_cmd(*args):
    try:
        with socket.create_connection((REDIS_HOST,REDIS_PORT),timeout=2) as s:
            cmd=f"*{len(args)}\r\n"+"".join(f"${len(str(a))}\r\n{a}\r\n" for a in args)
            s.sendall(cmd.encode()); return s.recv(4096).decode(errors="ignore")
    except OSError:
        return None

def make_job(payload):
    job={"id":int(time.time()*1000),"task":payload.get("task","demo"),"status":"queued"}
    jobs.append(job); redis_cmd("LPUSH","jobs",json.dumps(job)); return job

class H(BaseHTTPRequestHandler):
    def _j(self,code,obj):
        b=json.dumps(obj).encode(); self.send_response(code)
        self.send_header("Content-Type","application/json"); self.send_header("Content-Length",str(len(b))); self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        if self.path=="/health": self._j(200,{"status":"ok","service":"api","redis":bool(redis_cmd("PING"))})
        elif self.path=="/api/jobs": self._j(200,{"jobs":jobs})
        elif self.path=="/api/info": self._j(200,{"service":"api","version":"1.0","stack":"python-stdlib"})
        else: self._j(404,{"error":"not found"})
    def do_POST(self):
        if self.path=="/api/jobs":
            n=int(self.headers.get("Content-Length",0)); payload=json.loads(self.rfile.read(n) or b"{}")
            self._j(201,make_job(payload))
        else: self._j(404,{"error":"not found"})
    def log_message(self,*a): pass

if __name__=="__main__":
    HTTPServer(("0.0.0.0",int(os.getenv("PORT","8000"))),H).serve_forever()
