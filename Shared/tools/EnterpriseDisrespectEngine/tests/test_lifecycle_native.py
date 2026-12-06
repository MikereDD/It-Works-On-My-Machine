"""Native Windows CTRL_BREAK qualification in an owned private console.

No physical Ctrl+C claim: a dedicated sender attaches only to the new fixture
console; the controller retains an OS handle to the exact child until reaped.
"""
import ctypes
import json
import os
import pathlib
import subprocess
import sys
import tempfile
import time
import unittest

APP = pathlib.Path(__file__).resolve().parents[1]
FIXTURE = r'''
import json,pathlib,signal,subprocess,sys,time
root=pathlib.Path(sys.argv[1]);sys.path.insert(0,sys.argv[2]);mode=sys.argv[3];delivery=sys.argv[4]=='1'
import renderer
real=subprocess.Popen;owned=[];requests=[]
original_request=renderer.Cancellation.request
def request(self,signum=None,frame=None):
 requests.append(signum);original_request(self,signum,frame)
renderer.Cancellation.request=request

def stage(name):
 (root/'stage').write_text(name)

def gate():
 deadline=time.monotonic()+6
 while not (root/'go').exists():
  if time.monotonic()>deadline:raise RuntimeError('native fixture gate deadline')
  time.sleep(.01)

class Proxy:
 def __init__(self,p):self.p=p;self.first=True
 def __getattr__(self,n):return getattr(self.p,n)
 def communicate(self,**kw):
  if self.first:
   self.first=False;stage('active')
  return self.p.communicate(**kw)
 def wait(self,**kw):
  if self.first:
   self.first=False;stage('active')
  return self.p.wait(**kw)
 def kill(self):
  if mode=='cleanup':stage('cleanup');gate()
  self.p.kill()

def spawn(*a,**kw):
 p=real([sys.executable,'-B',str(root/'child.py'),str(root/'child-ready')],**kw);owned.append(p)
 (root/'pid').write_text(str(p.pid))
 if mode=='creating':stage('creating');gate()
 return Proxy(p)
renderer.subprocess.Popen=spawn
code=0;notes=[]
try:
 if delivery:renderer.Renderer().render(['--text=READY','--color=none'])
 else:renderer.run_capture(['native-fixture'],timeout=15,shell=False)
except KeyboardInterrupt as e:code=130;notes=getattr(e,'__notes__',[])
finally:
 receipt={'mode':mode,'delivery':delivery,'requests':len(requests),'notes':notes,'owned':[{'pid':p.pid,'returncode':p.poll(),'stdout_closed':p.stdout is None or p.stdout.closed,'stderr_closed':p.stderr is None or p.stderr.closed} for p in owned]}
 (root/'receipt.json').write_text(json.dumps(receipt))
raise SystemExit(code)
'''
SENDER = r'''
import ctypes,sys,time
k=ctypes.WinDLL('kernel32',use_last_error=True)
k.FreeConsole()
if not k.AttachConsole(int(sys.argv[1])):raise OSError(ctypes.get_last_error(),'AttachConsole')
HANDLER=ctypes.WINFUNCTYPE(ctypes.c_bool,ctypes.c_uint)
handler=HANDLER(lambda event:True)
if not k.SetConsoleCtrlHandler(handler,True):raise OSError(ctypes.get_last_error(),'SetConsoleCtrlHandler')
# Group zero is safe ONLY because this is a separately created private console.
if not k.GenerateConsoleCtrlEvent(1,0):raise OSError(ctypes.get_last_error(),'GenerateConsoleCtrlEvent')
time.sleep(.08)
k.FreeConsole()
'''


