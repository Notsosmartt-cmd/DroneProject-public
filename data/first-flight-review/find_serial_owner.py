import ctypes,os,msvcrt
from ctypes import wintypes as w
nt=ctypes.WinDLL('ntdll');k=ctypes.WinDLL('kernel32',use_last_error=True)
class E(ctypes.Structure):
 _fields_=[('obj',ctypes.c_void_p),('pid',ctypes.c_size_t),('handle',ctypes.c_size_t),('access',w.ULONG),('trace',w.USHORT),('typ',w.USHORT),('attrs',w.ULONG),('reserved',w.ULONG)]
k.OpenProcess.restype=w.HANDLE;k.DuplicateHandle.argtypes=[w.HANDLE,w.HANDLE,w.HANDLE,ctypes.POINTER(w.HANDLE),w.DWORD,w.BOOL,w.DWORD];k.GetCurrentProcess.restype=w.HANDLE;k.CloseHandle.argtypes=[w.HANDLE]
fd=os.open(r'G:\DroneProject\data\first-flight-review\report.md',os.O_RDONLY);own=msvcrt.get_osfhandle(fd)
size=32*1024*1024
while True:
 buf=ctypes.create_string_buffer(size);need=w.ULONG();status=nt.NtQuerySystemInformation(64,buf,size,ctypes.byref(need))
 if status==0:break
 size=max(size*2,need.value+1024)
 if size>256*1024*1024:raise RuntimeError('Cannot query handles')
n=ctypes.c_size_t.from_buffer(buf).value;off=ctypes.sizeof(ctypes.c_size_t)*2;arr=(E*n).from_buffer(buf,off)
typeidx=next((e.typ for e in arr if e.pid==os.getpid() and e.handle==own),None); print('file type',typeidx,'total',n,flush=True)
ids={66832,61896,56088,73260,78596,57468,42008,74292}
counts={}
for e in arr:
 if e.pid not in ids or e.typ!=typeidx:continue
 ph=k.OpenProcess(0x40,False,e.pid)
 if not ph:continue
 d=w.HANDLE();ok=k.DuplicateHandle(ph,w.HANDLE(e.handle),k.GetCurrentProcess(),ctypes.byref(d),0,False,2);k.CloseHandle(ph)
 if not ok:continue
 try:
  out=ctypes.create_string_buffer(8192);req=w.ULONG();s=nt.NtQueryObject(d,1,out,len(out),ctypes.byref(req))
  if s==0:
   length=ctypes.c_ushort.from_buffer(out).value; ptr=ctypes.c_void_p.from_buffer(out,8).value
   if length and ptr:
    name=ctypes.wstring_at(ptr,length//2)
    if any(x in name.lower() for x in ('usbser','serial','com3')):print('FOUND',e.pid,name,flush=True)
 finally:k.CloseHandle(d)
print('done')
