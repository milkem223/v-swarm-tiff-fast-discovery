"""Launch the converter from a tiny stdlib-only process and record actual child max RSS."""
import json,os,sys,time
out=sys.argv[1];cmd=sys.argv[2:]
start=time.monotonic()
pid=os.posix_spawn(cmd[0],cmd,os.environ)
_,status,usage=os.wait4(pid,0)
result={'seconds':time.monotonic()-start,'rss_kib':usage.ru_maxrss,'exit':os.waitstatus_to_exitcode(status)}
with open(out,'x') as f:json.dump(result,f)
sys.exit(result['exit'])
