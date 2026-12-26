-- Every ending seen, for the bonus list of SCENE='OMAKE1': next to warp.lua, all rows of any list (openexselect) open.
-- The two "is row i unlocked?" calls of lists.lua, set when the EXE has just loaded (compiled code is kept).
local ffi = require("ffi")
local done = false
L.on_frame(function()
  local w = ffi.cast("uint32_t*", PCSX.getMemPtr())
  if done or w[0x5A850 / 4] ~= 0x800160C8 then return end
  w[0x221E0 / 4], w[0x22260 / 4] = 0x24020001, 0x24020001
  done = true
end)
