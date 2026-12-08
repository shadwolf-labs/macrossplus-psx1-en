-- From a state: log hits of exec breakpoints YM_BPS (hex list, YM_BPMAX each) with YM_BPLEN bytes of memory at
-- register YM_BPREG (default sp: the stack, i.e. the return addresses of the callers); press YM_BTN every 20
-- frames (optional); screenshot every YM_EVERY frames; run YM_FRAMES frames. Needs YM_REDUX_ARGS="-interpreter -debugger".
local p = {}
for a in string.gmatch(os.getenv("YM_BPS") or "", "[^,]+") do
    p[#p + 1] = { frame = 1, bp = tonumber(a, 16), max = tonumber(os.getenv("YM_BPMAX") or "20"),
        a0bytes = tonumber(os.getenv("YM_BPLEN") or "96"), reg = os.getenv("YM_BPREG") or "sp", kind = os.getenv("YM_BPKIND"), width = tonumber(os.getenv("YM_BPWIDTH") or "4"),
        memat = os.getenv("YM_MEMAT") and tonumber(os.getenv("YM_MEMAT"), 16), memlen = 48, ifmem = os.getenv("YM_IFMEM") and tonumber(os.getenv("YM_IFMEM"), 16), ifbyte = tonumber(os.getenv("YM_IFBYTE") or "0", 16), ifreg = os.getenv("YM_IFREG"), ifval = tonumber(os.getenv("YM_IFVAL") or "0", 16) }
end
for f, a in string.gmatch(os.getenv("YM_LOADS") or "", "([^,@]+)@(%x+)") do p[#p + 1] = { frame = 1, load = f, addr = tonumber(a, 16) } end
local n, every, btn = tonumber(os.getenv("YM_FRAMES") or "1200"), tonumber(os.getenv("YM_EVERY") or "60"), os.getenv("YM_BTN")
for f = 2, n, every do p[#p + 1] = { frame = f, shot = string.format("t%05d", f) } end
if btn then for f = 10, n, 20 do p[#p + 1] = { frame = f, press = btn } end end
for fr, k in string.gmatch(os.getenv("YM_PRESS") or "", "(%d+):(%a+)") do p[#p + 1] = { frame = tonumber(fr), press = k } end
if os.getenv("YM_DUMPAT") then p[#p + 1] = { frame = tonumber(os.getenv("YM_DUMPAT")), dump = "mid" } end
p[#p + 1] = { frame = n, shot = "end", dump = "end" }
p[#p + 1] = { frame = n + 1, quit = true }
table.sort(p, function(a, b) return a.frame < b.frame end)
return p
