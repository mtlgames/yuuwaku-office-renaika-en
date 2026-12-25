-- Show any string array of the scripts in the game's list window (openexselect), next to warp.lua:
--   sk.py emu.py DISC --out DIR --debugger --script tools/debug/warp.lua --script tools/debug/list.lua \
--     --var "SCENE='LOOK_IT'" --var "LIST='datescene'" --frames 2400 --shot-every 60
-- LOOK_IT opens the list of `mochi` right away; the native takes the array's name as its third argument.
local ffi = require("ffi")
local NAME = 0x8000C400
L.on_exec(0x8001652C, function()
  local mem = PCSX.getMemPtr()
  local args = tonumber(PCSX.getRegisters().GPR.n.a1) % 0x200000
  ffi.copy(mem + NAME % 0x200000, LIST)
  ffi.cast("uint32_t*", mem + args)[2] = NAME
  L.log("LIST " .. LIST)
end)
-- a row shows only while the number array of the same name has its flag set: say yes to both tests
local function yes() PCSX.getRegisters().GPR.n.v0 = 1 end
L.on_exec(0x800221E8, yes)
L.on_exec(0x80022268, yes)
