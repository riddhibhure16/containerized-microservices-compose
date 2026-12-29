"""Worker: pops jobs from Redis list via raw RESP, processes, logs. Falls back to heartbeat."""
import json, os, socket, time
REDIS_HOST=os.getenv("REDIS_HOST","redis"); REDIS_PORT=int(os.getenv("REDIS_PORT","6379"))
def process(job):
    return {"id":job.get("id"),"task":job.get("task"),"status":"done","result":f"processed {job.get('task')}"}
def redis_pop():
    try:
        with socket.create_connection((REDIS_HOST,REDIS_PORT),timeout=3) as s:
            s.sendall(b"*3\r\n$5\r\nBRPOP\r\n$4\r\njobs\r\n$2\r\n5\r\n")
            data=s.recv(8192).decode(errors="ignore")
            for line in data.split("\r\n"):
                if line.startswith("{"): return json.loads(line)
    except (OSError,json.JSONDecodeError):
        return None
    return None
if __name__=="__main__":
    print("worker started",flush=True)
    while True:
        job=redis_pop()
        if job: print(process(job),flush=True)
        else: print("worker heartbeat: waiting for jobs",flush=True); time.sleep(5)
