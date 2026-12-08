-- Press YM_BTNS (comma list) in turn every 10 frames; screenshot + memory dump every YM_STEP frames, YM_N times.
local step = tonumber(os.getenv("YM_STEP") or "120")
local n = tonumber(os.getenv("YM_N") or "8")
local btns = {}
for b in string.gmatch(os.getenv("YM_BTNS") or "SQUARE", "[^,]+") do btns[#btns + 1] = b end
local p = {}
local k = 0
for f = 5, n * step, 10 do
    k = k + 1
    p[#p + 1] = { frame = f, press = btns[(k - 1) % #btns + 1], hold = 5 }
end
for i = 1, n do
    p[#p + 1] = { frame = i * step + 1, shot = string.format("d%02d", i) }
    p[#p + 1] = { frame = i * step + 1, dump = string.format("d%02d", i) }
end
p[#p + 1] = { frame = n * step + 2, quit = true }
table.sort(p, function(a, b) return a.frame < b.frame end)
return p
