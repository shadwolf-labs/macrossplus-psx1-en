-- From a state: log every file load (the load wrapper 0x801b8e70 and the async loader 0x801b91a8, file id = group*256+entry in a0) while pressing
-- YM_KEYS (as keys.lua). Needs YM_REDUX_ARGS="-interpreter -debugger".
local gap = tonumber(os.getenv("YM_GAP") or "2")
local p = { { frame = 1, bp = 0x801b8e70, max = 400 }, { frame = 1, bp = 0x801b91a8, max = 400 }, { frame = 1, bp = 0x80050114, max = 50 }, { frame = 1, bp = 0x80050c84, max = 50 } }
local f, i = 3, 0
for k in string.gmatch(os.getenv("YM_KEYS") or "", "[^,]+") do
    i = i + 1
    p[#p + 1] = { frame = f - 2, shot = string.format("k%02d", i) }
    if k ~= "WAIT" then p[#p + 1] = { frame = f, press = k } end
    f = f + gap * 60
end
p[#p + 1] = { frame = f, shot = "end", dump = "end" }
p[#p + 1] = { frame = f + 1, quit = true }
table.sort(p, function(a, b) return a.frame < b.frame end)
return p