@unittest.skipUnless(os.name == "nt", "Native Windows private console required")
class NativeLifecycleRegressions(unittest.TestCase):
    def exercise(self, mode, delivery):
        from ctypes import wintypes
        kernel = ctypes.WinDLL("kernel32", use_last_error=True)
        kernel.OpenProcess.argtypes = (wintypes.DWORD, wintypes.BOOL, wintypes.DWORD)
        kernel.OpenProcess.restype = wintypes.HANDLE
        kernel.WaitForSingleObject.argtypes = (wintypes.HANDLE, wintypes.DWORD)
        kernel.GetExitCodeProcess.argtypes = (wintypes.HANDLE, ctypes.POINTER(wintypes.DWORD))
        kernel.TerminateProcess.argtypes = (wintypes.HANDLE, wintypes.UINT)
        kernel.CloseHandle.argtypes = (wintypes.HANDLE,)
        with tempfile.TemporaryDirectory(prefix="ede-native-") as directory:
            root = pathlib.Path(directory)
            (root / "fixture.py").write_text(FIXTURE, encoding="utf8")
            (root / "sender.py").write_text(SENDER, encoding="utf8")
            (root / "child.py").write_text(
                "import pathlib,signal,sys,time\n"
                "signal.signal(signal.SIGBREAK,lambda *a:None)\n"
                "pathlib.Path(sys.argv[1]).write_text('ready')\n"
                "time.sleep(30)\n", encoding="utf8")
            startup = subprocess.STARTUPINFO()
            startup.dwFlags |= subprocess.STARTF_USESHOWWINDOW
            startup.wShowWindow = 0
            process = subprocess.Popen(
                [sys.executable, "-B", str(root / "fixture.py"), str(root), str(APP), mode, "1" if delivery else "0"],
                creationflags=subprocess.CREATE_NEW_CONSOLE,
                startupinfo=startup,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
            )
            child_handle = None
            controller_cleanup = False
            def await_condition(predicate):
                deadline = time.monotonic() + 10
                while not predicate():
                    self.assertIsNone(process.poll(), "fixture exited before signal handshake")
                    if time.monotonic() >= deadline:
                        self.fail("native handshake deadline exceeded")
                    time.sleep(.01)
            def send():
                result = subprocess.run([sys.executable, "-B", str(root / "sender.py"), str(process.pid)], capture_output=True, timeout=5)
                self.assertEqual(result.returncode, 0, result.stderr)
            try:
                await_condition(lambda: (root / "pid").exists() and (root / "child-ready").exists() and (root / "stage").exists())
                pid = int((root / "pid").read_text())
                child_handle = kernel.OpenProcess(0x00100000 | 0x1000 | 0x0001, False, pid)
                self.assertTrue(child_handle, "could not bind native child process handle")
                if mode == "creating":
                    self.assertEqual((root / "stage").read_text(), "creating")
                send()
                if mode == "cleanup":
                    await_condition(lambda: (root / "stage").read_text() == "cleanup")
                    send()
                    send()
                (root / "go").touch()
                stdout, stderr = process.communicate(timeout=10)
                self.assertEqual(process.returncode, 130, stderr)
                receipt = json.loads((root / "receipt.json").read_text())
                self.assertGreaterEqual(receipt["requests"], 3 if mode == "cleanup" else 1)
                self.assertEqual(len(receipt["owned"]), 1)
                self.assertIsNotNone(receipt["owned"][0]["returncode"])
                self.assertTrue(receipt["owned"][0]["stdout_closed"])
                self.assertTrue(receipt["owned"][0]["stderr_closed"])
                self.assertEqual(kernel.WaitForSingleObject(child_handle, 1000), 0)
                status = wintypes.DWORD()
                self.assertTrue(kernel.GetExitCodeProcess(child_handle, ctypes.byref(status)))
                receipt.update(mechanism="GenerateConsoleCtrlEvent CTRL_BREAK, private new console; NOT physical Ctrl+C", controller_pid=process.pid, exact_child_handle_signaled=True, native_child_exit=status.value, fixture_exit=process.returncode)
                print("NATIVE " + json.dumps(receipt))
            finally:
                if process.poll() is None:
                    controller_cleanup = True
                    process.kill()
                process.wait(timeout=5)
                if child_handle:
                    if kernel.WaitForSingleObject(child_handle, 0) != 0:
                        controller_cleanup = True
                        kernel.TerminateProcess(child_handle, 1)
                        kernel.WaitForSingleObject(child_handle, 2000)
                    kernel.CloseHandle(child_handle)
                process.stdout.close()
                process.stderr.close()
                if controller_cleanup:
                    print("NATIVE controller forced fixture cleanup after failed acceptance")

    def test_native_capture_creation_cancellation(self):
        self.exercise("creating", False)
    def test_native_delivery_creation_cancellation(self):
        self.exercise("creating", True)
    def test_native_capture_repeated_cleanup_events(self):
        self.exercise("cleanup", False)
    def test_native_delivery_repeated_cleanup_events(self):
        self.exercise("cleanup", True)


if __name__ == "__main__":
    unittest.main(verbosity=2)
