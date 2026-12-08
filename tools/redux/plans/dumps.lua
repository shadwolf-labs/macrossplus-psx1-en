-- Screenshot + memory dump every YM_STEP frames (default 120), YM_N times (default 6). For memory searches.
local step = tonumber(os.getenv("YM_STEP") or "120")
local n = tonumber(os.getenv("YM_N") or "6")
local p = {}
for i = 1, n do
    p[#p + 1] = { frame = i * step, shot = string.format("d%02d", i) }
    p[#p + 1] = { frame = i * step, dump = string.format("d%02d", i) }
end
p[#p + 1] = { frame = n * step + 1, quit = true }
return p
