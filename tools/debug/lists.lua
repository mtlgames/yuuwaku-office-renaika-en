-- List viewer (run through lists.py): warp to HO_OP_1 and overwrite its code behind the first box with straight-line
-- calls that open every list, profile, the awards window and every place name, each unlocked in full.
-- LISTS_FILE sets STEPS = { {name, kind, presses, page, gate operand, next offset, text, ids = {..}}, .. }, CODE, AT and
-- SIG / SIG_AT / CALL (the disc's HO_OP_1).
SCENE = "HO_OP_1"
dofile(DEBUG_DIR .. "/warp.lua")
dofile(LISTS_FILE)
local ffi = require("ffi")
local ram = PCSX.getMemPtr()
local MESSAGE = 0x800160C8
local function u32(at) return ffi.cast("uint32_t*", ram + at) end

-- 0xC300: count a step at 0x8000C400, return 1. 0xC340: v0 = 0x8000C580, the place name
local STUBS = { [0xC300] = { 0x3C088001, 0x8D09C400, 0x24020001, 0x25290001, 0x03E00008, 0xAD09C400 },
                [0xC340] = { 0x3C028001, 0x03E00008, 0x2442C580 },
                -- 0xC360: is award or licence a1 there? 0x8000C410 = 1: only row 0 ("none yet"); 0: all but row 0
                [0xC360] = { 0x3C088001, 0x8D08C410, 0x0005102B, 0x03E00008, 0x00481026 } }
-- "is row i unlocked?" (jal 0x800597F0, its only three callers) -> yes; the place name's lookup -> 0xC340
-- All set before the game first runs them: the emulator keeps compiled code, so a later write to it does nothing.
local PATCHES = { [0x221E0] = 0x24020001, [0x22260] = 0x24020001, [0x2E568] = 0x24020001, [0x16A3C] = 0x0C0030D0,
                  [0x32398] = 0x0C0030D8, [0x323E0] = 0x0C0030D8, [0x32480] = 0x0C0030D8, [0x324CC] = 0x0C0030D8 }
local patched = false
local base,count, at, pressed, shots, leave = nil, 0, nil, 0, 0, nil

local function shot(step)
  shots = shots + 1
  L.shot(string.format("%s_%02d.png", step[1], shots))
end

L.on_frame(function(n)
  if not patched and u32(0x5A850)[0] == MESSAGE then -- the EXE has just been loaded
    for to, words in pairs(STUBS) do
      for k, w in ipairs(words) do u32(to + (k - 1) * 4)[0] = w end
    end
    for to, w in pairs(PATCHES) do u32(to)[0] = w end
    u32(0xC400)[0], u32(0xC410)[0], ram[0xC580] = 0, 1, 0
    patched = true
  end
  if not base then
    if ram[0xC101] == 1 then
      for i = SIG_AT, 0x200000 - #SIG do
        local b = i - SIG_AT
        if ram[i] == 0x10 and ram[b + CALL] == 0x80 and u32(b + CALL + 1)[0] == MESSAGE
           and ffi.string(ram + i, #SIG) == SIG then
          base = b
          ffi.copy(ram + base + AT, CODE)
          L.log("CODE frame " .. n)
          break
        end
      end
    end
    assert(base or n < 3000, "lists.lua: HO_OP_1 code not found")
    return
  end
  local now = u32(0xC400)[0]
  if now == 0 then
    ffi.copy(ram + 0xC580, STEPS[1][7] or "")
    if n % 60 == 0 then L.press("circle", 6) end -- past HO_OP_1's first box
    return
  end
  local step = STEPS[now]
  if now ~= count then
    count, at, pressed, shots, leave = now, n + 90, 0, 0, nil
    L.log("STEP " .. step[1])
  end
  if leave then
    if n >= leave then
      if not STEPS[count + 1] then L.log("DONE"); L.stop() return end
      if n - leave > 900 then L.log("STUCK " .. step[1]); L.stop() return end
      if (n - leave) % 60 == 0 then L.press((n - leave) % 120 == 0 and "circle" or "cross", 6) end
    end
    return
  end
  if n < at then return end
  if pressed % step[4] == 0 or pressed == step[3] then shot(step) end
  if pressed >= step[3] then
    for _, id in ipairs(step.ids) do L.log("TEXT " .. id) end
    if STEPS[count + 1] then ffi.copy(ram + 0xC580, STEPS[count + 1][7] or "") end
    if STEPS[count + 1] and STEPS[count + 1][1] == "works" then u32(0xC410)[0] = 0 end
    u32(base + step[5])[0] = step[6]
    leave = n + 10
    return
  end
  pressed = pressed + 1
  L.press("down", 5)
  at = n + 20
end)
