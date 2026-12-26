-- The menus at their widest: 9,999,999 yen and all eight women met, from a savestate in which only Megumi is.
-- Money is 0x18375C (the status panel's copy on the heap follows when a menu redraws it; poking that one breaks whatever
-- reuses the memory). "Met" is an array of 8 on the script heap: node size 0x29, pointer to the one before, 1 0 0 0 ..
local ffi = require("ffi")
local met
L.on_frame(function()
  local w = ffi.cast("uint32_t*", PCSX.getMemPtr())
  w[0x18375C / 4] = 9999999
  if met then return end
  for i = 0x1C0000 / 4, 0x1F8000 / 4 do
    if w[i] == 0x29 and w[i + 1] >= 0x801C0000 and w[i + 1] < 0x80200000 and w[i + 2] == 1 then
      local rest = 0
      for k = 3, 9 do rest = rest + tonumber(w[i + k]) end
      if rest == 0 then
        for k = 3, 9 do w[i + k] = 1 end
        met = true
        L.log(string.format("MET %06X", i * 4))
      end
    end
  end
end)
