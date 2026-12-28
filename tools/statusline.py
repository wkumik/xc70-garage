"""Claude Code status line: prints a short line and saves Claude's rate limits to board/claude_usage.json for the board page."""
import json,sys,time,os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
try:d=json.load(sys.stdin)
except Exception:d={}
rl=d.get('rate_limits') or {}
out={'t':time.time(),'rate_limits':rl,'keys':sorted(d)}
try:
    json.dump(out,open(os.path.join(R,'board','claude_usage.json'),'w'))
except Exception:pass
def pct(k):
    v=rl.get(k) or {}
    p=v.get('used_percentage')
    return '?' if p is None else f"{p:.0f}%"
print(f"{(d.get('model') or {}).get('display_name','')}  5h {pct('five_hour')}  week {pct('seven_day')}")
