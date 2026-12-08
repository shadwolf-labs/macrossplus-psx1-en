-- From boot: exec breakpoints at YM_BPS (comma list of hex addresses, YM_BPMAX hits each), screenshots every
-- YM_EVERY frames from YM_S0 to YM_S1, then quit. Needs YM_REDUX_ARGS="-interpreter -debugger".
local p = {}
for a in string.gmatch(os.getenv("YM_BPS") or "", "[^,]+") do
    p[#p + 1] = { frame = 1, bp = tonumber(a, 16), max = tonumber(os.getenv("YM_BPMAX") or "5"),
        memat = os.getenv("YM_MEMAT") and tonumber(os.getenv("YM_MEMAT"), 16), memlen = 96 }
end
for fr, k in string.gmatch(os.getenv("YM_PRESS") or "", "(%d+):(%a+)") do p[#p + 1] = { frame = tonumber(fr), press = k } end
local s0, s1 = tonumber(os.getenv("YM_S0") or "1800"), tonumber(os.getenv("YM_S1") or "2600")
for f = s0, s1, tonumber(os.getenv("YM_EVERY") or "60") do p[#p + 1] = { frame = f, shot = string.format("s%05d", f) } end
if os.getenv("YM_DUMPAT") then p[#p + 1] = { frame = tonumber(os.getenv("YM_DUMPAT")), dump = "d" } end
for fr in string.gmatch(os.getenv("YM_DUMPS") or "", "%d+") do p[#p + 1] = { frame = tonumber(fr), dump = "d" .. fr } end
if os.getenv("YM_STATEAT") then p[#p + 1] = { frame = tonumber(os.getenv("YM_STATEAT")), state = "st" } end
p[#p + 1] = { frame = s1 + 1, quit = true }
table.sort(p, function(a, b) return a.frame < b.frame end)
return p
