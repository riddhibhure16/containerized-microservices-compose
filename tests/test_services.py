import importlib.util, pathlib, sys, unittest
root=pathlib.Path(__file__).resolve().parents[1]
def load(name,path):
    spec=importlib.util.spec_from_file_location(name,root/path); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
api=load("api_app","services/api/app.py")
worker=load("worker","services/worker/worker.py")
class T(unittest.TestCase):
    def test_make_job(self):
        j=api.make_job({"task":"resize"}); self.assertEqual(j["task"],"resize"); self.assertEqual(j["status"],"queued")
    def test_worker_process(self):
        r=worker.process({"id":1,"task":"resize"}); self.assertEqual(r["status"],"done")
    def test_compose_has_services(self):
        t=(root/"docker-compose.yml").read_text()
        for s in ["nginx:","web:","api:","worker:","redis:"]: self.assertIn(s,t)
    def test_dockerfiles_nonroot(self):
        for p in ["services/api/Dockerfile","services/web/Dockerfile","services/worker/Dockerfile"]:
            self.assertIn("USER appuser",(root/p).read_text())
if __name__=="__main__": unittest.main()
