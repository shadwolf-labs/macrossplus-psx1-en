-- No buttons: screenshot every YM_EVERY frames and a memory dump every YM_DUMP frames from YM_S0 to YM_S1.
local s0 = tonumber(os.getenv("YM_S0") or "600")
local s1 = tonumber(os.getenv("YM_S1") or "6000")
local every = tonumber(os.getenv("YM_EVERY") or "300")
local dump = tonumber(os.getenv("YM_DUMP") or "0")
local p = {}
for f = s0, s1, every do p[#p + 1] = { frame = f, shot = string.format("s%05d", f) } end
if dump > 0 then for f = s0, s1, dump do p[#p + 1] = { frame = f + 1, dump = string.format("d%05d", f) } end end
p[#p + 1] = { frame = s1 + 2, quit = true }
table.sort(p, function(a, b) return a.frame < b.frame end)
return p
