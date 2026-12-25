-- Debug warp: from a cold boot, run any script by name (SCRIPT.ARC entry without ._SP).
--   sk.py emu.py DISC --out work/qa/warp --script tools/debug/warp.lua --var "SCENE='HO_OP_1'" --frames 1800
-- The game runs MAIN -> FD_MAIN -> fd_start (inits, title), then FD_MAIN's day loop, which opens the message window
-- and the HUD and then runs events. hook.asm renames script calls so that FD_MAIN's fd_start, run twice, runs fd_init1
-- (windows, music, affection) and fd_init2 (names, items), and its comrun1/comrun2 call runs SCENE:
-- a fresh game's variables (all but fd_init0's date table), the window already open, no logos, movie or title.
-- SCENE_OK: scenes.tsv checks 0x8000C101 = 1, latched once the game is running a script named SCENE.
local ffi = require("ffi")

local HOOK = { -- hook.asm assembled
  0x3C088001, 0x2508C200, 0x340C0005, 0x00A06821, 0x01007021, 0x91A90000, 0x91CA0000, 0x25AD0001,
  0x152A0006, 0x25CE0001, 0x1520FFFA, 0x00000000, 0xA1000000, 0x08015F57, 0x25050010, 0x258CFFFF,
  0x1580FFF2, 0x25080020, 0x08015F57, 0x00000000,
}
local SITE = 0x800592D4
local JAL_STRCPY, JAL_HOOK = 0x0C015F57, 0x0C003000

local function u32(a) return ffi.cast("uint32_t*", PCSX.getMemPtr() + a % 0x200000) end
local function str(a, s) ffi.copy(PCSX.getMemPtr() + a % 0x200000, s) end -- copies the NUL too

local warped, last = SCENE == nil or SCENE == "", nil
-- FD_MAIN runs its first call (code offset 0, fd_start) twice: a jump back to 0 replaces the op after it until then
local code, JUMP_AT = nil, 0x26
if not warped then assert(#SCENE < 16 and SCENE:match("^[%w_]+$"), "warp.lua: bad scene " .. SCENE) end
L.on_frame(function(n)
  if not warped and u32(SITE)[0] == JAL_STRCPY then -- the EXE is loaded, no script has run yet
    for i, w in ipairs(HOOK) do u32(0x8000C000)[i - 1] = w end
    PCSX.getMemPtr()[0xC101] = 0
    local to = SCENE:lower()
    local renames = { { "fd_start", "fd_init1" }, { "fd_start", "fd_init2" },
                      { "comrun1", to }, { "comrun2", to } }
    for i, r in ipairs(renames) do
      str(0x8000C200 + (i - 1) * 32, r[1]); str(0x8000C210 + (i - 1) * 32, r[2])
    end
    u32(SITE)[0] = JAL_HOOK
    warped = true
    L.log("WARP " .. SCENE .. " frame " .. n)
  end
  -- *0x80183690 = the running script's context, which starts with its name once loaded (absent if the load fails)
  local ctx = u32(0x80183690)[0]
  if warped and SCENE and ctx >= 0x80000000 and ctx < 0x80200000
     and ffi.string(PCSX.getMemPtr() + ctx % 0x200000, #SCENE + 1) == SCENE:upper() .. "\0" then
    PCSX.getMemPtr()[0xC101] = 1
  end
  if warped and SCENE and not code and ctx >= 0x80000000 and ctx < 0x80200000
     and ffi.string(PCSX.getMemPtr() + ctx % 0x200000, 8) == "FD_MAIN\0" then
    local ram = ffi.string(PCSX.getMemPtr(), 0x200000)
    local at = 1
    while true do
      at = ram:find("fd_start\0\34", at, true)
      if not at then break end
      -- the running copy is the one whose `exec` operand (code offset 0x19) is already an address
      if ram:byte(at - 4 + 0x1A) == 0x80 and ram:byte(at - 4 + 0x1E) == 0x80 then code = at - 4 end
      at = at + 1
    end
    if code then ffi.copy(PCSX.getMemPtr() + code + JUMP_AT, "\17\0\0\0\0", 5) end
  end
  if code and code ~= 0 and PCSX.getMemPtr()[0xC220] == 0 then -- fd_init2 has been called
    ffi.copy(PCSX.getMemPtr() + code + JUMP_AT, "\33\0\0\0\0\0", 6)
    code = 0
  end
  -- the first day opens with a greeting that waits for a button before the event runs
  if warped and SCENE and PCSX.getMemPtr()[0xC101] == 0 and n % 60 == 0 then L.press("circle", 6) end
  if SCENE_FLAG then
    local ok = warped and PCSX.getMemPtr()[SCENE_FLAG % 0x200000] == SCENE_VAL
    if ok ~= last then
      L.log((ok and "SCENE_OK " or "SCENE_FAIL ") .. tostring(SCENE) .. " frame " .. n)
      last = ok
    end
  end
end)
